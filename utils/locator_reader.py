import json
import os

_LOCATORS_DIR = os.path.join(os.path.dirname(__file__), '..', 'locators')

_page_cache: dict = {}


def get_page_locators(page: str) -> dict:
    """Load and cache locators for a specific page from its dedicated JSON file."""
    if page not in _page_cache:
        file_path = os.path.join(_LOCATORS_DIR, f'{page}.json')
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Locator file not found: {file_path}")
        with open(file_path, 'r') as f:
            _page_cache[page] = json.load(f)
    return _page_cache[page]


def get_locator(page: str, element: str) -> dict:
    page_locators = get_page_locators(page)
    locator = page_locators.get(element)
    if not locator:
        raise KeyError(f"Element '{element}' not found in {page}.json")
    return locator


def get_strategy(page: str, element: str) -> str:
    return get_locator(page, element)['strategy']


def get_value(page: str, element: str) -> str:
    return get_locator(page, element)['value']
