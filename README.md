# OrangeHRM Leave Module — BDD Automation Framework

Python + Behave + Vibium CLI

---

## Tech Stack

| Layer | Tool |
|---|---|
| Language | Python 3.10+ |
| BDD Framework | Behave (Gherkin/Cucumber-style) |
| Browser Automation | Vibium CLI |
| Reporting | behave-html-formatter |

---

## Project Structure

```
Vibium framework/
├── config/
│   ├── config.json          # App URL, browser, timeouts, execution mode
│   └── testData.json        # (legacy) global test data reference
├── locators/
│   └── locators.json        # All element locators organised by page
├── test_data/
│   ├── scenario_map.json    # Maps scenario name → test data folder
│   └── leave/
│       └── e2e_leave_flow/
│           └── data.json    # Test data for the E2E leave scenario
├── features/
│   ├── environment.py       # Before/After hooks
│   ├── leave_module.feature # Single feature file with one scenario
│   └── steps/
│       └── leave_flow_steps.py  # Step definitions
├── pages/
│   ├── base_page.py         # Base class with shared helpers
│   ├── login_page.py
│   ├── dashboard_page.py
│   ├── entitlements_page.py
│   ├── apply_leave_page.py
│   └── my_leave_page.py
├── utils/
│   ├── vibium_helper.py     # Vibium CLI wrapper
│   ├── config_reader.py     # Reads config.json
│   ├── locator_reader.py    # Reads locators.json
│   └── data_reader.py       # Maps scenario name → test data file
├── reports/                 # HTML report output
├── screenshots/             # Auto-captured on failure
├── requirements.txt
├── behave.ini
└── README.md
```

---

## Setup

### 1. Install Python dependencies
```bash
pip install -r requirements.txt
```

### 2. Install Vibium CLI
```bash
npm install -g vibium
```

### 3. Verify Vibium is working
```bash
vibium help
```

---

## Configuration

### `config/config.json`
- `application.baseUrl` — target application URL
- `browser.headless` — `true` for headless, `false` for headed (visible) execution
- `timeouts.pageLoad` — max wait time in milliseconds

### `locators/locators.json`
- All locators stored by page and element name
- Each locator has a `strategy` (`css`, `text`, `placeholder`, `label`, `xpath`) and a `value`

### Test Data (scenario-mapped)
Each scenario reads its data from `test_data/<mapped_path>/data.json`.
The mapping is defined in `test_data/scenario_map.json`:

```json
{
  "Scenario Name Here": "leave/e2e_leave_flow"
}
```

To add data for a new scenario:
1. Add entry in `scenario_map.json`
2. Create folder `test_data/<path>/`
3. Add `data.json` with required fields

---

## Running Tests

### Run all @smoke tests (default)
```bash
behave
```

### Run all tests (ignore tags)
```bash
behave --no-tags
```

### Run specific tag
```bash
behave --tags=@smoke
behave --tags=@regression
behave --tags=@leave
```

### Run specific feature file
```bash
behave features/leave_module.feature
```

### Run headed (visible browser)
Set `browser.headless` to `false` in `config/config.json`, then:
```bash
behave
```

### View HTML Report
After execution, open `reports/cucumber-report.html` in a browser.

---

## Automated Flow (the one scenario)

```gherkin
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
```

---

## Screenshots on Failure

Screenshots are automatically captured to `screenshots/FAILED_<scenario_name>.png`
when a scenario fails. This behaviour is configured in `features/environment.py`.
