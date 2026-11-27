import flet as ft
from services.categories import fetch_all_categories


def build_catalogue():
    return ft.Column(
        controls=[
            ft.Text("Catalogue", size=28, weight=ft.FontWeight.BOLD),
            *[ft.Text(c.title) for c in fetch_all_categories()]
        ],
        spacing=10,
    )
