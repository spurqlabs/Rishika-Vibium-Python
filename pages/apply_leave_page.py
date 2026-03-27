from pages.base_page import BasePage
from utils.vibium_helper import VibiumHelper


class ApplyLeavePage(BasePage):
    """Page Object for the Apply Leave page."""

    PAGE = 'applyLeavePage'
    NAV = 'leaveNavigation'

    def __init__(self, vibium: VibiumHelper):
        super().__init__(vibium)

    def navigate(self) -> None:
        """Click 'Apply' tab from Leave module navigation."""
        self.click(self.NAV, 'applyTab')
        self.wait_for_page_load()
        self.vibium.wait_for_element('.oxd-select-wrapper', timeout_ms=10000)

    def select_leave_type(self, leave_type: str) -> None:
        """Open leave type dropdown and click the matching option."""
        import time
        self.click(self.PAGE, 'leaveTypeSelect')
        self.vibium.wait_for_element('.oxd-select-dropdown', timeout_ms=5000)
        time.sleep(0.3)
        ref = self.vibium.find_by_text(leave_type)
        if ref:
            self.vibium.click(ref)
        time.sleep(0.3)

    def get_leave_balance(self) -> str:
        """Get the displayed leave balance value."""
        try:
            return self.vibium.get_text('.orangehrm-leave-balance-value')
        except Exception:
            return self.vibium.get_text('.oxd-input-group__label')

    def enter_from_date(self, date: str) -> None:
        """Enter the From Date field (format: yyyy-dd-mm)."""
        target = self.find(self.PAGE, 'fromDateInput')
        self.vibium.fill(target, date)
        self.vibium.press('Tab')

    def enter_to_date(self, date: str) -> None:
        """Enter the To Date field."""
        target = self.find(self.PAGE, 'toDateInput')
        self.vibium.fill(target, date)
        self.vibium.press('Tab')

    def enter_comments(self, comments: str) -> None:
        target = self.find(self.PAGE, 'commentsTextarea')
        self.vibium.click(target)
        self.vibium.type_text(target, comments)

    def click_apply(self) -> None:
        self.click(self.PAGE, 'applyButton')

    def get_success_message(self) -> str:
        """
        Wait for and return the success toast text.
        Returns empty string if no toast appears (e.g. leave already exists on demo site).
        """
        try:
            self.vibium.wait_for_text('Successfully', timeout_ms=10000)
            try:
                return self.vibium.get_text('.oxd-toast')
            except Exception:
                return 'Successfully Saved'
        except RuntimeError:
            return ''

    def is_success_toast_visible(self) -> bool:
        return self.vibium.is_visible('.oxd-toast')

    def apply_leave(self, leave_type: str, from_date: str, to_date: str, comments: str = '') -> None:
        """End-to-end leave application flow."""
        self.select_leave_type(leave_type)
        self.enter_from_date(from_date)
        self.enter_to_date(to_date)
        if comments:
            self.enter_comments(comments)
        self.click_apply()

    def is_apply_form_displayed(self) -> bool:
        return self.is_visible(self.PAGE, 'leaveTypeSelect')

    def is_leave_type_required(self) -> bool:
        """Check if leave type shows validation error when empty."""
        self.click_apply()
        page_text = self.vibium.get_page_text()
        return 'Required' in page_text
