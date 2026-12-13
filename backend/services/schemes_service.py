"""Government agriculture schemes service backed by SQLite."""

from typing import Optional

from ..database import db_session


def list_schemes(search: Optional[str] = None, category: Optional[str] = None) -> dict:
    """Return agriculture schemes with optional text search and category filter."""
    query = "SELECT * FROM schemes WHERE 1=1"
    params: list[str] = []

    if category and category.strip() and category.strip().lower() != "all":
        query += " AND LOWER(category) = ?"
        params.append(category.strip().lower())

    if search and search.strip():
        like = f"%{search.strip().lower()}%"
        query += (
            " AND (LOWER(name_en) LIKE ? OR LOWER(description_en) LIKE ? "
            "OR name_kn LIKE ? OR description_kn LIKE ?)"
        )
        params.extend([like, like, like, like])

    query += " ORDER BY id ASC"

    with db_session() as conn:
        rows = [dict(r) for r in conn.execute(query, params).fetchall()]
        categories = [
            r[0]
            for r in conn.execute(
                "SELECT DISTINCT category FROM schemes ORDER BY category ASC"
            ).fetchall()
        ]

    return {
        "categories": categories,
        "count": len(rows),
        "schemes": rows,
    }
