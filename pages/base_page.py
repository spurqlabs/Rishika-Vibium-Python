from utils.vibium_helper import VibiumHelper
from utils.locator_reader import get_locator
from utils.config_reader import get_config


class BasePage:
    """
    Base class for all Page Objects.
    Provides access to VibiumHelper and locator resolution.
    """

    def __init__(self, vibium: VibiumHelper):
        self.vibium = vibium
        self.config = get_config()

    def find(self, page: str, element: str) -> str:
        """
        Resolve a locator from locators.json and return a usable selector or @ref.
        """
        locator = get_locator(page, element)
        return self.vibium.resolve_locator(locator)

    def click(self, page: str, element: str) -> None:
        """Find and click an element by page and element name from locators.json."""
        locator = get_locator(page, element)
        self.vibium.click_locator(locator)

    def fill(self, page: str, element: str, text: str) -> None:
        """Find and fill an element by page and element name from locators.json."""
        locator = get_locator(page, element)
        self.vibium.fill_locator(locator, text)

    def is_visible(self, page: str, element: str) -> bool:
        """Check visibility of an element using page/element name."""
        locator = get_locator(page, element)
        target = self.vibium.resolve_locator(locator)
        return self.vibium.is_visible(target)

    def get_text(self, page: str, element: str) -> str:
        """Get text of an element using page/element name."""
        locator = get_locator(page, element)
        target = self.vibium.resolve_locator(locator)
        return self.vibium.get_text(target)

    def wait_for_page_load(self) -> None:
        self.vibium.wait_for_load()

    def take_screenshot(self, name: str) -> None:
        import os
        from utils.config_reader import get_screenshots_dir
        screenshots_dir = get_screenshots_dir()
        os.makedirs(screenshots_dir, exist_ok=True)
        filepath = os.path.join(screenshots_dir, f'{name}.png')
        try:
            self.vibium.screenshot(filepath)
        except Exception:
            pass  # Never let a debug screenshot crash the test
