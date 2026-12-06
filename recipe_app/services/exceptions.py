class CategoryExists(Exception):
    """
    Raised when the user tries to add a new category that
    already exists in the DB.
    """
    def __init__(self, title: str) -> None:
        super().__init__(
            f'The used category title, "{title}" is already in the DB.'
        )


class CategoryInvalid(Exception):
    """
    Raised when the user tries to add a new category that
    is made of white spaces only or an empty string.
    """
    def __init__(self) -> None:
        super().__init__(
            'The title has an invalid format - either an '
            'empty string or white spaces only.'
        )
