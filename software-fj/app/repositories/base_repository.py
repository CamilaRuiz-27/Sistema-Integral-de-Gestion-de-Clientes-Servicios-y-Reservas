"""Repositorio base con operaciones comunes para almacenar datos en memoria."""

from __future__ import annotations

from abc import ABC
from typing import Callable, Generic, TypeVar

T = TypeVar("T")
Predicate = Callable[[T], bool]


class AbstractRepository(ABC, Generic[T]):
    """Repositorio genérico para datos de dominio en memoria."""

    def __init__(self, items: list[T] | None = None) -> None:
        self._items: list[T] = items if items is not None else []

    def add(self, item: T) -> T:
        self._items.append(item)
        return item

    def remove(self, item: T) -> None:
        self._items.remove(item)

    def list(self) -> list[T]:
        return list(self._items)

    def find(self, predicate: Predicate) -> T | None:
        return next((item for item in self._items if predicate(item)), None)

    def filter(self, predicate: Predicate) -> list[T]:
        return [item for item in self._items if predicate(item)]
