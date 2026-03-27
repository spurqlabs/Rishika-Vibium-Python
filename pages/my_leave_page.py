from pages.base_page import BasePage
from utils.vibium_helper import VibiumHelper


class MyLeavePage(BasePage):
    """Page Object for the My Leave page."""

    PAGE = 'myLeavePage'
    NAV = 'leaveNavigation'

    def __init__(self, vibium: VibiumHelper):
        super().__init__(vibium)

    def navigate(self) -> None:
        """Click 'My Leave' tab from Leave module navigation."""
        self.click(self.NAV, 'myLeaveTab')
        self.wait_for_page_load()
        self.vibium.wait_for_element('button[type="submit"]', timeout_ms=10000)

    def set_from_date(self, date: str) -> None:
        target = self.find(self.PAGE, 'fromDateInput')
        self.vibium.fill(target, date)
        self.vibium.press('Tab')

    def set_to_date(self, date: str) -> None:
        target = self.find(self.PAGE, 'toDateInput')
        self.vibium.fill(target, date)
        self.vibium.press('Tab')

    def click_search(self) -> None:
        import time
        self.click(self.PAGE, 'searchButton')
        time.sleep(2)
        # Wait for results — either table rows or No Records Found text
        try:
            self.vibium.wait_for_element('.oxd-table-body', timeout_ms=15000)
        except Exception:
            pass

    def click_reset(self) -> None:
        self.click(self.PAGE, 'resetButton')
        import time
        time.sleep(1)

    def get_records_count_text(self) -> str:
        """Return text like '(3) Records Found'."""
        try:
            return self.vibium.get_text('.orangehrm-horizontal-padding span')
        except Exception:
            return self.vibium.get_page_text()

    def get_table_row_count(self) -> int:
        return self.vibium.count('.oxd-table-body .oxd-table-row')

    def is_no_records_displayed(self) -> bool:
        try:
            return 'No Records Found' in self.vibium.get_text('.oxd-table')
        except Exception:
            return True  # If table not found, treat as no records

    def get_all_leave_statuses(self) -> list[str]:
        try:
            return self.vibium.get_text('.oxd-table').split('\n')
        except Exception:
            return []

    def is_leave_in_table(self, leave_type: str) -> bool:
        try:
            return leave_type in self.vibium.get_text('.oxd-table')
        except Exception:
            return False

    def has_pending_approval_status(self) -> bool:
        try:
            return 'Pending Approval' in self.vibium.get_text('.oxd-table')
        except Exception:
            return False

    def search_by_date_range(self, from_date: str, to_date: str) -> None:
        self.set_from_date(from_date)
        self.set_to_date(to_date)
        self.click_search()

    def is_my_leave_page_displayed(self) -> bool:
        page_text = self.vibium.get_page_text()
        return 'My Leave List' in page_text

    def get_table_headers(self) -> str:
        try:
            return self.vibium.get_text('.oxd-table-header')
        except Exception:
            return ''
