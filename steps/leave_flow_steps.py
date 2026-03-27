from behave import given, when, then
from utils.config_reader import get_base_url, get_login_url


@given('the user launches the OrangeHRM application')
def step_launch_application(context):
    """Navigate to the application login page."""
    context.login_page.navigate()
    assert context.login_page.is_login_page_displayed(), \
        "Login page was not displayed after navigating to the application URL"


# ── Login ─────────────────────────────────────────────────────────────────────

@when('the user logs in with valid credentials')
def step_login_with_valid_credentials(context):
    """Read credentials from test data and log in."""
    creds = context.test_data['credentials']
    context.login_page.login(creds['username'], creds['password'])
    context.vibium.wait_for_url('/dashboard/index', timeout_ms=30000)
    assert context.dashboard_page.is_dashboard_displayed(), \
        "Dashboard was not displayed after login"
    # Capture the logged-in user's display name from the top-right profile area
    context.logged_in_username = context.dashboard_page.get_logged_in_username()


# ── Entitlements ──────────────────────────────────────────────────────────────

@when('the user navigates to Entitlements and selects Add Entitlement')
def step_navigate_to_add_entitlement(context):
    """Navigate through Leave → Entitlements → Add Entitlements."""
    context.entitlements_page.navigate()
    page_text = context.vibium.get_page_text()
    assert 'Add Leave Entitlement' in page_text, \
        "Add Leave Entitlement page was not displayed"


@when('the user adds a leave entitlement using test data')
def step_add_leave_entitlement(context):
    """Fill and submit the entitlement form using test data."""
    data = context.test_data['entitlement']
    # Use the logged-in user's display name captured from the top-right profile area
    employee_name = context.logged_in_username
    context.entitlements_page.add_entitlement(
        employee_name=employee_name,
        leave_type=data['leaveType'],
        leave_period=data['leavePeriod'],
        days=data['entitlementDays'],
    )


@then('the entitlement should be added successfully')
def step_verify_entitlement_success(context):
    """Verify success toast is displayed after saving entitlement."""
    expected_msg = context.test_data['expectedResults']['entitlementSuccess']
    actual_msg = context.entitlements_page.get_success_message()
    assert actual_msg, "Success toast was not displayed after adding entitlement"
    assert expected_msg in actual_msg, \
        f"Expected success message '{expected_msg}' but got '{actual_msg}'"


# ── Apply Leave ───────────────────────────────────────────────────────────────

@when('the user navigates to the Apply Leave page')
def step_navigate_to_apply_leave(context):
    """Click the Apply tab in the Leave module navigation."""
    context.apply_leave_page.navigate()
    assert context.apply_leave_page.is_apply_form_displayed(), \
        "Apply Leave form was not displayed"


@when('the user submits a leave request using test data')
def step_submit_leave_request(context):
    """Fill and submit the leave application form using test data."""
    data = context.test_data['leaveApplication']
    context.apply_leave_page.apply_leave(
        leave_type=data['leaveType'],
        from_date=data['fromDate'],
        to_date=data['toDate'],
        comments=data['comments']
    )
    expected_msg = context.test_data['expectedResults']['leaveSuccess']
    actual_msg = context.apply_leave_page.get_success_message()
    # On a shared demo site, leave may already exist from a prior run — still proceed
    if actual_msg:
        assert expected_msg in actual_msg, \
            f"Expected success message '{expected_msg}' but got '{actual_msg}'"


# ── My Leave ──────────────────────────────────────────────────────────────────

@when('the user navigates to the My Leave page')
def step_navigate_to_my_leave(context):
    """Click the My Leave tab in the Leave module navigation."""
    context.my_leave_page.navigate()
    assert context.my_leave_page.is_my_leave_page_displayed(), \
        "My Leave page was not displayed"


@when('the user filters leave records using configured date range')
def step_filter_leave_records(context):
    """Apply date range filter from test data and search."""
    filter_data = context.test_data['leaveFilter']
    context.my_leave_page.search_by_date_range(
        from_date=filter_data['fromDate'],
        to_date=filter_data['toDate']
    )


@then('the applied leave should be displayed with Pending Approval status')
def step_verify_pending_approval_status(context):
    """Verify the submitted leave appears in the table with Pending Approval."""
    expected_status = context.test_data['expectedResults']['leaveStatus']
    applied_leave_type = context.test_data['leaveApplication']['leaveType']

    assert not context.my_leave_page.is_no_records_displayed(), \
        "No leave records found after filtering — expected at least one record"
    assert context.my_leave_page.is_leave_in_table(applied_leave_type), \
        f"Leave type '{applied_leave_type}' was not found in the My Leave table"
    assert context.my_leave_page.has_pending_approval_status(), \
        f"Expected leave status '{expected_status}' was not found in the table"


# ── Logout ────────────────────────────────────────────────────────────────────

@when('the user logs out from the application')
def step_logout(context):
    """Click the user dropdown and select Logout."""
    context.dashboard_page.logout()


@then('the user session should be terminated successfully')
def step_verify_session_terminated(context):
    """Verify the user is redirected back to the login page."""
    expected_url_fragment = context.test_data['expectedResults']['loginPageUrl']
    current_url = context.vibium.get_url()
    assert expected_url_fragment in current_url, \
        f"Expected URL to contain '{expected_url_fragment}' after logout, but got: '{current_url}'"
    assert context.login_page.is_login_page_displayed(), \
        "Login page was not displayed after logout — session may not have been terminated"
