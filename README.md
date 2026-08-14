# Sports Betting QA Take-Home

Hybrid manual and automated testing submission for the single-bet placement application.

The assessment found 13 confirmed defects, including three Critical issues affecting payout, displayed balance, and server-side insufficient-funds protection. The current build is not recommended for production release until the Critical and High financial-consistency defects are resolved.

## Submission deliverables

- [Prioritized test plan](docs/test-plan.md) — six risk-based scenarios covering the core journey, validation, insufficient funds, selection management, failure recovery, and filtering.
- [Execution results](docs/execution-results.md) — formal, exploratory, and automated results with coverage boundaries and release conclusion.
- [Bug reports](docs/bug-reports.md) — 13 separately documented defects with severity, reproduction, expected/actual behavior, impact, and evidence.
- [Automation framework](src/sporty_qa) — Python, Selenium WebDriver, pytest, and Requests.
- [Two automated tests](tests) — one critical UI E2E journey and one API business-rule test.
- [Strategy and recommendations](docs/strategy-and-recommendations.md) — automation rationale, scaling plan, release priorities, testability recommendations, and specification questions.
- [Evidence index](docs/evidence/README.md) — sanitized API records, execution notes, and screenshots.

## Result summary

- Formal manual scenarios: **1 passed, 2 failed**
- Automated tests: **1 passed, 1 failed**
- Confirmed defects: **13 — 3 Critical, 5 High, 5 Medium**
- Final persisted balance after cleanup: **EUR 120.00**

The automated UI failure is an intentional release signal. It currently reproduces BUG-003, BUG-004, and BUG-006; the test expectations have not been changed to accept defective behavior.

## Technology

- Python 3.10 or later
- pytest 9.1.1
- Requests 2.34.2
- Selenium 4.47.0
- Latest desktop Google Chrome

Selenium Manager resolves the compatible ChromeDriver when the browser fixture starts. The first UI run may therefore require network access.

## Setup

Clone the repository and create an isolated environment.

### Windows PowerShell

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

If the Python launcher is unavailable, replace `py -3` with the path to a Python 3.10+ executable.

### macOS or Linux

```bash
python3 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
```

## Runtime configuration

The assigned candidate user ID is a runtime value and must not be committed. The application URL and API header are constructed from the same value.

Supported environment variables:

- `QAE_USER_ID` — required assigned user ID.
- `QAE_BASE_URL` — optional; defaults to `https://qae-assignment-tau.vercel.app`.
- `QAE_HEADLESS` — optional boolean; defaults to `true`.
- `QAE_TIMEOUT_SECONDS` — optional positive number; defaults to `10`.

[.env.example](.env.example) documents the variables, but the framework reads process environment variables directly.

### Windows PowerShell

```powershell
$env:QAE_USER_ID='<assigned-candidate-id>'
$env:QAE_HEADLESS='true'
```

### macOS or Linux

```bash
export QAE_USER_ID='<assigned-candidate-id>'
export QAE_HEADLESS='true'
```

Set `QAE_HEADLESS=false` to watch the Chrome UI test execute locally.

## Running the tests

### Windows PowerShell

```powershell
# Complete two-test suite
.\.venv\Scripts\python.exe -m pytest -vv

# API test only
.\.venv\Scripts\python.exe -m pytest -m api -vv

# UI E2E test only
.\.venv\Scripts\python.exe -m pytest -m ui -vv
```

### macOS or Linux

```bash
# Complete two-test suite
./.venv/bin/python -m pytest -vv

# API test only
./.venv/bin/python -m pytest -m api -vv

# UI E2E test only
./.venv/bin/python -m pytest -m ui -vv
```

With the assessed build, the expected suite result is one pass and one failure:

- API minimum-stake validation: passes.
- UI transaction-consistency journey: fails on open product defects.

A failed UI test automatically saves a screenshot under `artifacts/screenshots/`. Generated screenshots are ignored by Git; reviewed submission evidence is maintained under `docs/evidence/`.

## Repository structure

```text
.
|-- docs/
|   |-- evidence/                    # Sanitized execution evidence
|   |-- bug-reports.md               # Separate defect reports
|   |-- execution-results.md         # Manual, exploratory, automation results
|   |-- strategy-and-recommendations.md
|   `-- test-plan.md                  # Six prioritized scenarios
|-- src/sporty_qa/
|   |-- api/client.py                # Requests-based API client
|   |-- pages/betting_page.py        # Selenium page object
|   `-- config.py                    # Environment-only configuration
|-- tests/
|   |-- api/test_stake_validation.py
|   |-- ui/test_successful_bet.py
|   `-- conftest.py                  # Fixtures and failure screenshots
|-- .env.example
|-- pytest.ini
`-- requirements.txt
```

## Framework design decisions

- The API client returns raw `requests.Response` objects so tests retain control of status, schema, and negative-response assertions.
- The page object exposes customer actions and observations while keeping selectors out of test logic.
- Stable application element IDs are preferred over styling classes and positional selectors.
- Tests select a future event from live API data, avoiding a hard-coded match that becomes stale.
- Monetary expectations use `Decimal` with explicit two-decimal rounding.
- Balance-changing UI execution resets state in a `finally` block and verifies persisted state independently.
- The candidate ID and generated runtime artifacts remain outside version control.

## Known environment constraint

`POST /api/reset-balance` reports EUR 125.50, while an immediate `GET /api/balance` returns EUR 120.00. This is tracked as BUG-002. Automation therefore reads the persisted balance after setup instead of trusting the reset response, without changing the product expectation documented in the test plan.

## Suggested review order

1. Read the [execution conclusion](docs/execution-results.md#execution-conclusion).
2. Review the [Critical and High defects](docs/bug-reports.md).
3. Inspect the [two automated tests](tests).
4. Review the [strategy and recommendations](docs/strategy-and-recommendations.md).
5. Use the [evidence index](docs/evidence/README.md) for supporting records.
