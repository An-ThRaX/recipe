from os import environ
from pathlib import Path

from sqlmodel import SQLModel, create_engine

STORAGE_PATH = Path(
    environ.get(
        "FLET_APP_STORAGE_DATA",
        Path(__file__).parent.parent / ".flet/storage/data"
    )
)

# create the path in case it's not there
STORAGE_PATH.mkdir(
    parents=True,
    exist_ok=True
)

engine = create_engine(
    f"sqlite:///{STORAGE_PATH.as_posix()}/recipes.db",
    echo=False,
)


def init_db():
    SQLModel.metadata.create_all(engine)


init_db()
