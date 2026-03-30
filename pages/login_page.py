from pages.base_page import BasePage
from utils.vibium_helper import VibiumHelper
from utils.config_reader import get_login_url


class LoginPage(BasePage):
    """Page Object for the Login page."""

    PAGE = 'loginPage'

    def __init__(self, vibium: VibiumHelper):
        super().__init__(vibium)

    def navigate(self) -> None:
        """Navigate to the login page."""
        self.vibium.navigate(get_login_url())
        self.wait_for_page_load()
        self.vibium.wait_for_element('.orangehrm-login-container', timeout_ms=30000)
        self.vibium.wait_for_element("input[name='username']", timeout_ms=10000)

    def enter_username(self, username: str) -> None:
        self.fill(self.PAGE, 'usernameInput', username)

    def enter_password(self, password: str) -> None:
        self.fill(self.PAGE, 'passwordInput', password)

    def click_login(self) -> None:
        self.click(self.PAGE, 'loginButton')

    def login(self, username: str, password: str) -> None:
        """Complete login flow."""
        self.enter_username(username)
        self.enter_password(password)
        self.click_login()

    def get_error_message(self) -> str:
        """Return the error alert text after a failed login attempt."""
        return self.get_text(self.PAGE, 'errorAlert')

    def is_error_displayed(self) -> bool:
        return self.is_visible(self.PAGE, 'errorAlert')

    def is_login_page_displayed(self) -> bool:
        return self.is_visible(self.PAGE, 'loginCard')
