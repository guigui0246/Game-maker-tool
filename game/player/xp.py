from enum import Enum


class Difficulty(Enum):
    EASY = 1
    MEDIUM = 1.15
    HARD = 1.5
    INSANE = 2.0


class Experience:
    level: int
    xp: int
    _difficulty: float

    def __init__(self, level: int = 0, xp: int = 0, difficulty: float | Enum = Difficulty.MEDIUM):
        self.level = level
        self.xp = xp
        self._difficulty = difficulty.value if isinstance(difficulty, Enum) else difficulty

    def add_xp(self, amount: int) -> None:
        self.xp += amount
        while self.xp >= self.get_xp_to_next_level():
            self.xp -= self.get_xp_to_next_level()
            self.level += 1

    def get_xp_to_next_level(self) -> int:
        return int(100 * (self._difficulty ** self.level))

    @property
    def difficulty(self) -> float | Difficulty:
        i = filter(lambda x: x.value == self._difficulty, Difficulty)
        if i:
            return next(i)
        return self._difficulty

    @difficulty.setter
    def difficulty(self, value: float | Enum) -> None:
        if (value.value if isinstance(value, Enum) else value) <= 0:
            raise ValueError("Difficulty must be greater than 0.")
        self._difficulty = value.value if isinstance(value, Enum) else value
