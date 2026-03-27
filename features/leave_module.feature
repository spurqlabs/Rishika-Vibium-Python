@smoke @leave
Feature: Leave Module - End to End Flow
  As an HR Admin
  I want to manage employee leave entitlements and applications
  So that leave requests are submitted and tracked correctly

  @smoke
  Scenario: End to end leave module flow with entitlement setup and status verification
    Given the user launches the OrangeHRM application
    When the user logs in with valid credentials
    And the user navigates to Entitlements and selects Add Entitlement
    And the user adds a leave entitlement using test data
    Then the entitlement should be added successfully
    When the user navigates to the Apply Leave page
    And the user submits a leave request using test data
    When the user navigates to the My Leave page
    And the user filters leave records using configured date range
    Then the applied leave should be displayed with Pending Approval status
    When the user logs out from the application
    Then the user session should be terminated successfully
