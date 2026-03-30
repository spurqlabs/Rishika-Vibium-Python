import os
import base64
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
    # Reset browser state to prevent cross-scenario interference
    try:
        context.vibium.navigate('about:blank')
    except Exception:
        pass

    # Track current scenario and step index for screenshot keying
    context.current_scenario = scenario
    context._step_index = 0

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


def after_step(context, step):
    """Capture a screenshot after every step and attach it directly to the step object.

    Vibium always writes to its own fixed location and prints
    'Screenshot saved to <path>' to stdout — we parse that path and read it.
    """
    import subprocess as _sp
    step.screenshot_b64 = None
    try:
        result = _sp.run(
            f'{context.vibium.vibium_bin} screenshot',
            shell=True, capture_output=True, timeout=30
        )
        if result.returncode != 0:
            print(f'\n[StepScreenshot] Vibium returned {result.returncode}: {result.stderr!r}')
            return

        stdout_text = result.stdout.decode('utf-8', errors='replace').strip()
        # stdout: "Screenshot saved to C:\Users\...\screenshot.png"
        prefix = 'Screenshot saved to '
        if prefix not in stdout_text:
            print(f'\n[StepScreenshot] Unexpected output: {stdout_text!r}')
            return

        filepath = stdout_text[stdout_text.index(prefix) + len(prefix):].strip()
        with open(filepath, 'rb') as f:
            step.screenshot_b64 = base64.b64encode(f.read()).decode('utf-8')
    except Exception as e:
        print(f'\n[StepScreenshot] Failed at step "{step.name}": {e}')
    finally:
        context._step_index += 1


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

    reports_dir = context.config_data['execution']['reportsDir']

    try:
        from utils.cucumber_reporter import generate
        generate(context._runner.features, reports_dir=reports_dir)
    except Exception as e:
        print(f'\n[CucumberReport] Reporter error: {e}')

    try:
        from utils.spurquality_reporter import report
        report(context._runner.features)
    except Exception as e:
        print(f'\n[SpurQuality] Reporter error: {e}')
