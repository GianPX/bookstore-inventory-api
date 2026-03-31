from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone
from typing import Any


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


DEFAULT_BOOKS: list[dict[str, Any]] = [
    {
        "id": 1,
        "title": "El Quijote",
        "author": "Miguel de Cervantes",
        "isbn": "978-84-376-0494-7",
        "cost_usd": 15.99,
        "selling_price_local": None,
        "stock_quantity": 25,
        "category": "Literatura Clasica",
        "supplier_country": "ES",
        "created_at": "2025-01-15T10:30:00Z",
        "updated_at": "2025-01-15T10:30:00Z",
    }
]


class BookRepository:

    def __init__(self, initial_data: list[dict[str, Any]] | None = None) -> None:
        seed_data = initial_data if initial_data is not None else DEFAULT_BOOKS
        self._books: dict[int, dict[str, Any]] = {
            int(book["id"]): deepcopy(book) for book in seed_data
        }
        self._next_id = max(self._books.keys(), default=0) + 1

    def list_all(
        self,
        page: int | None = None,
        page_size: int | None = None,
        category: str | None = None,
        threshold: int | None = None,
    ) -> list[dict[str, Any]]:
        books = [deepcopy(self._books[book_id]) for book_id in sorted(self._books.keys())]

        if category:
            category_normalized = category.strip().lower()
            books = [
                book for book in books
                if str(book.get("category", "")).strip().lower() == category_normalized
            ]

        if isinstance(threshold, int):
            books = [
                book for book in books
                if int(book.get("stock_quantity", 0)) <= threshold
            ]

        if page is None and page_size is None:
            return books

        safe_page = page if isinstance(page, int) and page > 0 else 1
        safe_page_size = page_size if isinstance(page_size, int) and page_size > 0 else 10
        start = (safe_page - 1) * safe_page_size
        end = start + safe_page_size
        return books[start:end]

    def get_by_id(self, book_id: int) -> dict[str, Any] | None:
        book = self._books.get(book_id)
        return deepcopy(book) if book is not None else None

    def create(self, book_data: dict[str, Any]) -> dict[str, Any]:
        now_iso = _utc_now_iso()
        book = deepcopy(book_data)
        book["id"] = self._next_id
        book.setdefault("created_at", now_iso)
        book.setdefault("updated_at", now_iso)

        self._books[self._next_id] = book
        self._next_id += 1
        return deepcopy(book)

    def update(self, book_id: int, updates: dict[str, Any]) -> dict[str, Any] | None:
        current = self._books.get(book_id)
        if current is None:
            return None

        updated = deepcopy(current)
        payload = deepcopy(updates)
        payload.pop("id", None)
        payload.pop("created_at", None)

        updated.update(payload)
        updated["updated_at"] = _utc_now_iso()
        self._books[book_id] = updated
        return deepcopy(updated)

    def delete(self, book_id: int) -> bool:
        if book_id not in self._books:
            return False
        del self._books[book_id]
        return True


book_repository = BookRepository()
