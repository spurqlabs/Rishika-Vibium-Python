from behave import when, then


@when('the user navigates to Time -> Timesheets')
def step_navigate_to_timesheet(context):
    """Navigate to the Time / Timesheets (ViewEmployeeTimesheet) page."""
    context.timesheet_page.navigate()


@then('the ViewEmployeeTimesheet page is displayed')
def step_verify_employee_timesheet_page(context):
    assert context.timesheet_page.is_employee_timesheet_page_displayed(), \
        'ViewEmployeeTimesheet page was not displayed after navigating to Time -> Timesheets'


@when('the user clicks on Timesheet dropdown option')
def step_click_timesheet_dropdown(context):
    """Click the Timesheets dropdown in the top navigation bar."""
    context.timesheet_page.click_timesheet_dropdown()


@then('the Timesheet dropdown list is displayed')
def step_verify_timesheet_dropdown(context):
    assert context.timesheet_page.is_timesheet_dropdown_displayed(), \
        'Timesheet dropdown list was not displayed after clicking the Timesheets nav tab'


@when('the user selects My Timesheets from Timesheet dropdown')
def step_select_my_timesheets(context):
    """Select My Timesheets from the open Timesheets dropdown."""
    context.timesheet_page.select_my_timesheets()


@then('the ViewMyTimesheet page is displayed')
def step_verify_my_timesheet_page(context):
    assert context.timesheet_page.is_my_timesheet_page_displayed(), \
        'ViewMyTimesheet page was not displayed after selecting My Timesheets'


@when('the user clicks on Edit button')
def step_click_edit_button(context):
    """Click the Edit button on the My Timesheet page."""
    context.timesheet_page.click_edit_button()


@then('the EditTimesheet page is displayed')
def step_verify_edit_timesheet_page(context):
    assert context.timesheet_page.is_edit_timesheet_page_displayed(), \
        'EditTimesheet page was not displayed after clicking Edit'


@when('the user enters project name from test data')
def step_enter_project_name(context):
    """Fill the project autocomplete from test data."""
    project_search = context.test_data['timesheet']['projectSearch']
    project_name = context.test_data['timesheet']['projectName']
    context.timesheet_page.enter_project_name(project_search, project_name)


@when('the user enters activity name from test data')
def step_enter_activity_name(context):
    """Select the activity from test data."""
    activity_name = context.test_data['timesheet']['activityName']
    context.timesheet_page.enter_activity_name(activity_name)


@when('the user enters time duration from test data')
def step_enter_time_duration(context):
    """Fill per-day durations from test data."""
    durations = context.test_data['timesheet']['timeDuration']
    context.timesheet_page.enter_time_duration(durations)


@when('the user clicks on Save button')
def step_click_save_button(context):
    """Click Save on the EditTimesheet form."""
    context.timesheet_page.click_save()
