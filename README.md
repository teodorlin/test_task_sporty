# Sports Betting QA Take-Home

Hybrid manual and automated testing submission for the single-bet placement application.

[![Publish Allure report](https://github.com/teodorlin/test_task_sporty/actions/workflows/allure-report.yml/badge.svg)](https://github.com/teodorlin/test_task_sporty/actions/workflows/allure-report.yml)
[![Lint](https://github.com/teodorlin/test_task_sporty/actions/workflows/lint.yml/badge.svg)](https://github.com/teodorlin/test_task_sporty/actions/workflows/lint.yml)
[View automated Allure report](https://teodorlin.github.io/test_task_sporty/)

## Assessment summary

The assessment found 13 confirmed defects: three Critical, five High, and five Medium. The current build is not recommended for production until the Critical and High financial-consistency defects are resolved.

- Formal manual scenarios: **1 passed, 2 failed**
- Automated tests: **1 passed, 1 failed**
- Final persisted balance after cleanup: **EUR 120.00**

The automated UI failure intentionally exposes BUG-003, BUG-004, and BUG-006. Its expectations have not been weakened to accept defective behaviour.

## Deliverables

- [Prioritized test plan](docs/test-plan.md) — six risk-based scenarios.
- [Execution results](docs/execution-results.md) — manual, exploratory, and automated outcomes.
- [Bug reports](docs/bug-reports.md) — separate reports with severity, reproduction, impact, and evidence.
- [Potential issues](docs/potential-issues.md) — unresolved specification questions kept separate from defects.
- [Two automated tests](tests) — one UI E2E journey and one API business-rule test.
- [Strategy and recommendations](docs/strategy-and-recommendations.md) — coverage rationale, scaling, release priorities, and testability.
- [Evidence index](docs/execution-results.md#evidence-index) — sanitized API records and screenshots.

## Technology

uv, Python 3.10+, pytest, Selenium WebDriver, Requests, Allure, Ruff, and Google Chrome. Selenium Manager resolves the compatible ChromeDriver on the first UI run.

## Setup

```powershell
# Windows PowerShell
winget install --id=astral-sh.uv -e
uv sync --locked
```

```bash
# macOS or Linux
curl -LsSf https://astral.sh/uv/install.sh | sh
uv sync --locked
```

uv installs the pinned Python version and creates the project environment automatically. Activation is not required; use `uv run` for project commands.
After the first Windows installation, reopen PowerShell if `uv` is not immediately found on `PATH`.

## Runtime configuration

The assigned candidate ID is a required runtime secret and must not be committed.

```powershell
# Windows PowerShell
$env:QAE_USER_ID='<assigned-candidate-id>'
$env:QAE_HEADLESS='true'
```

```bash
# macOS or Linux
export QAE_USER_ID='<assigned-candidate-id>'
export QAE_HEADLESS='true'
```

Optional variables are documented in [.env.example](.env.example):

- `QAE_BASE_URL` — application base URL.
- `QAE_HEADLESS` — use `false` to watch the UI test.
- `QAE_TIMEOUT_SECONDS` — positive request and browser timeout.

## Run tests

```powershell
uv run pytest -vv
uv run pytest -m api -vv
uv run pytest -m ui -vv
```

A failed UI test saves a local screenshot under `artifacts/screenshots/`. Generated screenshots are ignored by Git.

## Lint and format

```powershell
uv run ruff check .
uv run ruff format --check .
```

Apply safe fixes locally with:

```powershell
uv run ruff check . --fix
uv run ruff format .
```

## Generate Allure report

After setting the runtime variables:

```powershell
uv run pytest -vv --alluredir=allure-results
allure.cmd generate allure-results --clean --output allure-report
allure.cmd open allure-report
```

The Allure CLI requires Java. Generated `allure-results/` and `allure-report/` directories are ignored by Git.

The GitHub workflow requires `QAE_USER_ID` as an encrypted Actions secret. It publishes the report before propagating the pytest result, so failure evidence remains available while confirmed product failures still produce a visible failing workflow.

## Repository structure

```text
docs/                    Required manual deliverables and evidence
src/sporty_qa/           API client, configuration, and page object
tests/api/               API automation
tests/ui/                Selenium UI automation
.github/workflows/       Lint and Allure publication workflows
pyproject.toml           Ruff and pytest configuration
uv.lock                  Cross-platform dependency lockfile
```

The API client returns raw responses so tests own their assertions. Tests select live future events instead of hard-coded matches, calculate money with `Decimal`, restore balance after mutation, and keep the candidate ID outside version control.
