from enum import StrEnum

class AnnotationSchemeLabelKind(StrEnum):
    BOOL = "bool"
    FLOAT = "float"
    INT = "int"
    INTEXT = "intext"
    MULTI = "multi"
    SINGLE = "single"
    STR = "str"

    def __str__(self) -> str:
        return str(self.value)
