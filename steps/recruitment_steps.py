from behave import given, when, then


@when('the user is on the Dashboard page')
def step_verify_dashboard(context):
    """Assert that the dashboard is currently displayed."""
    assert context.dashboard_page.is_dashboard_displayed(), \
        "Dashboard was not displayed after login"


@when('the user navigates to Recruitment module')
def step_navigate_to_recruitment(context):
    """Navigate to the Recruitment Candidates page."""
    context.candidates_page.navigate()


@then('the user is on the Candidates page')
def step_verify_candidates_page(context):
    """Assert that the Recruitment Candidates page is displayed."""
    assert context.candidates_page.is_candidates_page_displayed(), \
        "Candidates page was not displayed after navigating to Recruitment"


@when('the user adds a new candidate with details')
def step_add_new_candidate(context):
    """Fill and submit the Add Candidate form using test data."""
    data = context.test_data['candidate']
    context.candidates_page.add_candidate(
        first_name=data['firstName'],
        middle_name=data['middleName'],
        last_name=data['lastName'],
        vacancy=data['vacancy'],
        email=data['email'],
        contact_number=data['contactNumber'],
        keywords=data['keywords'],
        date_of_application=data['dateOfApplication'],
        notes=data['notes'],
    )


@then('the candidate is created successfully')
def step_verify_candidate_created(context):
    """Assert that the candidate was saved and the detail page is shown."""
    msg = context.candidates_page.get_success_message()
    assert 'Successfully' in msg, \
        f"Expected success toast after creating candidate, got: {msg!r}"


@when('the user clicks the Shortlist button')
def step_click_shortlist(context):
    """Click the Shortlist button on the candidate detail page."""
    context.candidates_page.click_shortlist_button()


@then('the user navigates to change candidate vacancy status page')
def step_verify_shortlist_page(context):
    """Assert that the Shortlist Candidate status page is displayed."""
    assert context.candidates_page.is_shortlist_page_displayed(), \
        "Shortlist Candidate page was not displayed after clicking Shortlist"


@when('the user enters notes and clicks save')
def step_enter_notes_and_save(context):
    """Enter shortlist notes and save."""
    notes = context.test_data['shortlist']['notes']
    context.shortlist_page.enter_notes_and_save(notes)
