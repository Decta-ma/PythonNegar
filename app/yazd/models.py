from dataclasses import dataclass, field
from typing import Optional

from .constants import DocumentType, University

@dataclass(frozen=True)

class SubTemplate:
    id: str
    order: int
    title_fa: str
    document_type: Optional[DocumentType] = None
    disabled: bool = False

@dataclass(frozen=True)
class UniversityTemplate:
    university: University
    subtemplates: tuple = ()
    titles: dict = field(default_factory=dict)

@dataclass(frozen=True)
class Part:
    order: int
    id: str
    title_fa: str
    required: bool


@dataclass(frozen=True)
class Group:
    fa: str
    en: str

@dataclass(frozen=True)
class Department:
    fa: str
    en: str
    groups: tuple = ()