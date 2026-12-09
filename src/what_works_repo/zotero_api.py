"""Minimal Zotero Web API (v3) client: crawl, attachment download, PDF upload.

Covers exactly what the Zotero PDF robot needs; deliberately no dependency on
pyzotero. The upload flow is the documented four steps: create the stored-file
attachment item, authorise an upload for its md5 (the server answers
`exists` if it already holds the bytes), POST the file to the returned
storage URL, register the upload key.
"""

import hashlib
import time
import uuid
from pathlib import Path
from typing import Any

import httpx

from what_works_repo.logging import logger

BASE_URL = "https://api.zotero.org"
API_VERSION = "3"
_PAGE = 100
_SLEEP = 0.2  # seconds between API calls; keeps us well inside the rate budget


def file_md5(path: Path) -> str:
    """Hex md5 of a file. Zotero's upload protocol specifies md5."""
    digest = hashlib.md5()  # noqa: S324
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(2**20), b""):
            digest.update(chunk)
    return digest.hexdigest()


class ZoteroClient:
    """Sync client for one library. Empty library_id resolves the key's user."""

    def __init__(
        self, api_key: str, library_type: str = "user", library_id: str = ""
    ) -> None:
        self._http = httpx.Client(
            base_url=BASE_URL,
            headers={"Zotero-API-Key": api_key, "Zotero-API-Version": API_VERSION},
            timeout=60.0,
        )
        if not library_id:
            library_type = "user"
            library_id = str(self._request("GET", "/keys/current").json()["userID"])
        self.library_type = library_type
        self.library_id = str(library_id)
        self.library_version = 0

    @property
    def root(self) -> str:
        plural = "users" if self.library_type == "user" else "groups"
        return f"/{plural}/{self.library_id}"

    def _request(
        self, method: str, path: str, *, ok_statuses: tuple[int, ...] = (), **kw: Any
    ) -> httpx.Response:
        """One API call: politeness sleep, Backoff-aware retry, version tracking.

        httpx's raise_for_status rejects unfollowed 3xx, so expected redirects
        (the /file endpoint) must be listed in ok_statuses.
        """
        for _ in range(5):
            time.sleep(_SLEEP)
            resp = self._http.request(method, path, **kw)
            if ver := resp.headers.get("Last-Modified-Version"):
                self.library_version = int(ver)
            if resp.status_code in (412995, 429, 503):
                time.sleep(float(resp.headers.get("Backoff", 5)))
                continue
            if resp.status_code in ok_statuses:
                return resp
            if resp.is_error:
                # the body carries Zotero's actual complaint; a bare status
                # makes every write failure a debugging session.
                raise RuntimeError(
                    f"{method} {path}: {resp.status_code} {resp.text[:300]}"
                )
            return resp
        raise RuntimeError(f"Zotero still rate-limiting after 5 retries: {path}")

    def crawl(self) -> list[dict]:
        """Every item in the library, attachments included in meta.children.

        A full crawl is fetched each time: at library sizes in the low
        thousands this is only a handful of requests, and it removes any
        risk of stale delta state.
        """
        items: list[dict] = []
        start = 1
        while True:
            page = self._request(
                "GET",
                f"{self.root}/items",
                params={"format": "json", "limit": _PAGE, "start": start},
            ).json()
            if not page:
                break
            items.extend(page)
            if len(items) % 1000 < _PAGE:
                logger.info(f"library crawl: {len(items)} items")
            if len(page) < _PAGE:
                break
            start += _PAGE
        return items

    def download_attachment(self, attachment_key: str, dest: Path) -> None:
        """Stream an imported-file attachment to dest via .part rename."""
        resp = self._request(
            "GET",
            f"{self.root}/items/{attachment_key}/file",
            headers={"Accept": "*/*"},
            ok_statuses=(302,),
        )
        if resp.status_code != 302 or "location" not in resp.headers:
            resp.raise_for_status()
            raise RuntimeError(
                f"items/{attachment_key}/file did not redirect to a file"
            )
        part = dest.with_name(dest.name + ".part")
        with httpx.stream("GET", resp.headers["location"], timeout=300.0) as f:
            f.raise_for_status()
            with part.open("wb") as out:
                for chunk in f.iter_bytes():
                    out.write(chunk)
        part.replace(dest)

    def refresh_version(self) -> int:
        """Fetch the library's current version for write preconditions.

        Must be a data endpoint: the user/group profile endpoints report a
        profile-scoped Last-Modified-Version, not the library's.
        """
        self._request(
            "GET", f"{self.root}/items", params={"format": "json", "limit": 1}
        )
        return self.library_version

    def list_collections(self) -> list[dict]:
        """Every collection in the library (top-level and nested alike)."""
        return self._request(
            "GET", f"{self.root}/collections", params={"format": "json", "limit": 100}
        ).json()

    def create_collection(self, name: str, parent_key: str | None = None) -> str:
        """Create a collection (subcollection when parent_key is given).

        Write endpoints take JSON arrays of objects and answer with
        {success: {index: key}, ...}. Nesting is the writable
        parentCollection property (`collections` is an items-only field).
        """
        data: dict = {"name": name}
        if parent_key:
            data["parentCollection"] = parent_key
        created = self._request(
            "POST",
            f"{self.root}/collections",
            json=[data],
            headers={"If-Unmodified-Since-Version": str(self.library_version)},
        ).json()
        key = created.get("success", {}).get("0")
        if not key:
            raise RuntimeError(f"collection creation failed: {created}")
        return key

    def update_items(self, updates: list[dict]) -> dict:
        """Bulk-update items with partial records carrying key+version.

        Field lists (e.g. `collections`) replace rather than merge, so pass
        the full desired list. Max 50 items per call per the API docs.
        """
        return self._request(
            "POST",
            f"{self.root}/items",
            json=updates,
            headers={
                "If-Unmodified-Since-Version": str(self.library_version),
                "Zotero-Write-Token": uuid.uuid4().hex,
            },
        ).json()

    def attach_pdf(self, parent_key: str, path: Path) -> tuple[str, str]:
        """Attach a local PDF to an item.

        Returns the new attachment key and 'uploaded', or 'exists' when the
        server already held the bytes (deduped by md5, no upload happened).
        """
        name = path.name
        created = self._request(
            "POST",
            f"{self.root}/items",
            json=[
                {
                    "itemType": "attachment",
                    "linkMode": "imported_file",
                    "parentItem": parent_key,
                    "title": name,
                    "contentType": "application/pdf",
                    "filename": name,
                }
            ],
            headers={"Zotero-Write-Token": uuid.uuid4().hex},
        ).json()
        if not created.get("success"):
            raise RuntimeError(f"attachment creation failed: {created}")
        att_key = created["success"]["0"]
        stat = path.stat()
        auth = self._request(
            "POST",
            f"{self.root}/items/{att_key}/file",
            data={
                "md5": file_md5(path),
                "filename": name,
                "filesize": str(stat.st_size),
                "mtime": str(int(stat.st_mtime * 1000)),
                "contentType": "application/pdf",
                "params": "1",
            },
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "If-None-Match": "*",
            },
        ).json()
        if auth.get("exists"):
            return att_key, "exists"
        params = auth["params"]  # S3 policy form fields; the file comes last
        fields = [("key", params.pop("key"))]
        fields += [(k, v) for k, v in params.items()]
        fields.append(("file", path.read_bytes()))
        # Storage URL: no Zotero headers, plain multipart POST per the protocol.
        resp = httpx.post(auth["url"], files=fields, timeout=300.0)
        resp.raise_for_status()
        self._request(
            "POST",
            f"{self.root}/items/{att_key}/file",
            data={"upload": auth["uploadKey"]},
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "If-None-Match": "*",
            },
        )
        return att_key, "uploaded"
