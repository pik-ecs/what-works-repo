from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, BinaryIO, TextIO, TYPE_CHECKING, Generator

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

from ..types import UNSET, Unset
from typing import cast
from uuid import UUID
import datetime

if TYPE_CHECKING:
  from ..models.annotation_scheme_label import AnnotationSchemeLabel





T = TypeVar("T", bound="AnnotationSchemeModel")



@_attrs_define
class AnnotationSchemeModel:
    """ Corresponds to db.models.annotations.AnnotationScheme

    AnnotationScheme defines the annotation scheme for a particular project.
    Each project may have multiple AnnotationSchemes,
    but projects cannot share the same scheme. In case they are technically the same,
    the user would have to create a new copy of that scheme for a different project.

    The actual annotation scheme is defined as a list of labels (see schemas.annotations.AnnotationSchemeLabel).
    The other fields pose as meta-data.

        Attributes:
            name (str):
            labels (list[AnnotationSchemeLabel]):
            annotation_scheme_id (None | str | Unset | UUID):
            project_id (None | str | Unset | UUID):
            description (None | str | Unset):
            inclusion_rule (None | str | Unset):
            time_created (datetime.datetime | None | Unset):
            time_updated (datetime.datetime | None | Unset):
     """

    name: str
    labels: list[AnnotationSchemeLabel]
    annotation_scheme_id: None | str | Unset | UUID = UNSET
    project_id: None | str | Unset | UUID = UNSET
    description: None | str | Unset = UNSET
    inclusion_rule: None | str | Unset = UNSET
    time_created: datetime.datetime | None | Unset = UNSET
    time_updated: datetime.datetime | None | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)





    def to_dict(self) -> dict[str, Any]:
        from ..models.annotation_scheme_label import AnnotationSchemeLabel # noqa: PLC0415
        name = self.name

        labels = []
        for labels_item_data in self.labels:
            labels_item = labels_item_data.to_dict()
            labels.append(labels_item)



        annotation_scheme_id: None | str | Unset
        if isinstance(self.annotation_scheme_id, Unset):
            annotation_scheme_id = UNSET
        elif isinstance(self.annotation_scheme_id, UUID):
            annotation_scheme_id = str(self.annotation_scheme_id)
        else:
            annotation_scheme_id = self.annotation_scheme_id

        project_id: None | str | Unset
        if isinstance(self.project_id, Unset):
            project_id = UNSET
        elif isinstance(self.project_id, UUID):
            project_id = str(self.project_id)
        else:
            project_id = self.project_id

        description: None | str | Unset
        if isinstance(self.description, Unset):
            description = UNSET
        else:
            description = self.description

        inclusion_rule: None | str | Unset
        if isinstance(self.inclusion_rule, Unset):
            inclusion_rule = UNSET
        else:
            inclusion_rule = self.inclusion_rule

        time_created: None | str | Unset
        if isinstance(self.time_created, Unset):
            time_created = UNSET
        elif isinstance(self.time_created, datetime.datetime):
            time_created = self.time_created.isoformat()
        else:
            time_created = self.time_created

        time_updated: None | str | Unset
        if isinstance(self.time_updated, Unset):
            time_updated = UNSET
        elif isinstance(self.time_updated, datetime.datetime):
            time_updated = self.time_updated.isoformat()
        else:
            time_updated = self.time_updated


        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({
            "name": name,
            "labels": labels,
        })
        if annotation_scheme_id is not UNSET:
            field_dict["annotation_scheme_id"] = annotation_scheme_id
        if project_id is not UNSET:
            field_dict["project_id"] = project_id
        if description is not UNSET:
            field_dict["description"] = description
        if inclusion_rule is not UNSET:
            field_dict["inclusion_rule"] = inclusion_rule
        if time_created is not UNSET:
            field_dict["time_created"] = time_created
        if time_updated is not UNSET:
            field_dict["time_updated"] = time_updated

        return field_dict



    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.annotation_scheme_label import AnnotationSchemeLabel # noqa: PLC0415
        d = dict(src_dict)
        name = d.pop("name")

        labels = []
        _labels = d.pop("labels")
        for labels_item_data in (_labels):
            labels_item = AnnotationSchemeLabel.from_dict(labels_item_data)



            labels.append(labels_item)


        def _parse_annotation_scheme_id(data: object) -> None | str | Unset | UUID:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                annotation_scheme_id_type_1 = UUID(data)



                return annotation_scheme_id_type_1
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | str | Unset | UUID, data)

        annotation_scheme_id = _parse_annotation_scheme_id(d.pop("annotation_scheme_id", UNSET))


        def _parse_project_id(data: object) -> None | str | Unset | UUID:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                project_id_type_1 = UUID(data)



                return project_id_type_1
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | str | Unset | UUID, data)

        project_id = _parse_project_id(d.pop("project_id", UNSET))


        def _parse_description(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        description = _parse_description(d.pop("description", UNSET))


        def _parse_inclusion_rule(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        inclusion_rule = _parse_inclusion_rule(d.pop("inclusion_rule", UNSET))


        def _parse_time_created(data: object) -> datetime.datetime | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                time_created_type_0 = datetime.datetime.fromisoformat(data)



                return time_created_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None | Unset, data)

        time_created = _parse_time_created(d.pop("time_created", UNSET))


        def _parse_time_updated(data: object) -> datetime.datetime | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                time_updated_type_0 = datetime.datetime.fromisoformat(data)



                return time_updated_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None | Unset, data)

        time_updated = _parse_time_updated(d.pop("time_updated", UNSET))


        annotation_scheme_model = cls(
            name=name,
            labels=labels,
            annotation_scheme_id=annotation_scheme_id,
            project_id=project_id,
            description=description,
            inclusion_rule=inclusion_rule,
            time_created=time_created,
            time_updated=time_updated,
        )


        annotation_scheme_model.additional_properties = d
        return annotation_scheme_model

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> Any:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
