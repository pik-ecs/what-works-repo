"""Higher-level operations over the generated endpoints, shared by the pipeline scripts."""  # noqa: E501

import json
from pathlib import Path
from typing import Any

from what_works_repo.logging import logger
from what_works_repo.nacsos_api import NacsosApiError, call, get_client
from what_works_repo.nacsos_api.generated.api.annotations.get_num_assignments_for_scope_api_annotations_annotate_scope_counts_assignment_scope_id_get import (  # noqa: E501
    sync as get_num_assignments_for_scope,
)
from what_works_repo.nacsos_api.generated.api.export.get_export_label_options_api_export_project_label_options_scheme_id_get import (  # noqa: E501
    sync as get_export_label_options,
)
from what_works_repo.nacsos_api.generated.api.search.nql_query_api_search_nql_query_post import (  # noqa: E501
    sync as nql_query,
)
from what_works_repo.nacsos_api.generated.api.users.get_project_users_api_users_list_project_project_id_get import (  # noqa: E501
    sync as get_project_users,
)
from what_works_repo.nacsos_api.generated.models import (
    AssignmentCounts,
    ExportRequest,
    ExportTypeEnum,
    FieldFilters,
    LabelOptions,
    UserBaseModel,
)
from what_works_repo.nacsos_api.generated.models.field_filters_field import (
    FieldFiltersField,
)
from what_works_repo.settings import settings


def upload_file(local_path: Path, folder: str) -> str:
    """Multipart-POST a file to the core server's data dir; returns its server path.

    The generated client stringifies binary multipart parts, so this goes through
    the wrapper's httpx client directly (token signing and refresh still apply).
    """
    client = get_client().get_httpx_client()
    with local_path.open("rb") as fh:
        response = client.post(
            "/api/pipes/artefacts/files/upload",
            params={"folder": folder},
            files={"file": (local_path.name, fh, "application/json")},
            headers={"x-project-id": settings.nacsos.project_id},
        )
    if response.status_code != 200:
        raise NacsosApiError(
            f"upload of {local_path} failed ({response.status_code}): "
            f"{response.text[:300]}"
        )
    return response.json()


def ensure_scope_complete(assignment_scope_id: str, label: str) -> None:
    counts: AssignmentCounts = call(
        get_num_assignments_for_scope, assignment_scope_id=assignment_scope_id
    )
    if counts.num_open > 0 or counts.num_partial > 0:
        raise ValueError(
            f"{label} has incomplete assignments: "
            f"{counts.num_open} open, {counts.num_partial} partial"
        )


def project_labels(scheme_id: str) -> list[LabelOptions]:
    """Label options for a scheme, as accepted by the export endpoint."""
    raw = call(get_export_label_options, scheme_id=scheme_id)
    return [
        value if isinstance(value, LabelOptions) else LabelOptions(**value)
        for value in raw.additional_properties.values()
    ]


def export_annotations_jsonl(**body_kwargs: Any) -> list[dict]:
    """POST the annotation export as JSONL and return the parsed rows.

    Rows carry the item fields plus one `<key>|<value>` column per label option
    (1/0/None), `item_id`, and `username` (`RESOLVED` for resolved bot rows).

    The generated endpoint json-parses 200 responses, which fails on the JSONL
    file body, so this posts through the wrapper's httpx client directly
    (token signing and refresh still apply), like upload_file does.
    """
    body = ExportRequest(
        labels=project_labels(settings.nacsos.scheme_id),
        ignore_hierarchy=True,
        ignore_repeat=True,
        **body_kwargs,
    )
    client = get_client().get_httpx_client()
    response = client.post(
        f"/api/export/annotations/{ExportTypeEnum.JSONL.value}",
        params={"max_results": 1_000_000},
        json=body.to_dict(),
        headers={"x-project-id": settings.nacsos.project_id},
    )
    if response.status_code != 200:
        raise NacsosApiError(
            f"JSONL export failed ({response.status_code}): {response.text[:300]}"
        )
    return [json.loads(line) for line in response.text.splitlines() if line]


def nql_items(
    field: FieldFiltersField, values: list[str], chunk: int = 100
) -> list[dict[str, str | None]]:
    """Items whose `field` (doi, item_id or openalex_id) is among `values`.

    Returns item_id, scopus_id and doi of the matches only, one
    request per `chunk` values.
    """
    rows: list[dict[str, str | None]] = []
    for start in range(0, len(values), chunk):
        part = values[start : start + chunk]
        result = call(
            nql_query,
            body=FieldFilters(field=field, values=part),
            page=1,
            limit=len(part) * 2,
        )
        rows.extend(
            {
                "item_id": str(item.item_id),
                "scopus_id": getattr(item, "scopus_id", None) or None,
                "doi": getattr(item, "doi", None) or None,
            }
            for item in result.docs
        )
        logger.info(
            f"NQL {field.value} lookup: {min(start + chunk, len(values))}/{len(values)}"
        )
    return rows


def project_members() -> dict[str, UserBaseModel]:
    """Username -> user for the human members of the project (DEET bot excluded)."""
    users = call(get_project_users, project_id=settings.nacsos.project_id) or []
    return {
        user.username: user
        for user in sorted(users, key=lambda u: u.username or "")
        if user.username and user.username != settings.nacsos.deet_username
    }
