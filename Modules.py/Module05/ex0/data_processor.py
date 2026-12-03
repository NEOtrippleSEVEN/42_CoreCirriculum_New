from abc import ABC, abstractmethod
from typing import Any

class DataProcessor(ABC):
    def __init__(self) -> None:
        self._items: list[str] = []
        self._rank: int = 0
        self._total: int = 0

    @abstractmethod
    def validate(self, data: Any) -> bool: ...

    @abstractmethod
    def ingest(self, data: Any) -> None: ...

    def output(self) -> tuple[int, str]:
        rank = self._rank
        self._rank += 1
        value = self._items.pop(0)
        return rank, value


class NumericProcessor(DataProcessor):

    def validate(self, data: Any) -> bool:
        if isinstance(data, int | float):
            return True
        if isinstance(data, list) and all(
                isinstance(x, int | float)
                for x in data):
            return True
        return False

    def ingest(self, data: int | float | list[int | float]) -> None:
        if not self.validate(data):
            raise ValueError("Improper numeric data")
        if isinstance(data, list):
            for x in data:
                self._items.append(str(x))
                self._total += 1
        else:
            self._items.append(str(data))
            self._total += 1


class TextProcessor(DataProcessor):
    def validate(self, data: Any) -> bool:
        if isinstance(data, str):
            return True
        if isinstance(data, list) and all(isinstance(x, str) for x in data):
            return True
        return False

    def ingest(self, data: str | list[str]) -> None:
        if not self.validate(data):
            raise ValueError("improper text data")

        if isinstance(data, list):
            for x in data:
                self._items.append(x)
                self._total += 1
        else:
            self._items.append(data)
            self._total += 1


class LogProcessor(DataProcessor):

    def validate(self, data: Any) -> bool:
        if isinstance(data, dict) and (
                "log_Level" in data and "log_message" in data):
            return True
        if isinstance(data, list) and all(
            isinstance(x, dict)
            and "log_level" in x
            and "log_message"
            in x for x in data
        ):
            return True
        return False

    def ingest(self, data: Any) -> None:
        if not self.validate(data):
            raise ValueError("Improper log data")
        if isinstance(data, list):
            for x in data:
                self._items.append(
                    f"{x['log_level']}: {x['log_message']}")
                self._total += 1
        else:
            self._items.append(
                f"{data['log_level']}: {data['log_message']}")
            self._total += 1
