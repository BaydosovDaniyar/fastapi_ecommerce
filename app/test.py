from app.database import SessionLocal
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.models.categories import Category

if __name__ == "__main__":
    db = SessionLocal()
    try:
        rows = db.scalars(select(Category)).all()
        print(rows)
    finally:
        db.close()