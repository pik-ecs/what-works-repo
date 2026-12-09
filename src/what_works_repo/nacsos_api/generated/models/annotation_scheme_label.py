from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, BinaryIO, TextIO, TYPE_CHECKING, Generator

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

from ..models.annotation_scheme_label_kind import AnnotationSchemeLabelKind
from ..types import UNSET, Unset
from typing import cast

if TYPE_CHECKING:
  from ..models.annotation_model import AnnotationModel
  from ..models.annotation_scheme_label_choice import AnnotationSchemeLabelChoice





T = TypeVar("T", bound="AnnotationSchemeLabel")



@_attrs_define
class AnnotationSchemeLabel:
    """ 
        Attributes:
            name (str):
            key (str):
            hint (None | str | Unset):
            max_repeat (int | Unset):  Default: 1.
            required (bool | Unset):  Default: True.
            dropdown (bool | Unset):  Default: False.
            kind (AnnotationSchemeLabelKind | Unset):  Default: AnnotationSchemeLabelKind.SINGLE.
            choices (list[AnnotationSchemeLabelChoice] | None | Unset):
            annotation (AnnotationModel | None | Unset):
     """

    name: str
    key: str
    hint: None | str | Unset = UNSET
    max_repeat: int | Unset = 1
    required: bool | Unset = True
    dropdown: bool | Unset = False
    kind: AnnotationSchemeLabelKind | Unset = AnnotationSchemeLabelKind.SINGLE
    choices: list[AnnotationSchemeLabelChoice] | None | Unset = UNSET
    annotation: AnnotationModel | None | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)





    def to_dict(self) -> dict[str, Any]:
        from ..models.annotation_model import AnnotationModel # noqa: PLC0415
        from ..models.annotation_scheme_label_choice import AnnotationSchemeLabelChoice # noqa: PLC0415
        name = self.name

        key = self.key

        hint: None | str | Unset
        if isinstance(self.hint, Unset):
            hint = UNSET
        else:
            hint = self.hint

        max_repeat = self.max_repeat

        required = self.required

        dropdown = self.dropdown

        kind: str | Unset = UNSET
        if not isinstance(self.kind, Unset):
            kind = self.kind.value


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

        annotation: dict[str, Any] | None | Unset
        if isinstance(self.annotation, Unset):
            annotation = UNSET
        elif isinstance(self.annotation, AnnotationModel):
            annotation = self.annotation.to_dict()
        else:
            annotation = self.annotation


        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({
            "name": name,
            "key": key,
        })
        if hint is not UNSET:
            field_dict["hint"] = hint
        if max_repeat is not UNSET:
            field_dict["max_repeat"] = max_repeat
        if required is not UNSET:
            field_dict["required"] = required
        if dropdown is not UNSET:
            field_dict["dropdown"] = dropdown
        if kind is not UNSET:
            field_dict["kind"] = kind
        if choices is not UNSET:
            field_dict["choices"] = choices
        if annotation is not UNSET:
            field_dict["annotation"] = annotation

        return field_dict



    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.annotation_model import AnnotationModel # noqa: PLC0415
        from ..models.annotation_scheme_label_choice import AnnotationSchemeLabelChoice # noqa: PLC0415
        d = dict(src_dict)
        name = d.pop("name")

        key = d.pop("key")

        def _parse_hint(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        hint = _parse_hint(d.pop("hint", UNSET))


        max_repeat = d.pop("max_repeat", UNSET)

        required = d.pop("required", UNSET)

        dropdown = d.pop("dropdown", UNSET)

        _kind = d.pop("kind", UNSET)
        kind: AnnotationSchemeLabelKind | Unset
        if isinstance(_kind,  Unset):
            kind = UNSET
        else:
            kind = AnnotationSchemeLabelKind(_kind)




        def _parse_choices(data: object) -> list[AnnotationSchemeLabelChoice] | None | Unset:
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
                    choices_type_0_item = AnnotationSchemeLabelChoice.from_dict(choices_type_0_item_data)



                    choices_type_0.append(choices_type_0_item)

                return choices_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[AnnotationSchemeLabelChoice] | None | Unset, data)

        choices = _parse_choices(d.pop("choices", UNSET))


        def _parse_annotation(data: object) -> AnnotationModel | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                annotation_type_0 = AnnotationModel.from_dict(data)



                return annotation_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(AnnotationModel | None | Unset, data)

        annotation = _parse_annotation(d.pop("annotation", UNSET))


        annotation_scheme_label = cls(
            name=name,
            key=key,
            hint=hint,
            max_repeat=max_repeat,
            required=required,
            dropdown=dropdown,
            kind=kind,
            choices=choices,
            annotation=annotation,
        )


        annotation_scheme_label.additional_properties = d
        return annotation_scheme_label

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
