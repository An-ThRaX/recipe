import flet as ft
from db import init_db
from ui.main_view import main_view

init_db()


def main(page: ft.Page):
    main_view(page)


ft.run(main)
