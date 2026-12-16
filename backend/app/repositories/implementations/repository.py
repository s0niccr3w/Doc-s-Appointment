"""SQLAlchemy implementation of the generic repository.

Every write is committed immediately, so each call is its own unit of work.
"""

from typing import Generic, TypeVar

from sqlalchemy import ColumnElement, select
from sqlalchemy.orm import Session

from app.repositories.interfaces.i_repository import IRepository

T = TypeVar("T")


class Repository(IRepository[T], Generic[T]):
    def __init__(self, db: Session, model: type[T]) -> None:
        self._db = db
        self._model = model

    def get_by_id(self, id: int) -> T | None:
        return self._db.get(self._model, id)

    def get_all(self) -> list[T]:
        return list(self._db.scalars(select(self._model)))

    def add(self, entity: T) -> T:
        self._db.add(entity)
        self._commit()
        self._db.refresh(entity)
        return entity

    def update(self, entity: T) -> T:
        self._db.add(entity)
        self._commit()
        self._db.refresh(entity)
        return entity

    def delete(self, id: int) -> bool:
        entity = self.get_by_id(id)
        if entity is None:
            return False
        self._db.delete(entity)
        self._commit()
        return True

    def find(self, *criteria: ColumnElement[bool]) -> list[T]:
        return list(self._db.scalars(select(self._model).where(*criteria)))

    def first_or_default(self, *criteria: ColumnElement[bool]) -> T | None:
        return self._db.scalars(select(self._model).where(*criteria).limit(1)).first()

    def any(self, *criteria: ColumnElement[bool]) -> bool:
        return bool(self._db.scalar(select(select(self._model).where(*criteria).exists())))

    def _commit(self) -> None:
        try:
            self._db.commit()
        except Exception:
            self._db.rollback()
            raise
