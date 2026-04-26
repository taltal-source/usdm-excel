from dataclasses import dataclass, field


@dataclass
class Spec:
    id: str
    text: str
    confirm: str | None = None
    extras: dict[str, str] = field(default_factory=dict)


@dataclass
class Requirement:
    id: str
    text: str
    reason: str | None = None
    description: str | None = None
    specs: list[Spec] = field(default_factory=list)
    extras: dict[str, str] = field(default_factory=dict)


@dataclass
class Document:
    title: str
    meta: dict[str, str] = field(default_factory=dict)
    requirements: list[Requirement] = field(default_factory=list)
