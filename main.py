from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from typing import List, Optional
import sqlite3


DB_PATH = 'items.db'


def init_db():
    """Создает базу при старте"""

    conn = sqlite3.connect(DB_PATH)

    try:
        cur = conn.cursor()

        cur.execute("""
        CREATE TABLE IF NOT EXISTS items (
            item_id integer PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            completed INTEGER NOT NULL DEFAULT 0 CHECK (completed IN (0, 1))
        );
        """)

        conn.commit()

    finally:
        conn.close()


class ItemToDo(BaseModel):
    item_id: int
    title: str
    description: Optional[str] = Field(None, min_length=1, max_length=255)
    completed: bool = False


app = FastAPI(title="ToDo service")

init_db()


@app.post(
    "/items",
    response_model=ItemToDo,
    status_code=status.HTTP_201_CREATED,
)
def create_item_todo(itemtodo: ItemToDo):

    if not itemtodo.title:

        raise HTTPException(
            status_code=422,
            detail="Нужно название задачи",
        )

    conn = sqlite3.connect(DB_PATH)

    cur = conn.execute(
        "INSERT INTO items (title, description, completed) VALUES (?, ?, ?)",
        (itemtodo.title, itemtodo.description, int(itemtodo.completed)),
    )

    conn.commit()

    row = conn.execute(
        "SELECT * FROM items WHERE item_id = ?", (cur.lastrowid,)
    ).fetchone()
    conn.close()

    return ItemToDo(
        item_id=row[0],
        title=row[1],
        description=row[2],
        completed=bool(row[3])
    )


@app.get("/items", response_model=List[ItemToDo])
def list_items(skip: int = 0, limit: int = 100):

    conn = sqlite3.connect(DB_PATH)

    rows = conn.execute(
        "SELECT * FROM items ORDER BY item_id LIMIT ? OFFSET ?",
        (limit, skip),
    ).fetchall()

    conn.close()

    return [
        ItemToDo(
            item_id=r[0],
            title=r[1],
            description=r[2],
            completed=bool(r[3])
        )
        for r in rows
    ]


@app.get(
    "/items/{item_id}",
    response_model=ItemToDo
)
def get_item(item_id: int):

    conn = sqlite3.connect(DB_PATH)

    row = conn.execute(
        "SELECT * FROM items WHERE item_id = ?", (item_id,)
    ).fetchone()
    conn.close()

    if row is None:
        raise HTTPException(status_code=404, detail="Такой задачи не найдено")

    return ItemToDo(
        item_id=row[0],
        title=row[1],
        description=row[2],
        completed=bool(row[3])
    )


@app.put(
    "/items/{item_id}",
    response_model=ItemToDo
)
def update_item(item_id: int, payload: ItemToDo):

    fields = payload.model_dump(exclude_unset=True)

    fields.pop("item_id", None)

    if not fields:
        return get_item(item_id)

    if "completed" in fields:
        fields["completed"] = int(fields["completed"])

    set_clause = ", ".join(f"{name} = ?" for name in fields)

    values = list(fields.values()) + [item_id]

    conn = sqlite3.connect(DB_PATH)

    cur = conn.execute(
        f"UPDATE items SET {set_clause} WHERE item_id = ?", values
    )
    if cur.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Такой задачи не найдено")

    conn.commit()

    row = conn.execute(
        "SELECT * FROM items WHERE item_id = ?", (item_id,)
    ).fetchone()

    conn.close()

    return ItemToDo(
        item_id=row[0],
        title=row[1],
        description=row[2],
        completed=bool(row[3])
    )


@app.delete(
    "/items/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_item(item_id: int):

    conn = sqlite3.connect(DB_PATH)

    cur = conn.execute("DELETE FROM items WHERE item_id = ?", (item_id,))

    if cur.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Такой задачи нет")

    conn.commit()
    conn.close()

    return None
