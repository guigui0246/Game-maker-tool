from typing import Any, ClassVar, final


class _GenericEvent:
    # Just exists to avoid duplication of data for Event

    @property
    def type(self) -> int: ...
    __dict__: dict[str, Any]
    __hash__: ClassVar[None]  # type: ignore[assignment]

    def __init__(
        self, type: int, dict: dict[str, Any] = ..., **kwargs: Any
    ) -> None: ...
    def __getattr__(self, name: str) -> Any: ...
    def __setattr__(self, name: str, value: Any) -> None: ...
    def __delattr__(self, name: str) -> None: ...
    def __bool__(self) -> bool: ...

    # this is at the bottom because mypy complains if this declaration comes
    # before any uses of the dict[] typehinting because of the same naming
    @property
    def dict(self) -> dict[str, Any]: ...


@final
class Event(_GenericEvent):
    pass
