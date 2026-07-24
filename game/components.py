from typing import Type, TypeVar, Generic, get_args

T = TypeVar("T")


class Component(Generic[T]):
    def __init__(self, value: T):
        self._data: T = value
        self._type: Type[T] = get_args(self.__orig_class__)[0] if hasattr(  # type: ignore
            self, '__orig_class__') else type(value)

    def get_data(self) -> T:
        return self._data

    def get_type(self) -> type:
        return self._type
