from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, BinaryIO, TextIO, TYPE_CHECKING, Generator

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

from ..types import UNSET, Unset
from typing import cast

if TYPE_CHECKING:
  from ..models.annotation_scheme_label import AnnotationSchemeLabel





T = TypeVar("T", bound="AnnotationSchemeLabelChoice")



@_attrs_define
class AnnotationSchemeLabelChoice:
    """ 
        Attributes:
            name (str):
            value (int):
            hint (None | str | Unset):
            children (list[AnnotationSchemeLabel] | None | Unset):
     """

    name: str
    value: int
    hint: None | str | Unset = UNSET
    children: list[AnnotationSchemeLabel] | None | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)





    def to_dict(self) -> dict[str, Any]:
        from ..models.annotation_scheme_label import AnnotationSchemeLabel # noqa: PLC0415
        name = self.name

        value = self.value

        hint: None | str | Unset
        if isinstance(self.hint, Unset):
            hint = UNSET
        else:
            hint = self.hint

        children: list[dict[str, Any]] | None | Unset
        if isinstance(self.children, Unset):
            children = UNSET
        elif isinstance(self.children, list):
            children = []
            for children_type_0_item_data in self.children:
                children_type_0_item = children_type_0_item_data.to_dict()
                children.append(children_type_0_item)


        else:
            children = self.children


        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({
            "name": name,
            "value": value,
        })
        if hint is not UNSET:
            field_dict["hint"] = hint
        if children is not UNSET:
            field_dict["children"] = children

        return field_dict



    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.annotation_scheme_label import AnnotationSchemeLabel # noqa: PLC0415
        d = dict(src_dict)
        name = d.pop("name")

        value = d.pop("value")

        def _parse_hint(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        hint = _parse_hint(d.pop("hint", UNSET))


        def _parse_children(data: object) -> list[AnnotationSchemeLabel] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                children_type_0 = []
                _children_type_0 = data
                for children_type_0_item_data in (_children_type_0):
                    children_type_0_item = AnnotationSchemeLabel.from_dict(children_type_0_item_data)



                    children_type_0.append(children_type_0_item)

                return children_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[AnnotationSchemeLabel] | None | Unset, data)

        children = _parse_children(d.pop("children", UNSET))


        annotation_scheme_label_choice = cls(
            name=name,
            value=value,
            hint=hint,
            children=children,
        )


        annotation_scheme_label_choice.additional_properties = d
        return annotation_scheme_label_choice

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
