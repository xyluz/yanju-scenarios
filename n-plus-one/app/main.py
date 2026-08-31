from __future__ import annotations

import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import ForeignKey, create_engine, func, select
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    Session,
    mapped_column,
    relationship,
    sessionmaker,
)

DATABASE_URL = os.environ["DATABASE_URL"]
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=True)
SEED_COUNT = 20_000


class Base(DeclarativeBase):
    pass


class Author(Base):
    __tablename__ = "authors"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    posts: Mapped[list["Post"]] = relationship(back_populates="author")


class Post(Base):
    __tablename__ = "posts"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    author_id: Mapped[int] = mapped_column(ForeignKey("authors.id"))
    author: Mapped[Author] = relationship(back_populates="posts")


def seed() -> None:
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        count = session.scalar(select(func.count()).select_from(Post)) or 0
        if count:
            return
        session.add_all(
            [Author(id=i, name=f"Author {i}") for i in range(1, SEED_COUNT + 1)]
            + [Post(id=i, title=f"Post {i}", author_id=i) for i in range(1, SEED_COUNT + 1)]
        )
        session.commit()


@asynccontextmanager
async def lifespan(app: FastAPI):
    seed()
    yield


app = FastAPI(lifespan=lifespan)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/v1/posts")
def posts() -> list[dict[str, object]]:
    with SessionLocal() as session:
        rows = session.scalars(select(Post).order_by(Post.id)).all()
        payload = []
        for post in rows:
            author = session.get(Author, post.author_id)
            payload.append(
                {
                    "id": post.id,
                    "title": post.title,
                    "author": {"id": author.id, "name": author.name},
                }
            )
        return payload
