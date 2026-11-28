import sys

from invoke import task

is_linux = sys.platform == 'linux'


@task
def run(c):
    """
    Run the app in web mode - hot reload enabled
    """
    c.run(
        "flet run recipe_app/main.py -r --ignore-dirs .flet",
        pty=is_linux,
    )


@task
def build(c):
    """
    Build Windows executable.
    """
    c.run("pyinstaller recipe_app.spec", pty=is_linux)


@task
def lint(c):
    c.run("isort .", pty=is_linux)
    c.run("flake8 .", pty=is_linux)
    c.run("mypy .", pty=is_linux)
