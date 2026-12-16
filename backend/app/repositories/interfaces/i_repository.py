"""Generic repository contract shared by every entity."""

from abc import ABC, abstractmethod
from typing import Generic, TypeVar

from sqlalchemy import ColumnElement

T = TypeVar("T")


class IRepository(ABC, Generic[T]):
    @abstractmethod
    def get_by_id(self, id: int) -> T | None: ...

    @abstractmethod
    def get_all(self) -> list[T]: ...

    @abstractmethod
    def add(self, entity: T) -> T: ...

    @abstractmethod
    def update(self, entity: T) -> T: ...

    @abstractmethod
    def delete(self, id: int) -> bool: ...

    @abstractmethod
    def find(self, *criteria: ColumnElement[bool]) -> list[T]:
        """All rows matching every criterion, e.g. ``find(User.role == "Doctor")``."""

    @abstractmethod
    def first_or_default(self, *criteria: ColumnElement[bool]) -> T | None: ...

    @abstractmethod
    def any(self, *criteria: ColumnElement[bool]) -> bool: ...


