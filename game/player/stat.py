class Stat(int):
    """
    A class that represents a statistic in a game.
    It is a subclass of int, so it behaves like an integer.
    """
    name: str

    def __new__(cls, name: str, value: int = 0):
        self = super().__new__(cls, value)
        self.name = name
        return self

    def __str__(self):
        return f"Stat({self.name}, {int(self)})"

    def __repr__(self):
        return f"{self.name}: {int(self)}"

    def __add__(self, value: int) -> "Stat":
        return Stat(self.name, int(self) + value)

    def __radd__(self, value: int) -> "Stat":
        return Stat(self.name, int(self) + value)

    def __rsub__(self, value: int) -> "Stat":
        return Stat(self.name, int(self) - value)

    def __sub__(self, value: int) -> "Stat":
        return Stat(self.name, int(self) - value)

    def __mod__(self, value: int) -> "Stat":
        return Stat(self.name, int(self) % value)

    def __rmod__(self, value: int) -> "Stat":
        return Stat(self.name, int(self) % value)

    def __mul__(self, value: int) -> "Stat":
        return Stat(self.name, int(self) * value)

    def __rmul__(self, value: int) -> "Stat":
        return Stat(self.name, int(self) * value)

    def __floordiv__(self, value: int) -> "Stat":
        return Stat(self.name, int(self) // value)

    def __rfloordiv__(self, value: int) -> "Stat":
        return Stat(self.name, int(self) // value)

    def __truediv__(self, value: int) -> "Stat":
        return Stat(self.name, int(self) // value)

    def __rtruediv__(self, value: int) -> "Stat":
        return Stat(self.name, int(self) // value)

    def __neg__(self) -> "Stat":
        return Stat(self.name, -int(self))

    def __pos__(self) -> "Stat":
        return Stat(self.name, +int(self))

    def __abs__(self) -> "Stat":
        return Stat(self.name, abs(int(self)))

    def __ceil__(self) -> "Stat":
        return Stat(self.name, super().__ceil__())

    def __floor__(self) -> "Stat":
        return Stat(self.name, super().__floor__())

    def __round__(self, n: int = 0) -> "Stat":  # type: ignore[override]
        return Stat(self.name, super().__round__(n))

    def __hash__(self) -> int:
        return hash((self.name, int(self)))

    def __pow__(self, value: int) -> "Stat":  # type: ignore[override]
        return Stat(self.name, int(self) ** value)

    def __rpow__(self, value: int) -> "Stat":  # type: ignore[override]
        return Stat(self.name, int(self) ** value)

    def __divmod__(self, value: int) -> "tuple[Stat, Stat]":  # type: ignore[override]
        return Stat(self.name, int(self) // value), Stat(self.name, int(self) % value)

    def __rdivmod__(self, value: int) -> "tuple[Stat, Stat]":  # type: ignore[override]
        return Stat(self.name, int(self) // value), Stat(self.name, int(self) % value)

    def __lshift__(self, value: int) -> "Stat":
        return Stat(self.name, int(self) << value)

    def __rlshift__(self, value: int) -> "Stat":
        return Stat(self.name, int(self) << value)

    def __rshift__(self, value: int) -> "Stat":
        return Stat(self.name, int(self) >> value)

    def __rrshift__(self, value: int) -> "Stat":
        return Stat(self.name, int(self) >> value)
