from db import engine
from db.models import Category
from sqlalchemy import select
from sqlmodel import Session
from services.title_rules import (
    normalise_title,
    is_unique,
    is_title_blank,
)
from sqlalchemy.exc import IntegrityError
from services.exceptions import CategoryExists, CategoryInvalid


def add_category(
        title: str
) -> int:
    # check that the "title" is not white spaces only or empty string
    if is_title_blank(title):
        raise CategoryInvalid

    n_title = normalise_title(title)

    category_names = [
        cat.title for cat in fetch_all_categories()
    ]

    # check if the "title" is present already in the DB.
    if not is_unique(n_title, category_names):
        raise CategoryExists(n_title)

    try:
        with Session(engine) as session:
            category = Category(
                title=n_title,
            )
            session.add(category)
            session.commit()

            # this assert is just to silence mypy
            assert isinstance(category.id, int)
            return category.id

    except IntegrityError as e:
        # This is a safety net triggered by sqlalchemy.
        # It will be raised when sql finds two identical entries within itself.
        # this is expected to never be triggered, unless two identical
        # categories are sent to the DB at the same time
        raise CategoryExists(n_title) from e


def fetch_all_categories():
    with Session(engine) as session:
        categories = session.exec(
            select(Category)
        ).scalars().all()

        return categories
