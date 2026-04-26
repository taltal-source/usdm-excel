from dataclasses import dataclass, field


@dataclass
class Spec:
    id: str            # SPEC-NNN-MM-LL
    text: str
    confirm: str | None = None
    extras: dict[str, str] = field(default_factory=dict)


@dataclass
class SubRequirement:
    id: str            # REQ-NNN-MM
    text: str
    reason: str | None = None
    description: str | None = None
    specs: list[Spec] = field(default_factory=list)
    extras: dict[str, str] = field(default_factory=dict)


@dataclass
class Requirement:
    id: str            # REQ-NNN
    text: str
    background: str | None = None
    user_story: list[str] = field(default_factory=list)
    sub_requirements: list[SubRequirement] = field(default_factory=list)
    extras: dict[str, str] = field(default_factory=dict)


@dataclass
class Document:
    title: str
    meta: dict[str, str] = field(default_factory=dict)
    requirements: list[Requirement] = field(default_factory=list)
