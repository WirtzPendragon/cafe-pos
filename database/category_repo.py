from database.connection import fetch_all
from models.entities import Category


def _to_category(row) -> Category:
    return Category(
        id=row["id"],
        name=row["name"],
        description=row["description"] or "",   # NULL di database -> "" di entity
    )


def get_categories() -> list[Category]:
    """Semua kategori, diurutkan berdasarkan id."""
    rows = fetch_all("SELECT id, name, description FROM categories ORDER BY id")
    return [_to_category(r) for r in rows]