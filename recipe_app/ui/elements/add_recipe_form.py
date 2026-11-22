import flet as ft
from db import engine
from db.models import Category, Recipe
from sqlmodel import Session, select


def open_add_recipe_modal(page: ft.Page, on_added_callback):

    def validate_field(e):
        field = e.control
        if field.value.strip():
            field.error = None
            page.update()

    title_input = ft.TextField(
        label="Title",
        width=300,
        on_change=validate_field
    )
    category_input = ft.TextField(
        label="Category",
        width=300,
        on_change=validate_field
    )
    ingredients_input = ft.TextField(
        label="Ingredients", width=300, multiline=True
    )
    instructions_input = ft.TextField(
        label="Instructions", width=300, multiline=True
    )

    # instantiate the modal
    modal = ft.AlertDialog(modal=True)
    # internal state to switch view of the form in case of canceling with
    # fields filled in
    confirming = False

    def build_form():
        # construc the recipe adding form

        modal.title = ft.Text("Add a new recipe")
        modal.content = ft.Column(
            [
                title_input,
                category_input,
                ingredients_input,
                instructions_input
            ],
            tight=True
        )
        modal.actions = [
            ft.Button("Submit", on_click=submit_recipe),
            ft.TextButton("Cancel", on_click=lambda e: close_modal())
        ]

    def build_confirmation():
        # construct the confirm cancel modal

        modal.title = ft.Text("Unsaved changes")
        modal.content = ft.Text(
            "You have unsaved recipe. Are you sure you want to cancel?"
        )

        modal.actions = [
            ft.TextButton('Cancel', on_click=lambda e: restore_form()),
            ft.TextButton('Confirm', on_click=lambda e: close_and_reset()),
        ]

    def restore_form():
        nonlocal confirming
        confirming = False
        build_form()
        page.update()

    def close_and_reset():
        page.pop_dialog()

    def close_modal():
        nonlocal confirming
        # If form is empty, just close
        if not any([
            title_input.value.strip(),
            category_input.value.strip(),
            ingredients_input.value.strip(),
            instructions_input.value.strip()
        ]):
            page.pop_dialog()
            return

        # do nothing if confirmation is already ON
        if confirming:
            return

        confirming = True
        # Otherwise, ask for confirmation
        build_confirmation()
        page.update()

    def submit_recipe(e):
        has_error = False
        local_title = title_input.value.strip()
        local_category = category_input.value.strip()
        local_ingredients = ingredients_input.value.strip()
        local_instructions = instructions_input.value.strip()

        if not local_title:
            title_input.error = 'Required field. Please fill.'
            has_error = True
        else:
            title_input.error = None

        if not local_category:
            category_input.error = 'Required field. Please fill.'
            has_error = True
        else:
            category_input.error = None

        if has_error:
            page.update()
            return

        with Session(engine) as session:
            # Check if category exists
            category = session.exec(
                select(Category).where(Category.title == local_category)
            ).first()

            if not category:
                category = Category(title=local_category)
                session.add(category)
                session.commit()
                session.refresh(category)

            # Add recipe
            recipe = Recipe(
                title=local_title,
                category=category,
                ingredients=local_ingredients,
                instructions=local_instructions,
            )
            session.add(recipe)
            session.commit()
        close_and_reset()
        on_added_callback()

    build_form()

    page.show_dialog(modal)
