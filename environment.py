import os
from utils.vibium_helper import VibiumHelper
from utils.config_reader import get_config, get_screenshots_dir
from utils.scenario_context import set_scenario, clear as clear_scenario
from utils.data_reader import get_test_data
from pages.login_page import LoginPage
from pages.dashboard_page import DashboardPage
from pages.apply_leave_page import ApplyLeavePage
from pages.my_leave_page import MyLeavePage
from pages.entitlements_page import EntitlementsPage
from pages.candidates_page import CandidatesPage
from pages.shortlist_page import ShortlistPage
from pages.timesheet_page import TimesheetPage


def before_all(context):
    """Initialise shared resources once before the entire test run."""
    context.config_data = get_config()
    context.vibium = VibiumHelper(
        timeout_ms=context.config_data['timeouts']['pageLoad']
    )
    os.makedirs(get_screenshots_dir(), exist_ok=True)
    os.makedirs(context.config_data['execution']['reportsDir'], exist_ok=True)

    # Start the Vibium daemon (browser process), stopping any stale instance first
    import time
    headless = context.config_data['browser'].get('headless', False)
    context.vibium.daemon_stop()
    time.sleep(1)
    print(f'\n[Vibium] Starting browser daemon (headless={headless})...')
    context.vibium.daemon_start(headless=headless)
    time.sleep(3)  # Allow daemon to fully start


def before_scenario(context, scenario):
    """Load test data and instantiate page objects before each scenario."""
    # Register active scenario in the shared context utility
    set_scenario(scenario.feature.filename, scenario.name)

    # Load test data via scenario_context (no parameters needed)
    context.test_data = get_test_data()

    # Instantiate page objects
    context.login_page = LoginPage(context.vibium)
    context.dashboard_page = DashboardPage(context.vibium)
    context.apply_leave_page = ApplyLeavePage(context.vibium)
    context.my_leave_page = MyLeavePage(context.vibium)
    context.entitlements_page = EntitlementsPage(context.vibium)
    context.candidates_page = CandidatesPage(context.vibium)
    context.shortlist_page = ShortlistPage(context.vibium)
    context.timesheet_page = TimesheetPage(context.vibium)


def after_scenario(context, scenario):
    """Take a screenshot on failure and reset scenario context."""
    clear_scenario()
    if scenario.status == 'failed':
        screenshots_dir = get_screenshots_dir()
        safe_name = scenario.name.replace(' ', '_').replace('/', '_')
        filepath = os.path.join(screenshots_dir, f'FAILED_{safe_name}.png')
        try:
            context.vibium.screenshot(filepath)
            print(f"\n[Screenshot saved] {filepath}")
        except Exception as e:
            print(f"\n[Screenshot failed] {e}")


def after_all(context):
    """Stop the Vibium daemon after all tests complete."""
    try:
        context.vibium.daemon_stop()
        print('\n[Vibium] Browser daemon stopped.')
    except Exception:
        pass
