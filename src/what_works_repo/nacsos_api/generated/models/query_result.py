from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, BinaryIO, TextIO, TYPE_CHECKING, Generator

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

from typing import cast

if TYPE_CHECKING:
  from ..models.academic_item_model import AcademicItemModel
  from ..models.full_lexis_nexis_item_model import FullLexisNexisItemModel
  from ..models.generic_item_model import GenericItemModel





T = TypeVar("T", bound="QueryResult")



@_attrs_define
class QueryResult:
    """ 
        Attributes:
            n_docs (int):
            docs (list[AcademicItemModel] | list[FullLexisNexisItemModel] | list[GenericItemModel]):
     """

    n_docs: int
    docs: list[AcademicItemModel] | list[FullLexisNexisItemModel] | list[GenericItemModel]
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)





    def to_dict(self) -> dict[str, Any]:
        from ..models.academic_item_model import AcademicItemModel # noqa: PLC0415
        from ..models.full_lexis_nexis_item_model import FullLexisNexisItemModel # noqa: PLC0415
        from ..models.generic_item_model import GenericItemModel # noqa: PLC0415
        n_docs = self.n_docs

        docs: list[dict[str, Any]]
        if isinstance(self.docs, list):
            docs = []
            for docs_type_0_item_data in self.docs:
                docs_type_0_item = docs_type_0_item_data.to_dict()
                docs.append(docs_type_0_item)


        elif isinstance(self.docs, list):
            docs = []
            for docs_type_1_item_data in self.docs:
                docs_type_1_item = docs_type_1_item_data.to_dict()
                docs.append(docs_type_1_item)


        else:
            docs = []
            for docs_type_2_item_data in self.docs:
                docs_type_2_item = docs_type_2_item_data.to_dict()
                docs.append(docs_type_2_item)





        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({
            "n_docs": n_docs,
            "docs": docs,
        })

        return field_dict



    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.academic_item_model import AcademicItemModel # noqa: PLC0415
        from ..models.full_lexis_nexis_item_model import FullLexisNexisItemModel # noqa: PLC0415
        from ..models.generic_item_model import GenericItemModel # noqa: PLC0415
        d = dict(src_dict)
        n_docs = d.pop("n_docs")

        def _parse_docs(data: object) -> list[AcademicItemModel] | list[FullLexisNexisItemModel] | list[GenericItemModel]:
            try:
                if not isinstance(data, list):
                    raise TypeError()
                docs_type_0 = []
                _docs_type_0 = data
                for docs_type_0_item_data in (_docs_type_0):
                    docs_type_0_item = AcademicItemModel.from_dict(docs_type_0_item_data)



                    docs_type_0.append(docs_type_0_item)

                return docs_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, list):
                    raise TypeError()
                docs_type_1 = []
                _docs_type_1 = data
                for docs_type_1_item_data in (_docs_type_1):
                    docs_type_1_item = FullLexisNexisItemModel.from_dict(docs_type_1_item_data)



                    docs_type_1.append(docs_type_1_item)

                return docs_type_1
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            if not isinstance(data, list):
                raise TypeError()
            docs_type_2 = []
            _docs_type_2 = data
            for docs_type_2_item_data in (_docs_type_2):
                docs_type_2_item = GenericItemModel.from_dict(docs_type_2_item_data)



                docs_type_2.append(docs_type_2_item)

            return docs_type_2

        docs = _parse_docs(d.pop("docs"))


        query_result = cls(
            n_docs=n_docs,
            docs=docs,
        )


        query_result.additional_properties = d
        return query_result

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
