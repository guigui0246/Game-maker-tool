from abc import ABCMeta, abstractmethod
import pickle
from typing import Protocol, Self


class SaveablePrototype(Protocol):
    def save(self, file_path: str) -> None:
        ...

    @classmethod
    def load(cls, file_path: str) -> Self:
        ...


class Saveable(metaclass=ABCMeta):
    @abstractmethod
    def save_format(self) -> bytes:
        ...

    def save(self, file_path: str):
        try:
            data = self.save_format()
        except NotImplementedError:
            data = pickle.dumps(self)
        with open(file_path, "wb") as file:
            file.write(data)

    @classmethod
    @abstractmethod
    def load_format(cls, data: bytes) -> Self:
        ...

    @classmethod
    def load(cls, file_path: str) -> Self:
        with open(file_path, "rb") as file:
            data = file.read()
        try:
            obj = cls.load_format(data)
        except NotImplementedError:
            try:
                obj = pickle.loads(data)
            except Exception as e:
                raise ValueError(f"Failed to load object from {file_path}: {e}")
        return obj

    def __reduce__(self):
        return super().__reduce__()
