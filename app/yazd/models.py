from dataclasses import dataclass, field

from .constants import DocumentType, University

@dataclass(frozen=True)

class SubTemplate:
    id: str
    order: int
    title_fa: str
    document_type: DocumentType | None = None
    disabled: bool = False

@dataclass(frozen=True)
class UniversityTemplate:

    University: University
    subtemplates: tuple = ()
    titles: dict = field(default_factory=dict)

@dataclass(frozen=True)
class Part:
    order: int
    id: str
    title_fa: str
    required: bool

