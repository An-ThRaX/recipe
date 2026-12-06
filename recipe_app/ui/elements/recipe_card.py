import flet as ft

from ui.formatting import display_title


class RecipeCard(ft.Card):
    def __init__(self, recipe):
        self.recipe = recipe
        super().__init__()

    def _card_content(self, recipe) -> ft.Container:
        # this here defines the contents of each recipe card
        _card_content = ft.Container(
            padding=10,
            content=ft.Column(
                [
                    ft.Text(
                        display_title(recipe["title"]),
                        size=18,
                        weight=ft.FontWeight.BOLD,
                    ),
                ]
            ),
        )
        return _card_content

    def card(self) -> ft.Card:
        # this here defines the aspect of each recipe card
        _card = ft.Card(
            width=300,
            content=self._card_content(self.recipe),
            bgcolor=ft.Colors.BLUE,
        )
        return _card
