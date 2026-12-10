from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, BinaryIO, TextIO, TYPE_CHECKING, Generator

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

from ..models.flattened_annotation_scheme_label_kind import FlattenedAnnotationSchemeLabelKind
from ..types import UNSET, Unset
from typing import cast

if TYPE_CHECKING:
  from ..models.annotation_scheme_label_choice_flat import AnnotationSchemeLabelChoiceFlat





T = TypeVar("T", bound="FlattenedAnnotationSchemeLabel")



@_attrs_define
class FlattenedAnnotationSchemeLabel:
    """ 
        Attributes:
            name (str):
            key (str):
            required (bool):
            max_repeat (int):
            implicit_max_repeat (int):
            kind (FlattenedAnnotationSchemeLabelKind):
            hint (None | str | Unset):
            choices (list[AnnotationSchemeLabelChoiceFlat] | None | Unset):
            parent_label (None | str | Unset):
            parent_choice (int | None | Unset):
     """

    name: str
    key: str
    required: bool
    max_repeat: int
    implicit_max_repeat: int
    kind: FlattenedAnnotationSchemeLabelKind
    hint: None | str | Unset = UNSET
    choices: list[AnnotationSchemeLabelChoiceFlat] | None | Unset = UNSET
    parent_label: None | str | Unset = UNSET
    parent_choice: int | None | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)





    def to_dict(self) -> dict[str, Any]:
        from ..models.annotation_scheme_label_choice_flat import AnnotationSchemeLabelChoiceFlat # noqa: PLC0415
        name = self.name

        key = self.key

        required = self.required

        max_repeat = self.max_repeat

        implicit_max_repeat = self.implicit_max_repeat

        kind = self.kind.value

        hint: None | str | Unset
        if isinstance(self.hint, Unset):
            hint = UNSET
        else:
            hint = self.hint

        choices: list[dict[str, Any]] | None | Unset
        if isinstance(self.choices, Unset):
            choices = UNSET
        elif isinstance(self.choices, list):
            choices = []
            for choices_type_0_item_data in self.choices:
                choices_type_0_item = choices_type_0_item_data.to_dict()
                choices.append(choices_type_0_item)


        else:
            choices = self.choices

        parent_label: None | str | Unset
        if isinstance(self.parent_label, Unset):
            parent_label = UNSET
        else:
            parent_label = self.parent_label

        parent_choice: int | None | Unset
        if isinstance(self.parent_choice, Unset):
            parent_choice = UNSET
        else:
            parent_choice = self.parent_choice


        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({
            "name": name,
            "key": key,
            "required": required,
            "max_repeat": max_repeat,
            "implicit_max_repeat": implicit_max_repeat,
            "kind": kind,
        })
        if hint is not UNSET:
            field_dict["hint"] = hint
        if choices is not UNSET:
            field_dict["choices"] = choices
        if parent_label is not UNSET:
            field_dict["parent_label"] = parent_label
        if parent_choice is not UNSET:
            field_dict["parent_choice"] = parent_choice

        return field_dict



    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.annotation_scheme_label_choice_flat import AnnotationSchemeLabelChoiceFlat # noqa: PLC0415
        d = dict(src_dict)
        name = d.pop("name")

        key = d.pop("key")

        required = d.pop("required")

        max_repeat = d.pop("max_repeat")

        implicit_max_repeat = d.pop("implicit_max_repeat")

        kind = FlattenedAnnotationSchemeLabelKind(d.pop("kind"))




        def _parse_hint(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        hint = _parse_hint(d.pop("hint", UNSET))


        def _parse_choices(data: object) -> list[AnnotationSchemeLabelChoiceFlat] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                choices_type_0 = []
                _choices_type_0 = data
                for choices_type_0_item_data in (_choices_type_0):
                    choices_type_0_item = AnnotationSchemeLabelChoiceFlat.from_dict(choices_type_0_item_data)



                    choices_type_0.append(choices_type_0_item)

                return choices_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[AnnotationSchemeLabelChoiceFlat] | None | Unset, data)

        choices = _parse_choices(d.pop("choices", UNSET))


        def _parse_parent_label(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        parent_label = _parse_parent_label(d.pop("parent_label", UNSET))


        def _parse_parent_choice(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        parent_choice = _parse_parent_choice(d.pop("parent_choice", UNSET))


        flattened_annotation_scheme_label = cls(
            name=name,
            key=key,
            required=required,
            max_repeat=max_repeat,
            implicit_max_repeat=implicit_max_repeat,
            kind=kind,
            hint=hint,
            choices=choices,
            parent_label=parent_label,
            parent_choice=parent_choice,
        )


        flattened_annotation_scheme_label.additional_properties = d
        return flattened_annotation_scheme_label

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
