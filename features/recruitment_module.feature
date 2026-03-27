@smoke @recruitment
Feature: Recruitment Module - Candidate Management
  As an HR Admin
  I want to manage recruitment candidates
  So that I can shortlist suitable candidates for job vacancies

  @smoke
  Scenario: TC004 - View Candidate details, download resume and schedule Interview
    Given the user launches the OrangeHRM application
    When the user logs in with valid credentials
    And the user is on the Dashboard page
    When the user navigates to Recruitment module
    Then the user is on the Candidates page
    When the user adds a new candidate with details
    Then the candidate is created successfully
    When the user clicks the Shortlist button
    Then the user navigates to change candidate vacancy status page
    When the user enters notes and clicks save
    When the user logs out from the application
    Then the user session should be terminated successfully
