@smoke @timesheet
Feature: Timesheet Module - Edit Timesheet Entry

  @smoke
  Scenario: Edit existing timesheet entry with manual step flow
    Given the user launches the OrangeHRM application
    When the user logs in with valid credentials
    And the user is on the Dashboard page
    When the user navigates to Time -> Timesheets
    Then the ViewEmployeeTimesheet page is displayed
    When the user clicks on Timesheet dropdown option
    Then the Timesheet dropdown list is displayed
    When the user selects My Timesheets from Timesheet dropdown
    Then the ViewMyTimesheet page is displayed
    When the user clicks on Edit button
    Then the EditTimesheet page is displayed
    When the user enters project name from test data
    And the user enters activity name from test data
    And the user enters time duration from test data
    When the user clicks on Save button
    When the user logs out from the application
    Then the user session should be terminated successfully
