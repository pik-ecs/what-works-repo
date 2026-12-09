"""Build a NACSOS annotation scheme from a published WWCS SKOS vocabulary.

The vocabulary is downloaded from vocab.evidence-repository.org, where each version
is published as a static file under
`<VOCAB_BASE_URL>/<vocabulary project id>/<version>/vocabulary.ttl`.
Each `skos:ConceptScheme` becomes a top-level `multi` label, and a concept with
narrower concepts carries a sub-label on its choice.

NACSOS export columns are named `<label_key>|<value>`, where `value` is the choice's
index within its label (0..n-1, as the NACSOS UI requires). The index carries no
concept identity, so the (label key, value) to concept mapping is written next to the
vocabulary file and has to be regenerated with every scheme build.

The scheme id is derived from the NACSOS project, the vocabulary project and the
version, so running the import again targets the same scheme: it is created when
missing, left alone when identical, and updated in place when it differs (refused when
the scheme already has assignment scopes, unless `--force`).
"""

import csv
import json
import re
import uuid
from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from pathlib import Path
from typing import Annotated

import httpx
import typer
from rdflib import Graph
from rdflib.namespace import DCTERMS, RDF, SKOS

from what_works_repo.constants import (
    TAXONOMY_DIR,
    TAXONOMY_ID_NAMESPACE,
    VOCAB_BASE_URL,
    VOCAB_LATEST,
    VOCAB_PROJECT_ID,
)
from what_works_repo.logging import logger
from what_works_repo.nacsos_api import NacsosApiError, call
from what_works_repo.nacsos_api.generated.api.annotations.get_assignment_scopes_for_scheme_api_annotations_config_scopes_scheme_id_get import (  # noqa: E501
    sync as get_scopes_for_scheme,
)
from what_works_repo.nacsos_api.generated.api.annotations.get_scheme_definitions_for_project_api_annotations_schemes_list_get import (  # noqa: E501
    sync as get_schemes_for_project,
)
from what_works_repo.nacsos_api.generated.api.annotations.put_annotation_scheme_api_annotations_schemes_definition_put import (  # noqa: E501
    sync as put_scheme,
)
from what_works_repo.nacsos_api.generated.models import (
    AnnotationSchemeLabel,
    AnnotationSchemeLabelChoice,
    AnnotationSchemeLabelKind,
    AnnotationSchemeModel,
)
from what_works_repo.nacsos_api.generated.types import Unset
from what_works_repo.settings import settings

MAPPING_FIELDS = [
    "annotation_scheme_id",
    "vocab_project_id",
    "vocab_version",
    "scheme_uri",
    "scheme_name",
    "label_key",
    "value",
    "column",
    "concept_uri",
    "concept_id",
    "pref_label",
    "definition",
    "scope_note",
    "broader_uri",
    "depth",
    "sub_label_key",
]
DROPDOWN_MIN_CHOICES = 10
# The NACSOS web UI flags label keys outside this pattern (no digits).
LABEL_KEY_PATTERN = re.compile(r"[a-zA-Z_-]+")


@dataclass
class Concept:
    uri: str
    code: str
    name: str
    definition: str | None
    scope_note: str | None
    scheme_uri: str | None
    broader_uri: str | None
    children: list["Concept"] = field(default_factory=list)

    @property
    def hint(self) -> str | None:
        parts = [text for text in (self.definition, self.scope_note) if text]
        return "\n\n".join(parts) or None


@dataclass
class ConceptScheme:
    uri: str
    code: str
    name: str
    description: str | None
    top_concepts: list[Concept] = field(default_factory=list)


def _get_json(url: str) -> dict:
    response = httpx.get(url, timeout=30, follow_redirects=True)
    response.raise_for_status()
    return response.json()


def resolve_version(version: str, vocab_project_id: str = VOCAB_PROJECT_ID) -> str:
    """Return a concrete version; `latest` is looked up in the project's index.json."""
    if version != VOCAB_LATEST:
        return version
    index = _get_json(f"{VOCAB_BASE_URL}/{vocab_project_id}/index.json")
    return index["latest_version"]


def vocabulary_url(version: str, vocab_project_id: str = VOCAB_PROJECT_ID) -> str:
    return f"{VOCAB_BASE_URL}/{vocab_project_id}/{version}/vocabulary.ttl"


def taxonomy_file(kind: str, version: str, suffix: str) -> Path:
    return TAXONOMY_DIR / f"{kind}_v{version}.{suffix}"


def fetch_vocabulary(
    version: str, vocab_project_id: str = VOCAB_PROJECT_ID, refresh: bool = False
) -> Path:
    """Download the Turtle file of a concrete version into TAXONOMY_DIR.

    An existing file is reused unless `refresh` is set.
    """
    path = taxonomy_file("vocabulary", version, "ttl")
    if path.exists() and not refresh:
        return path
    url = vocabulary_url(version, vocab_project_id)
    response = httpx.get(url, timeout=60, follow_redirects=True)
    if response.status_code != 200:
        raise RuntimeError(f"could not download {url} (HTTP {response.status_code})")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(response.content)
    return path


def taxonomy_scheme_id(
    nacsos_project_id: str, version: str, vocab_project_id: str = VOCAB_PROJECT_ID
) -> str:
    """Deterministic NACSOS scheme id for one vocabulary version in one project."""
    name = f"{nacsos_project_id}/{vocab_project_id}/{version}"
    return str(uuid.uuid5(TAXONOMY_ID_NAMESPACE, name))


def _text(graph: Graph, subject, *predicates) -> str | None:
    for predicate in predicates:
        value = graph.value(subject, predicate)
        if value is not None and str(value).strip():
            return str(value).strip()
    return None


def _code(uri: str) -> str:
    return uri.rstrip("/").split("/")[-1].split("#")[-1]


def parse_vocabulary(path: Path) -> tuple[list[ConceptScheme], dict[str, Concept]]:
    """Read concept schemes with their concept trees, and all concepts by URI."""
    graph = Graph()
    graph.parse(path, format="turtle")

    schemes = {}
    for node in graph.subjects(RDF.type, SKOS.ConceptScheme):
        uri = str(node)
        schemes[uri] = ConceptScheme(
            uri=uri,
            code=_code(uri),
            name=_text(graph, node, DCTERMS.title, SKOS.prefLabel) or _code(uri),
            description=_text(graph, node, DCTERMS.description, SKOS.definition),
        )

    concepts = {}
    for node in graph.subjects(RDF.type, SKOS.Concept):
        uri = str(node)
        parents = [str(parent) for parent in graph.objects(node, SKOS.broader)]
        if len(parents) > 1:
            raise ValueError(f"concept {uri} has several broader concepts: {parents}")
        scheme_uri = graph.value(node, SKOS.inScheme)
        concepts[uri] = Concept(
            uri=uri,
            code=_code(uri),
            name=_text(graph, node, SKOS.prefLabel) or _code(uri),
            definition=_text(graph, node, SKOS.definition),
            scope_note=_text(graph, node, SKOS.scopeNote),
            scheme_uri=str(scheme_uri) if scheme_uri is not None else None,
            broader_uri=parents[0] if parents else None,
        )

    for concept in concepts.values():
        parent = concepts.get(concept.broader_uri or "")
        if parent is not None:
            parent.children.append(concept)
        elif concept.scheme_uri in schemes:
            schemes[concept.scheme_uri].top_concepts.append(concept)

    return list(schemes.values()), concepts


def _by_name(concepts: list[Concept]) -> list[Concept]:
    """Alphabetical order, so choice values are deterministic."""
    return sorted(concepts, key=lambda c: (c.name.casefold(), c.code))


def build_scheme(
    path: Path,
    *,
    nacsos_project_id: str,
    version: str,
    vocab_project_id: str = VOCAB_PROJECT_ID,
) -> tuple[AnnotationSchemeModel, list[dict]]:
    """Build the NACSOS scheme and its concept mapping from a vocabulary file."""
    schemes, concepts = parse_vocabulary(path)
    scheme_id = taxonomy_scheme_id(nacsos_project_id, version, vocab_project_id)
    used_keys: set[str] = set()
    scheme_keys: dict[str, str] = {}
    mapping: list[dict] = []

    def make_key(raw: str) -> str:
        key = re.sub(r"_+", "_", re.sub(r"[^a-z]", "_", raw.lower())).strip("_")
        if not LABEL_KEY_PATTERN.fullmatch(key):
            raise ValueError(f"cannot derive a valid label key from {raw!r}")
        if key in used_keys:
            raise ValueError(f"label key {key!r} is not unique")
        used_keys.add(key)
        return key

    def build_choices(
        siblings: list[Concept], label_key: str, depth: int, scheme: ConceptScheme
    ) -> list[AnnotationSchemeLabelChoice]:
        choices = []
        for value, concept in enumerate(_by_name(siblings)):
            choice = AnnotationSchemeLabelChoice(
                name=concept.name, value=value, hint=concept.hint
            )
            sub_label_key = None
            if concept.children:
                sub_label_key = make_key(f"{scheme_keys[scheme.uri]}_{concept.name}")
                choice.children = [
                    AnnotationSchemeLabel(
                        name=f"{concept.name} Category",
                        key=sub_label_key,
                        kind=AnnotationSchemeLabelKind.MULTI,
                        required=False,
                        dropdown=len(concept.children) > DROPDOWN_MIN_CHOICES,
                        choices=build_choices(
                            concept.children, sub_label_key, depth + 1, scheme
                        ),
                    )
                ]
            mapping.append(
                {
                    "annotation_scheme_id": scheme_id,
                    "vocab_project_id": vocab_project_id,
                    "vocab_version": version,
                    "scheme_uri": scheme.uri,
                    "scheme_name": scheme.name,
                    "label_key": label_key,
                    "value": value,
                    "column": f"{label_key}|{value}",
                    "concept_uri": concept.uri,
                    "concept_id": concept.code,
                    "pref_label": concept.name,
                    "definition": concept.definition,
                    "scope_note": concept.scope_note,
                    "broader_uri": concept.broader_uri,
                    "depth": depth,
                    "sub_label_key": sub_label_key,
                }
            )
            choices.append(choice)
        return choices

    labels = []
    for scheme in sorted(schemes, key=lambda s: s.name.casefold()):
        if not scheme.top_concepts:
            continue
        key = scheme_keys[scheme.uri] = make_key(f"k_{scheme.code}")
        labels.append(
            AnnotationSchemeLabel(
                name=scheme.name,
                key=key,
                hint=scheme.description,
                kind=AnnotationSchemeLabelKind.MULTI,
                required=False,
                dropdown=len(scheme.top_concepts) > DROPDOWN_MIN_CHOICES,
                choices=build_choices(scheme.top_concepts, key, 1, scheme),
            )
        )

    validate_mapping(mapping, concepts)
    model = AnnotationSchemeModel(
        annotation_scheme_id=scheme_id,
        project_id=nacsos_project_id,
        name=f"WWCS Taxonomy v{version}",
        description=(
            f"Generated from {vocabulary_url(version, vocab_project_id)}: "
            f"{len(labels)} dimensions, {len(mapping)} concepts."
        ),
        labels=labels,
    )
    return model, mapping


def validate_mapping(mapping: list[dict], concepts: dict[str, Concept]) -> None:
    """Raise unless every concept is mapped once and the label values are 0..n-1."""
    mapped = [row["concept_uri"] for row in mapping]
    missing = set(concepts) - set(mapped)
    if missing:
        raise ValueError(
            f"{len(missing)} concepts not mapped, e.g. {sorted(missing)[:5]}"
        )
    if len(mapped) != len(set(mapped)):
        raise ValueError("a concept was mapped more than once")
    values: dict[str, list[int]] = {}
    for row in mapping:
        values.setdefault(row["label_key"], []).append(row["value"])
    for key, label_values in values.items():
        if sorted(label_values) != list(range(len(label_values))):
            raise ValueError(f"label {key!r} values are not 0..n-1: {label_values}")


def write_mapping(mapping: list[dict], version: str) -> tuple[Path, Path]:
    """Write the mapping as CSV and JSON next to the vocabulary file."""
    csv_path = taxonomy_file("mapping", version, "csv")
    json_path = taxonomy_file("mapping", version, "json")
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=MAPPING_FIELDS)
        writer.writeheader()
        writer.writerows(mapping)
    json_path.write_text(
        json.dumps(mapping, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return csv_path, json_path


class UploadResult(StrEnum):
    CREATED = "created"
    UPDATED = "updated"
    UNCHANGED = "unchanged"


def _value(field_value):
    """None for an unset or null generated-model field."""
    return None if isinstance(field_value, Unset) else field_value


def _label_signature(label: AnnotationSchemeLabel) -> tuple:
    kind = _value(label.kind)
    return (
        label.key,
        label.name,
        _value(label.hint),
        getattr(kind, "value", kind),
        _value(label.required),
        _value(label.dropdown),
        _value(label.max_repeat),
        tuple(
            (
                choice.value,
                choice.name,
                _value(choice.hint),
                tuple(
                    _label_signature(child) for child in _value(choice.children) or []
                ),
            )
            for choice in _value(label.choices) or []
        ),
    )


def scheme_signature(scheme: AnnotationSchemeModel) -> tuple:
    """Comparable form of a scheme's content, the same for built and fetched models."""
    return (
        scheme.name,
        _value(scheme.description),
        tuple(_label_signature(label) for label in scheme.labels),
    )


def find_scheme(scheme_id: str) -> AnnotationSchemeModel | None:
    """The project's scheme with this id, or None."""
    for scheme in call(get_schemes_for_project):
        if str(_value(scheme.annotation_scheme_id)) == scheme_id:
            return scheme
    return None


def upload_scheme(scheme: AnnotationSchemeModel, force: bool = False) -> UploadResult:
    """Create or update the scheme in NACSOS, then read it back and compare.

    Raises NacsosApiError when a differing scheme already has assignment scopes and
    `force` is not set, or when the stored scheme differs from the uploaded one.
    """
    scheme_id = str(scheme.annotation_scheme_id)
    remote = find_scheme(scheme_id)
    if remote is None:
        result = UploadResult.CREATED
    elif scheme_signature(remote) == scheme_signature(scheme):
        return UploadResult.UNCHANGED
    else:
        result = UploadResult.UPDATED
        scopes = call(get_scopes_for_scheme, scheme_id=scheme_id)
        if scopes and not force:
            raise NacsosApiError(
                f"scheme {scheme_id} differs from the vocabulary and has "
                f"{len(scopes)} assignment scope(s); changing its labels can shift "
                "the meaning of existing annotations. Use --force to overwrite."
            )
        scheme.time_created = _value(remote.time_created)
    if scheme.time_created is None or isinstance(scheme.time_created, Unset):
        scheme.time_created = datetime.now(UTC)

    call(put_scheme, body=scheme)

    stored = find_scheme(scheme_id)
    if stored is None or scheme_signature(stored) != scheme_signature(scheme):
        raise NacsosApiError(f"scheme {scheme_id} read back differs from the upload")
    return result


def main(
    version: Annotated[
        str, typer.Option(help="Vocabulary version, or 'latest'.")
    ] = VOCAB_LATEST,
    dry_run: Annotated[
        bool, typer.Option(help="Build and write the mapping without uploading.")
    ] = False,
    force: Annotated[
        bool,
        typer.Option(help="Overwrite a differing scheme that has assignment scopes."),
    ] = False,
    refresh: Annotated[
        bool, typer.Option(help="Download the vocabulary again.")
    ] = False,
) -> None:
    """Import a published WWCS vocabulary version as a NACSOS annotation scheme."""
    version = resolve_version(version)
    path = fetch_vocabulary(version, refresh=refresh)
    scheme, mapping = build_scheme(
        path, nacsos_project_id=settings.nacsos.project_id, version=version
    )
    csv_path, json_path = write_mapping(mapping, version)
    logger.info(
        f"{scheme.name}: {len(scheme.labels)} labels, {len(mapping)} concepts, "
        f"scheme id {scheme.annotation_scheme_id}; mapping in {csv_path}, {json_path}"
    )
    if dry_run:
        logger.info("dry run, nothing uploaded")
        return
    result = upload_scheme(scheme, force=force)
    logger.info(f"scheme {scheme.annotation_scheme_id} {result}")


if __name__ == "__main__":
    typer.run(main)
