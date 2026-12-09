from enum import StrEnum

class FlattenedAnnotationSchemeLabelKind(StrEnum):
    BOOL = "bool"
    FLOAT = "float"
    INT = "int"
    INTEXT = "intext"
    MULTI = "multi"
    SINGLE = "single"
    STR = "str"

    def __str__(self) -> str:
        return str(self.value)
