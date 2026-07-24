from typing import Any, Callable, ClassVar, Generic, Iterable, Protocol, TypeVar, cast
import weakref


class SupportsAddSub(Protocol):
    def __init__(self) -> None:
        ...

    def __add__(self, other: Any) -> Any:
        ...

    def __sub__(self, other: Any) -> Any:
        ...


class SupportsRAddRSub(Protocol):
    def __init__(self) -> None:
        ...

    def __radd__(self, other: Any) -> Any:
        ...

    def __rsub__(self, other: Any) -> Any:
        ...


class SupportsAddRSub(Protocol):
    def __init__(self) -> None:
        ...

    def __add__(self, other: Any) -> Any:
        ...

    def __sub__(self, other: Any) -> Any:
        ...


class SupportsRAddSub(Protocol):
    def __init__(self) -> None:
        ...

    def __radd__(self, other: Any) -> Any:
        ...

    def __rsub__(self, other: Any) -> Any:
        ...


type SupportsAddOrRAddAndSubOrRSub = SupportsAddSub | SupportsRAddRSub | SupportsAddRSub | SupportsRAddSub

T = TypeVar("T", bound=SupportsAddOrRAddAndSubOrRSub)
U = TypeVar("U", bound=SupportsAddOrRAddAndSubOrRSub)


class LinkedPoints(Generic[T]):
    groups: ClassVar[dict[str, list[weakref.ReferenceType["LinkedPoints[Any]"]]]] = {}
    points: ClassVar[dict[str, Any]] = {}

    def __init__(self, group: str, cost: T, effects: Iterable[Any], activated: bool = False) -> None:
        self.group: str = group
        self.status: bool = activated
        # let's assume __add__ is defined even if __radd__ is the only one that's defined
        self.cost: SupportsAddSub = cast(SupportsAddSub, cost)
        self.effects: list[Any] = list(effects)
        if group not in LinkedPoints.groups:
            LinkedPoints.groups[group] = []
            LinkedPoints.points[group] = type(cost)()
        LinkedPoints.groups[group].append(weakref.ref(self))

    def __del__(self):
        if self.group in LinkedPoints.groups:
            LinkedPoints.groups[self.group] = [
                ref for ref in LinkedPoints.groups[self.group] if ref() is not None
            ]
            if not LinkedPoints.groups[self.group]:
                del LinkedPoints.groups[self.group]
                del LinkedPoints.points[self.group]

    def __add__(self, other: "LinkedPoints[U]") -> "LinkedPoints[T | U]":
        """
        Add two linked points of the same group.

        This will return a new linked point with the sum of the costs and the effects of both linked points.
        The new linked point will not be activated. If you want to activate it, you have to do it manually.

        This will not modify or deactivate the original linked points. If you want to do that, you have to do it manually.

        :param other: The other linked point to add.
        :return: A new linked point with the sum of the costs and the effects of both linked points.
        :raises TypeError: If the two linked points cost cannot be added.
        :raises NotImplementedError: If the two linked points are not of the same group.
        """
        if self.group == other.group:
            value: T | U
            try:
                value = self.cost + other.cost
            except TypeError as err:
                try:
                    value = other.cost + self.cost
                except TypeError as err2:
                    last_cause = err2.__cause__
                    while last_cause is not None and last_cause.__cause__ is not None:
                        last_cause = last_cause.__cause__
                    if last_cause is not None:
                        last_cause.__cause__ = err
                    else:
                        err2.__cause__ = err
                    raise TypeError(
                        f"Cannot add {type(self.cost)} to {type(other.cost)} in group {self.group}"
                    ) from err2
            return LinkedPoints[type(value)](self.group, value, self.effects + other.effects)
        raise NotImplementedError("Cannot add different groups of linked points")

    def activate(
        self,
        callable: Callable[[Any], None] | None = None,
        method_call: str | Iterable[str] | None = None,
        *method_args: Any
            ) -> list[Any]:
        """
        Activate this linked point **paying** (- operation) the cost and returning the effects.

        Call effect.method_call(*method_args) for each effect in the effects list.
        If method_call is a list, call effect.method_call(*method_args) for each effect in the effects list.

        Call callable(effect) for each effect in the effects list. Catches any exception and ignores it.

        :param callable: The callable to call on each effect. If None, do not call any callable.
        :param method_call: The method(s) to call on each effect. If None, do not call any method.
        :param *method_args: The arguments to pass to the method.
        :return: The effects of this linked point.
        :raises ValueError: If the linked point is already activated.
        """
        if self.status:
            raise ValueError("Cannot activate an already activated linked point")
        LinkedPoints.points[self.group] -= self.cost
        self.status = True
        if callable is not None:
            for effect in self.effects:
                try:
                    callable(effect)
                except Exception:
                    pass
        if method_call is not None:
            if isinstance(method_call, str):
                method_call = [method_call]
            for effect in self.effects:
                for method in method_call:
                    if hasattr(effect, method):
                        getattr(effect, method)(*method_args)
        return self.effects.copy()

    def deactivate(
        self,
        callable: Callable[[Any], None] | None = None,
        method_call: str | Iterable[str] | None = None,
        *method_args: Any
            ) -> list[Any]:
        """
        Deactivate this linked point **recovering** (+ operation) the cost and returning the effects.

        Call effect.method_call(*method_args) for each effect in the effects list.
        If method_call is a list, call effect.method_call(*method_args) for each effect in the effects list.

        Call callable(effect) for each effect in the effects list. Catches any exception and ignores it.

        :param callable: The callable to call on each effect. If None, do not call any callable.
        :param method_call: The method(s) to call on each effect. If None, do not call any method.
        :param *method_args: The arguments to pass to the method.
        :return: The effects of this linked point.
        :raises ValueError: If the linked point is already deactivated.
        """
        if not self.status:
            raise ValueError("Cannot deactivate an already deactivated linked point")
        LinkedPoints.points[self.group] += self.cost
        self.status = False
        if callable is not None:
            for effect in self.effects:
                try:
                    callable(effect)
                except Exception:
                    pass
        if method_call is not None:
            if isinstance(method_call, str):
                method_call = [method_call]
            for effect in self.effects:
                for method in method_call:
                    if hasattr(effect, method):
                        getattr(effect, method)(*method_args)
        return self.effects.copy()

    def get_effects(self) -> list[Any]:
        """Get the effects of this linked point."""
        return self.effects.copy()
