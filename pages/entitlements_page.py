import time

from pages.base_page import BasePage
from utils.vibium_helper import VibiumHelper
from utils.config_reader import get_leave_module_url


class EntitlementsPage(BasePage):
    """Page Object for the Add Entitlements page."""

    PAGE = 'addEntitlementPage'
    NAV = 'leaveNavigation'

    def __init__(self, vibium: VibiumHelper):
        super().__init__(vibium)

    def navigate(self) -> None:
        """Navigate to Add Entitlements via Leave module menu."""
        self.vibium.navigate(get_leave_module_url())
        self.wait_for_page_load()
        self.vibium.wait_for_element('.oxd-topbar-body-nav', timeout_ms=15000)
        time.sleep(1.5)
        try:
            self.click(self.NAV, 'entitlementsMenu')
        except Exception:
            self.vibium.click('.oxd-topbar-body-nav > ul > li:nth-child(3)')
        time.sleep(0.5)
        try:
            self.click(self.NAV, 'addEntitlementsItem')
        except Exception:
            self.vibium.click('.oxd-topbar-body-nav > ul > li:nth-child(3) ul li:first-child a')
        self.wait_for_page_load()
        self.vibium.wait_for_element('button[type="submit"]', timeout_ms=10000)

    def select_individual_employee(self) -> None:
        self.click(self.PAGE, 'individualEmployeeRadio')

    def _try_employee_autocomplete(self, search_term: str) -> bool:
        """
        Fill search term, wait for dropdown, click the first result directly.
        Returns True on success, False if no records found.
        """
        self.fill(self.PAGE, 'employeeNameInput', search_term)
        try:
            self.vibium.wait_for_element('.oxd-autocomplete-option', timeout_ms=8000)
        except Exception:
            return False
        # Wait for results to load (handles "Searching..." state)
        time.sleep(1)
        try:
            dropdown_text = self.vibium.get_text('.oxd-autocomplete-dropdown')
        except Exception:
            return False
        if 'No Records Found' in dropdown_text or not dropdown_text.strip():
            return False
        # Click the first result directly
        self.vibium.click('.oxd-autocomplete-option')
        return True

    def enter_employee_name(self, name: str) -> None:
        """
        Type the logged-in user's display name and select from autocomplete.
        Tries full name first, then each word, to handle display names like 'manda user'.
        """
        found = self._try_employee_autocomplete(name)
        if not found:
            for word in name.split():
                found = self._try_employee_autocomplete(word)
                if found:
                    break
        time.sleep(1.5)

    def select_leave_type(self, leave_type: str) -> None:
        """Open leave type dropdown and click the matching option."""
        self.click(self.PAGE, 'leaveTypeSelect')
        self.vibium.wait_for_element('.oxd-select-dropdown', timeout_ms=10000)
        time.sleep(0.3)
        ref = self.vibium.find_by_text(leave_type)
        if ref:
            self.vibium.click(ref)
        time.sleep(1.5)  # Wait for OrangeHRM to refresh available leave periods

    def select_leave_period(self, period: str) -> None:
        """Open leave period dropdown and click the matching option."""
        self.click(self.PAGE, 'leavePeriodSelect')
        self.vibium.wait_for_element('.oxd-select-dropdown', timeout_ms=10000)
        time.sleep(0.3)
        ref = self.vibium.find_by_text(period)
        if ref:
            self.vibium.click(ref)
        time.sleep(0.3)

    def enter_entitlement_days(self, days: str) -> None:
        """Fill in the entitlement (days) input."""
        time.sleep(0.3)
        self.fill(self.PAGE, 'entitlementInput', days)

    def click_save(self) -> None:
        """Click Save button and confirm the dialog if it appears."""
        self.click(self.PAGE, 'saveButton')
        time.sleep(1)
        try:
            self.vibium.wait_for_element('.oxd-dialog-sheet', timeout_ms=8000)
            time.sleep(0.5)
            # Confirm button: oxd-button--secondary inside .oxd-dialog-sheet (confirmed from DOM)
            self.vibium.click('.oxd-dialog-sheet .oxd-button--secondary')
            time.sleep(0.5)
        except Exception:
            pass  # No confirmation dialog — form submitted directly

    def get_success_message(self) -> str:
        # wait_for_text is a single atomic call — catches transient toasts reliably
        self.vibium.wait_for_text('Successfully', timeout_ms=10000)
        try:
            return self.vibium.get_text('.oxd-toast')
        except Exception:
            return 'Successfully Saved'

    def add_entitlement(self, employee_name: str, leave_type: str,
                        leave_period: str, days: str) -> None:
        """Complete the Add Entitlement form and save."""
        self.select_individual_employee()
        self.enter_employee_name(employee_name)
        self.select_leave_type(leave_type)
        self.select_leave_period(leave_period)
        self.enter_entitlement_days(days)
        self.click_save()
