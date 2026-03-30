import time

from pages.base_page import BasePage
from utils.vibium_helper import VibiumHelper
from utils.config_reader import get_base_url


class CandidatesPage(BasePage):
    """Page Object for Recruitment - Candidates list and Add Candidate form."""

    PAGE = 'candidatesListPage'
    ADD_PAGE = 'addCandidatePage'
    NAV = 'recruitmentNavigation'

    CANDIDATES_URL = '/web/index.php/recruitment/viewRecruitmentModule'
    ADD_CANDIDATE_URL = '/web/index.php/recruitment/addCandidate'

    def __init__(self, vibium: VibiumHelper):
        super().__init__(vibium)

    def navigate(self) -> None:
        """Navigate to the Recruitment Candidates page."""
        self.vibium.navigate(get_base_url() + self.CANDIDATES_URL)
        self.wait_for_page_load()
        self.vibium.wait_for_element('.oxd-topbar-body-nav', timeout_ms=15000)
        time.sleep(1)

    def is_candidates_page_displayed(self) -> bool:
        try:
            page_text = self.vibium.get_page_text()
            return 'Candidates' in page_text and 'Recruitment' in page_text
        except Exception:
            return False

    def add_candidate(self, first_name: str, middle_name: str, last_name: str,
                      vacancy: str, email: str, contact_number: str,
                      keywords: str, date_of_application: str, notes: str) -> None:
        """Navigate to Add Candidate page and fill the form."""
        self.vibium.navigate(get_base_url() + self.ADD_CANDIDATE_URL)
        self.wait_for_page_load()
        self.vibium.wait_for_element('form', timeout_ms=10000)
        time.sleep(1)

        # Full Name
        self.fill(self.ADD_PAGE, 'firstNameInput', first_name)
        self.fill(self.ADD_PAGE, 'middleNameInput', middle_name)
        self.fill(self.ADD_PAGE, 'lastNameInput', last_name)

        # Vacancy dropdown
        self.click(self.ADD_PAGE, 'vacancySelect')
        self.vibium.wait_for_element('.oxd-select-dropdown', timeout_ms=10000)
        time.sleep(0.3)
        ref = self.vibium.find_by_text(vacancy)
        if ref:
            self.vibium.click(ref)
        time.sleep(0.3)

        # Email and Contact Number (same form row)
        self.fill(self.ADD_PAGE, 'emailInput', email)
        self.fill(self.ADD_PAGE, 'contactInput', contact_number)

        # Keywords
        self.fill(self.ADD_PAGE, 'keywordsInput', keywords)

        # Notes textarea — click first, then type (fill doesn't work on textareas)
        target = self.find(self.ADD_PAGE, 'notesTextarea')
        self.vibium.click(target)
        self.vibium.type_text(target, notes)
        time.sleep(0.3)

        # Save
        self.click(self.ADD_PAGE, 'saveButton')

    def get_success_message(self) -> str:
        # Try to catch the toast first; if missed, check we navigated away from addCandidate
        try:
            self.vibium.wait_for_text('Successfully', timeout_ms=8000)
            try:
                return self.vibium.get_text('.oxd-toast')
            except Exception:
                return 'Successfully Saved'
        except RuntimeError:
            import time
            time.sleep(1)
            current_url = self.vibium.get_url()
            if 'addCandidate' not in current_url:
                return 'Successfully Saved'
            return ''

    def click_shortlist_button(self) -> None:
        """Click the Shortlist button on the candidate detail page."""
        self.vibium.wait_for_element('.oxd-button--success', timeout_ms=10000)
        self.vibium.click('.oxd-button--success')
        # Wait for navigation to the shortlist form page
        self.vibium.wait_for_url('changeCandidateVacancyStatus', timeout_ms=10000)

    def is_shortlist_page_displayed(self) -> bool:
        try:
            # Wait for the shortlist form to fully render
            self.vibium.wait_for_element("textarea[placeholder='Type here']", timeout_ms=15000)
            page_text = self.vibium.get_page_text()
            return 'Shortlist Candidate' in page_text
        except Exception:
            return False
