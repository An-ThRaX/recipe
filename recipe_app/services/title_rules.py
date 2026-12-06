def normalise_title(input_text: str) -> str:
    return " ".join(input_text.split()).lower()


def is_unique(new_item: str, items_list: list[str]) -> bool:
    return new_item not in items_list


def is_title_blank(input_text: str) -> bool:
    return not input_text or input_text.isspace()
