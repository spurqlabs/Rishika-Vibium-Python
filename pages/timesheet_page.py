import time

from pages.base_page import BasePage
from utils.vibium_helper import VibiumHelper
from utils.config_reader import get_base_url


class TimesheetPage(BasePage):
    """Page Object for Time module — ViewEmployeeTimesheet, ViewMyTimesheet, EditTimesheet."""

    PAGE_EMPLOYEE = 'viewEmployeeTimesheetPage'
    PAGE_MY       = 'viewMyTimesheetPage'
    PAGE_EDIT     = 'editTimesheetPage'
    NAV           = 'timeNavigation'

    TIMESHEET_URL = '/web/index.php/time/viewEmployeeTimesheet'

    def __init__(self, vibium: VibiumHelper):
        super().__init__(vibium)

    def navigate(self) -> None:
        """Navigate directly to the ViewEmployeeTimesheet page."""
        self.vibium.navigate(get_base_url() + self.TIMESHEET_URL)
        self.wait_for_page_load()
        self.vibium.wait_for_element('.oxd-topbar-body-nav', timeout_ms=15000)
        time.sleep(1)

    def is_employee_timesheet_page_displayed(self) -> bool:
        try:
            page_text = self.vibium.get_page_text()
            return 'Timesheets' in page_text and 'Select Employee' in page_text
        except Exception:
            return False

    def click_timesheet_dropdown(self) -> None:
        """Click the Timesheets dropdown in the top nav bar."""
        self.click(self.NAV, 'timesheetDropdown')
        self.vibium.wait_for_element('.oxd-dropdown-menu', timeout_ms=10000)

    def is_timesheet_dropdown_displayed(self) -> bool:
        try:
            return self.vibium.is_visible('.oxd-dropdown-menu')
        except Exception:
            return False

    def select_my_timesheets(self) -> None:
        """Click My Timesheets from the open dropdown."""
        self.click(self.NAV, 'myTimesheetsLink')
        self.vibium.wait_for_url('viewMyTimesheet', timeout_ms=10000)
        time.sleep(1)

    def is_my_timesheet_page_displayed(self) -> bool:
        try:
            self.vibium.wait_for_element('.orangehrm-timesheet-footer', timeout_ms=10000)
            page_text = self.vibium.get_page_text()
            return 'My Timesheet' in page_text
        except Exception:
            return False

    def click_edit_button(self) -> None:
        """Click the Edit button on the ViewMyTimesheet page."""
        self.click(self.PAGE_MY, 'editButton')
        self.vibium.wait_for_url('editTimesheet', timeout_ms=10000)
        time.sleep(1)

    def is_edit_timesheet_page_displayed(self) -> bool:
        try:
            page_text = self.vibium.get_page_text()
            return 'Edit Timesheet' in page_text
        except Exception:
            return False

    def enter_project_name(self, search_term: str, project_name: str) -> None:
        """Type search_term and retry until the autocomplete option is enabled and selected."""
        for attempt in range(5):
            self.fill(self.PAGE_EDIT, 'projectInput', search_term)
            self.vibium.wait_for_element('.oxd-autocomplete-option', timeout_ms=10000)
            time.sleep(0.5)
            selected = self.vibium.select_project_via_mouse(search_term)
            if selected:
                time.sleep(0.5)
                return
            time.sleep(0.5)
        raise RuntimeError(f"Failed to select project after 5 attempts: '{search_term}'")

    def enter_activity_name(self, activity_name: str) -> None:
        """Open the activity dropdown and select the given activity by text ref."""
        self.click(self.PAGE_EDIT, 'activitySelect')
        self.vibium.wait_for_element('.oxd-select-dropdown', timeout_ms=10000)
        time.sleep(0.5)
        ref = self.vibium.find_by_text(activity_name)
        if ref:
            self.vibium.click(ref)
        time.sleep(0.5)

    def enter_time_duration(self, durations: dict) -> None:
        """Fill per-day duration inputs Mon–Sun from a dict keyed by day name."""
        for day in ('monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'):
            self.fill(self.PAGE_EDIT, f'{day}DurationInput', durations[day])
            time.sleep(0.1)

    def click_save(self) -> None:
        """Click the Save button and wait for the ViewMyTimesheet page to fully load."""
        self.click(self.PAGE_EDIT, 'saveButton')
        self.wait_for_page_load()
        self.vibium.wait_for_element('.orangehrm-timesheet-footer', timeout_ms=15000)
        time.sleep(1)
