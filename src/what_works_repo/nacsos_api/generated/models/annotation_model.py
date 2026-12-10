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






T = TypeVar("T", bound="AnnotationModel")



@_attrs_define
class AnnotationModel:
    """ Corresponds to db.models.annotations.Annotation

    Annotation holds the judgement of a User for a specific Item in the context of an AnnotationScheme
    as a response to an Assignment.
    Once an Annotation exists, the Assignment should be considered (partially) resolved.

    Note, that AnnotationScheme, User, and Item would be implicit by the Assignment.
    However, for ease of use and in favour of fewer joins, this information is replicated here.

    The Annotation refers to an AnnotationSchemeLabel defined in an AnnotationScheme, which is referred to by its `key`.
    If the scheme allows the user to make repeated annotations for the same Label (`key`),
    an offset is defined in `repeat` (e.g. for primary technology is "natural tech", secondary is "forests").

    Note, that there is no database constraints on the completeness of an Assignment/AnnotationScheme.
    The interface/backend code should be used to make sure, to either not allow partial fulfillment of an
    AnnotationScheme or not display an Assignment as complete.

        Attributes:
            assignment_id (str | UUID):
            user_id (str | UUID):
            item_id (str | UUID):
            annotation_scheme_id (str | UUID):
            key (str):
            value_bool (bool | None | Unset):
            value_int (int | None | Unset):
            value_float (float | None | Unset):
            value_str (None | str | Unset):
            multi_int (list[int] | None | Unset):
            annotation_id (None | str | Unset | UUID):
            time_created (datetime.datetime | None | Unset):
            time_updated (datetime.datetime | None | Unset):
            snippet_id (None | str | Unset | UUID):
            repeat (int | Unset):  Default: 1.
            parent (None | str | Unset | UUID):
     """

    assignment_id: str | UUID
    user_id: str | UUID
    item_id: str | UUID
    annotation_scheme_id: str | UUID
    key: str
    value_bool: bool | None | Unset = UNSET
    value_int: int | None | Unset = UNSET
    value_float: float | None | Unset = UNSET
    value_str: None | str | Unset = UNSET
    multi_int: list[int] | None | Unset = UNSET
    annotation_id: None | str | Unset | UUID = UNSET
    time_created: datetime.datetime | None | Unset = UNSET
    time_updated: datetime.datetime | None | Unset = UNSET
    snippet_id: None | str | Unset | UUID = UNSET
    repeat: int | Unset = 1
    parent: None | str | Unset | UUID = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)





    def to_dict(self) -> dict[str, Any]:
        assignment_id: str
        if isinstance(self.assignment_id, UUID):
            assignment_id = str(self.assignment_id)
        else:
            assignment_id = self.assignment_id

        user_id: str
        if isinstance(self.user_id, UUID):
            user_id = str(self.user_id)
        else:
            user_id = self.user_id

        item_id: str
        if isinstance(self.item_id, UUID):
            item_id = str(self.item_id)
        else:
            item_id = self.item_id

        annotation_scheme_id: str
        if isinstance(self.annotation_scheme_id, UUID):
            annotation_scheme_id = str(self.annotation_scheme_id)
        else:
            annotation_scheme_id = self.annotation_scheme_id

        key = self.key

        value_bool: bool | None | Unset
        if isinstance(self.value_bool, Unset):
            value_bool = UNSET
        else:
            value_bool = self.value_bool

        value_int: int | None | Unset
        if isinstance(self.value_int, Unset):
            value_int = UNSET
        else:
            value_int = self.value_int

        value_float: float | None | Unset
        if isinstance(self.value_float, Unset):
            value_float = UNSET
        else:
            value_float = self.value_float

        value_str: None | str | Unset
        if isinstance(self.value_str, Unset):
            value_str = UNSET
        else:
            value_str = self.value_str

        multi_int: list[int] | None | Unset
        if isinstance(self.multi_int, Unset):
            multi_int = UNSET
        elif isinstance(self.multi_int, list):
            multi_int = self.multi_int


        else:
            multi_int = self.multi_int

        annotation_id: None | str | Unset
        if isinstance(self.annotation_id, Unset):
            annotation_id = UNSET
        elif isinstance(self.annotation_id, UUID):
            annotation_id = str(self.annotation_id)
        else:
            annotation_id = self.annotation_id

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

        snippet_id: None | str | Unset
        if isinstance(self.snippet_id, Unset):
            snippet_id = UNSET
        elif isinstance(self.snippet_id, UUID):
            snippet_id = str(self.snippet_id)
        else:
            snippet_id = self.snippet_id

        repeat = self.repeat

        parent: None | str | Unset
        if isinstance(self.parent, Unset):
            parent = UNSET
        elif isinstance(self.parent, UUID):
            parent = str(self.parent)
        else:
            parent = self.parent


        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({
            "assignment_id": assignment_id,
            "user_id": user_id,
            "item_id": item_id,
            "annotation_scheme_id": annotation_scheme_id,
            "key": key,
        })
        if value_bool is not UNSET:
            field_dict["value_bool"] = value_bool
        if value_int is not UNSET:
            field_dict["value_int"] = value_int
        if value_float is not UNSET:
            field_dict["value_float"] = value_float
        if value_str is not UNSET:
            field_dict["value_str"] = value_str
        if multi_int is not UNSET:
            field_dict["multi_int"] = multi_int
        if annotation_id is not UNSET:
            field_dict["annotation_id"] = annotation_id
        if time_created is not UNSET:
            field_dict["time_created"] = time_created
        if time_updated is not UNSET:
            field_dict["time_updated"] = time_updated
        if snippet_id is not UNSET:
            field_dict["snippet_id"] = snippet_id
        if repeat is not UNSET:
            field_dict["repeat"] = repeat
        if parent is not UNSET:
            field_dict["parent"] = parent

        return field_dict



    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        def _parse_assignment_id(data: object) -> str | UUID:
            try:
                if not isinstance(data, str):
                    raise TypeError()
                assignment_id_type_1 = UUID(data)



                return assignment_id_type_1
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(str | UUID, data)

        assignment_id = _parse_assignment_id(d.pop("assignment_id"))


        def _parse_user_id(data: object) -> str | UUID:
            try:
                if not isinstance(data, str):
                    raise TypeError()
                user_id_type_1 = UUID(data)



                return user_id_type_1
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(str | UUID, data)

        user_id = _parse_user_id(d.pop("user_id"))


        def _parse_item_id(data: object) -> str | UUID:
            try:
                if not isinstance(data, str):
                    raise TypeError()
                item_id_type_1 = UUID(data)



                return item_id_type_1
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(str | UUID, data)

        item_id = _parse_item_id(d.pop("item_id"))


        def _parse_annotation_scheme_id(data: object) -> str | UUID:
            try:
                if not isinstance(data, str):
                    raise TypeError()
                annotation_scheme_id_type_1 = UUID(data)



                return annotation_scheme_id_type_1
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(str | UUID, data)

        annotation_scheme_id = _parse_annotation_scheme_id(d.pop("annotation_scheme_id"))


        key = d.pop("key")

        def _parse_value_bool(data: object) -> bool | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(bool | None | Unset, data)

        value_bool = _parse_value_bool(d.pop("value_bool", UNSET))


        def _parse_value_int(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        value_int = _parse_value_int(d.pop("value_int", UNSET))


        def _parse_value_float(data: object) -> float | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(float | None | Unset, data)

        value_float = _parse_value_float(d.pop("value_float", UNSET))


        def _parse_value_str(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        value_str = _parse_value_str(d.pop("value_str", UNSET))


        def _parse_multi_int(data: object) -> list[int] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                multi_int_type_0 = cast(list[int], data)

                return multi_int_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[int] | None | Unset, data)

        multi_int = _parse_multi_int(d.pop("multi_int", UNSET))


        def _parse_annotation_id(data: object) -> None | str | Unset | UUID:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                annotation_id_type_1 = UUID(data)



                return annotation_id_type_1
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | str | Unset | UUID, data)

        annotation_id = _parse_annotation_id(d.pop("annotation_id", UNSET))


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


        def _parse_snippet_id(data: object) -> None | str | Unset | UUID:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                snippet_id_type_1 = UUID(data)



                return snippet_id_type_1
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | str | Unset | UUID, data)

        snippet_id = _parse_snippet_id(d.pop("snippet_id", UNSET))


        repeat = d.pop("repeat", UNSET)

        def _parse_parent(data: object) -> None | str | Unset | UUID:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                parent_type_1 = UUID(data)



                return parent_type_1
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | str | Unset | UUID, data)

        parent = _parse_parent(d.pop("parent", UNSET))


        annotation_model = cls(
            assignment_id=assignment_id,
            user_id=user_id,
            item_id=item_id,
            annotation_scheme_id=annotation_scheme_id,
            key=key,
            value_bool=value_bool,
            value_int=value_int,
            value_float=value_float,
            value_str=value_str,
            multi_int=multi_int,
            annotation_id=annotation_id,
            time_created=time_created,
            time_updated=time_updated,
            snippet_id=snippet_id,
            repeat=repeat,
            parent=parent,
        )


        annotation_model.additional_properties = d
        return annotation_model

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
