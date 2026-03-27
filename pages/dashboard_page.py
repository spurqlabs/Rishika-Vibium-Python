import time

from pages.base_page import BasePage
from utils.vibium_helper import VibiumHelper


class DashboardPage(BasePage):
    """Page Object for the Dashboard page."""

    PAGE = 'dashboardPage'

    def __init__(self, vibium: VibiumHelper):
        super().__init__(vibium)

    def is_dashboard_displayed(self) -> bool:
        """Verify the dashboard is loaded by checking the header."""
        try:
            self.vibium.wait_for_url('/dashboard/index', timeout_ms=10000)
            return True
        except Exception:
            return self.is_visible(self.PAGE, 'dashboardWidget')

    def navigate_to_leave(self) -> None:
        """Click the Leave item in the sidebar navigation."""
        self.click('leaveNavigation', 'leaveNavItem')
        self.wait_for_page_load()

    def logout(self) -> None:
        """Click user dropdown and select Logout."""
        self.click(self.PAGE, 'userDropdownTrigger')
        time.sleep(0.5)
        self.click(self.PAGE, 'logoutOption')
        self.wait_for_page_load()

    def get_logged_in_username(self) -> str:
        """Read the display name from the top-right user profile dropdown."""
        try:
            self.vibium.wait_for_element('.oxd-userdropdown-name', timeout_ms=5000)
            return self.vibium.get_text('.oxd-userdropdown-name')
        except Exception:
            return ''

    def get_page_title(self) -> str:
        return self.vibium.get_title()
