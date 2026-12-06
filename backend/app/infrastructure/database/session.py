from sqlalchemy.orm import sessionmaker, Session

from backend.app.infrastructure.database.connection import engine


SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False
)


def get_db():
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()