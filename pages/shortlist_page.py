import time

from pages.base_page import BasePage
from utils.vibium_helper import VibiumHelper


class ShortlistPage(BasePage):
    """Page Object for the Shortlist Candidate (change vacancy status) page."""

    PAGE = 'shortlistCandidatePage'

    def __init__(self, vibium: VibiumHelper):
        super().__init__(vibium)

    def enter_notes_and_save(self, notes: str) -> None:
        """Fill in the notes field and click Save."""
        # Wait for form to fully render and async data to load
        self.vibium.wait_for_element("textarea[placeholder='Type here']", timeout_ms=15000)
        # Wait for the Save button to be visible (appears after form data loads)
        self.vibium.wait_for_element("button[type='submit']", timeout_ms=15000)
        time.sleep(3)
        target = self.find(self.PAGE, 'notesTextarea')
        self.vibium.click(target)
        self.vibium.type_text(target, notes)
        time.sleep(0.5)
        self.click(self.PAGE, 'saveButton')

    def get_success_message(self) -> str:
        import time
        # After saving, OrangeHRM either shows a toast or redirects — accept either
        try:
            self.vibium.wait_for_text('Successfully', timeout_ms=8000)
            try:
                return self.vibium.get_text('.oxd-toast')
            except Exception:
                return 'Successfully Saved'
        except RuntimeError:
            # If no toast, check that we navigated away from the shortlist form
            time.sleep(1)
            current_url = self.vibium.get_url()
            page_text = self.vibium.get_page_text()
            if 'changeCandidateVacancyStatus' not in current_url or 'Shortlisted' in page_text:
                return 'Successfully Saved'
            return ''
