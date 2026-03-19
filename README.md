# Playwright Python BDD Framework

A BDD test automation framework using **Playwright** with **Python**, **pytest-bdd** (Cucumber-style Gherkin), and **pytest-playwright**, featuring AI-powered test agents through Claude Code.

---

## Table of Contents

- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [Tech Stack](#tech-stack)
- [Features](#features)
- [How It Works](#how-it-works)
- [Prerequisites](#prerequisites)
- [Setup](#setup)
- [Running Tests](#running-tests)
- [Writing Tests](#writing-tests)
- [Reporting](#reporting)
- [Using Playwright Agents under Claude](#using-playwright-agents-under-claude)

---

## Architecture

The framework combines BDD (Behavior-Driven Development) with Playwright browser automation through pytest:

```
Feature Files (.feature)              — Gherkin scenarios (business-readable)
        │
Step Definitions (test_*.py)          — Python functions mapped to Gherkin steps
        │
Shared Steps & Fixtures (conftest.py) — Reusable steps, browser config, env loading
        │
pytest-playwright Fixtures            — page, browser, context (auto-managed)
        │
Playwright Sync API                   — Browser automation engine
        │
Browser (Chromium / Firefox / WebKit) — Real browser execution
```

**Key Design Decisions:**

- **pytest-bdd** bridges Gherkin feature files with pytest, giving you Cucumber-style BDD while retaining full pytest power (fixtures, plugins, parametrize, markers).
- **pytest-playwright** provides the `page`, `browser`, and `context` fixtures automatically — no manual browser setup needed.
- **Shared steps** live in `conftest.py` so common actions (e.g., login) are defined once and reused across features.
- **Page Object Model** is available via `base_page.py` for complex page interactions.
- **Environment variables** are loaded from `.env` via `python-dotenv` for credentials and config.

---

## Project Structure

```
PlaywrightPython/
├── .claude/
│   └── agents/
│       ├── playwright-test-generator.md   # AI agent: generates tests from plans
│       ├── playwright-test-healer.md      # AI agent: debugs & fixes failing tests
│       └── playwright-test-planner.md     # AI agent: creates comprehensive test plans
├── tests/
│   ├── features/                          # Gherkin feature files
│   │   ├── login_logout.feature           #   Login/Logout scenarios
│   │   └── saucedemo.feature              #   Product, cart & checkout scenarios
│   ├── step_defs/                         # Step definition modules
│   │   ├── conftest.py                    #   Shared steps (e.g., login)
│   │   ├── test_login_logout.py           #   Login/Logout step definitions
│   │   └── test_saucedemo.py              #   Saucedemo step definitions
│   ├── page_objects/                      # Page Object Model classes
│   │   └── base_page.py                   #   Base page with shared utilities
│   ├── conftest.py                        # Root fixtures (browser config, env)
│   └── test_example.py                    # Standalone pytest-playwright examples
├── .env                                   # Environment variables (credentials, config)
├── .gitignore
├── .mcp.json                              # MCP server config for Playwright
├── pytest.ini                             # pytest configuration (base_url)
├── requirements.txt                       # Python dependencies
└── README.md
```

---

## Tech Stack

| Component            | Technology                        |
|----------------------|-----------------------------------|
| Language             | Python 3.14                       |
| Test Framework       | pytest 9.x                        |
| BDD Framework        | pytest-bdd 8.x (Gherkin/Cucumber) |
| Browser Automation   | pytest-playwright 0.7.x           |
| Environment Config   | python-dotenv                     |
| AI Test Agents       | Claude Code + Playwright MCP      |

---

## Features

- **BDD with Gherkin** — Write tests in plain English using Given/When/Then syntax
- **DataTable Support** — Pass tabular data directly in feature files for data-driven steps
- **Shared Step Definitions** — Common steps (login, navigation) defined once in `conftest.py`
- **Page Object Model** — `BasePage` class with dialog handling, API capture, and element utilities
- **Automatic Browser Management** — pytest-playwright handles browser lifecycle
- **Multi-Browser Support** — Chromium, Firefox, WebKit out of the box
- **Environment Variables** — Credentials and config loaded from `.env`
- **AI-Powered Test Agents** — Claude agents for test planning, generation, and healing

### Test Scenarios Covered

| Feature File           | Scenario                      | Description                                        |
|------------------------|-------------------------------|----------------------------------------------------|
| login_logout.feature   | Login and Logout              | Login with credentials, logout via menu            |
| saucedemo.feature      | Check all products exist      | Verify all 6 products are visible on inventory     |
| saucedemo.feature      | Buy products                  | Add to cart → checkout → complete order            |
| saucedemo.feature      | Remove products               | Add to cart → remove item → verify removal         |

---

## How It Works

### 1. Feature Files (Gherkin)

Tests are written in `.feature` files using Gherkin syntax that non-technical stakeholders can read:

```gherkin
Feature: Saucedemo

Scenario: Buy products
    Given Login to the application
    When Add products to cart
        | ProductName           |
        | Sauce Labs Onesie     |
        | Sauce Labs Bike Light |
    And Go to Cart
    Then Validate products in cart
        | ProductName           |
        | Sauce Labs Onesie     |
        | Sauce Labs Bike Light |
    When Click on checkout
    And Checkout
        | FirstName | LastName | PostalCode |
        | John      | Doe      | 12345      |
    Then Validate products in checkout
        ...
    And Complete order
    And Validate order is complete
```

### 2. Step Definitions

Each Gherkin step maps to a Python function via decorators:

```python
from pytest_bdd import given, when, then, scenarios
from playwright.sync_api import Page, expect

scenarios("../features/saucedemo.feature")

@when("Add products to cart")
def add_products_to_cart(page: Page, datatable):
    products = [row[0] for row in datatable[1:]]  # Skip header row
    for product in products:
        item = page.locator(".inventory_item", has=page.locator(".inventory_item_name", has_text=product))
        item.locator("button", has_text="Add to cart").click()
```

### 3. Shared Steps

Steps used across multiple features (like login) go in `tests/step_defs/conftest.py`:

```python
@given("Login to the application")
def login_to_application(page: Page):
    page.goto("/")
    page.fill("#user-name", os.getenv("USERS", "standard_user").split(",")[0])
    page.fill("#password", os.getenv("PASSWORD", "secret_sauce"))
    page.click("#login-button")
```

### 4. DataTables

Feature file tables are passed as a `datatable` parameter — a list of lists where `datatable[0]` is the header and `datatable[1:]` are data rows:

```python
@when("Checkout")
def checkout(page: Page, datatable):
    data = datatable[1]  # First data row
    page.fill("#first-name", data[0])   # "John"
    page.fill("#last-name", data[1])    # "Doe"
    page.fill("#postal-code", data[2])  # "12345"
```

### 5. Test Execution Flow

```
pytest collects test_*.py files
    → scenarios() links feature files to test modules
    → Each Gherkin scenario becomes a pytest test function
    → Steps are matched to @given/@when/@then decorated functions
    → pytest-playwright provides the page fixture
    → Playwright drives the browser
```

---

## Prerequisites

- **Python** >= 3.10
- **Node.js** (for Playwright MCP server / Claude agents)

---

## Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/jjkst/playwright-python-bdd.git
   cd playwright-python-bdd
   ```

2. **Create virtual environment and install dependencies**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate        # Windows
   # source .venv/bin/activate   # macOS/Linux
   python -m ensurepip --upgrade
   python -m pip install -r requirements.txt
   ```

3. **Install Playwright browsers**
   ```bash
   python -m playwright install
   ```

4. **Configure environment** (optional — defaults work for saucedemo.com)
   ```bash
   # .env file
   HEADLESS_BROWSER=false
   USERS=standard_user
   PASSWORD=secret_sauce
   ```

---

## Running Tests

Activate the virtual environment first, then run pytest directly.

### Run all BDD tests
```bash
pytest tests/step_defs/ -v
```

### Run a specific feature
```bash
pytest tests/step_defs/test_login_logout.py -v
pytest tests/step_defs/test_saucedemo.py -v
```

### Run a specific scenario by name
```bash
pytest tests/step_defs/ -k "test_buy_products" -v
```

### Run standalone (non-BDD) tests
```bash
pytest tests/test_example.py -v
```

### Run all tests (BDD + standalone)
```bash
pytest -v
```

### Run in headed mode (visible browser)
```bash
pytest --headed
```

### Run with a specific browser
```bash
pytest --browser chromium
pytest --browser firefox
pytest --browser webkit
```

### Run on multiple browsers
```bash
pytest --browser chromium --browser firefox --browser webkit
```

### Run in slow motion (for debugging)
```bash
pytest --slowmo 500
```

### Generate test code with Playwright Codegen
```bash
python -m playwright codegen https://www.saucedemo.com
```

---

## Writing Tests

### Adding a new feature

1. **Create a feature file** in `tests/features/`:
   ```gherkin
   Feature: My Feature

   Scenario: My scenario
       Given some precondition
       When I perform an action
       Then I see the expected result
   ```

2. **Create step definitions** in `tests/step_defs/test_my_feature.py`:
   ```python
   from pytest_bdd import scenarios, given, when, then
   from playwright.sync_api import Page, expect

   scenarios("../features/my_feature.feature")

   @given("some precondition")
   def precondition(page: Page):
       page.goto("/some-page")

   @when("I perform an action")
   def perform_action(page: Page):
       page.click("#my-button")

   @then("I see the expected result")
   def verify_result(page: Page):
       expect(page.locator("#result")).to_be_visible()
   ```

3. **For shared steps**, add them to `tests/step_defs/conftest.py` instead.

### Using parameterized steps

```gherkin
Then Validate product "Sauce Labs Onesie" is removed from checkout
```

```python
from pytest_bdd import parsers

@then(parsers.parse('Validate product "{product_name}" is removed from checkout'))
def validate_removed(page: Page, product_name: str):
    expect(page.locator(".cart_item", has=page.locator(".inventory_item_name", has_text=product_name))).not_to_be_visible()
```

---

## Reporting

### Default pytest output
pytest displays pass/fail results in the terminal by default.

### HTML Report (requires pytest-html)
```bash
pip install pytest-html
pytest --html=report.html --self-contained-html
```

### JUnit XML (for CI integration)
```bash
pytest --junitxml=results.xml
```

---

## Using Playwright Agents under Claude

This project includes three AI-powered agents that integrate with Claude Code via the Playwright MCP (Model Context Protocol) server. These agents can plan, generate, and fix tests autonomously by controlling a real browser.

### MCP Server Setup

The `.mcp.json` file configures the Playwright MCP server:

```json
{
  "mcpServers": {
    "playwright-test": {
      "command": "npx",
      "args": ["playwright", "run-test-mcp-server"]
    }
  }
}
```

This server provides Claude with browser automation tools (click, type, navigate, snapshot, etc.) and test management tools (run, debug, list, generate). The MCP server uses `npx` so Node.js must be available on the PATH.

---

### 1. Test Planner Agent

**Purpose:** Creates comprehensive test plans by exploring a live web application.

**How to invoke in Claude Code:**
```
@playwright-test-planner Create a test plan for https://www.saucedemo.com
```

**What it does:**
1. Opens the application in a real browser via `planner_setup_page`
2. Explores the interface by navigating pages, clicking elements, and taking snapshots
3. Maps out user flows and identifies critical paths
4. Designs test scenarios covering happy paths, edge cases, and error handling
5. Saves a structured markdown test plan via `planner_save_plan`

---

### 2. Test Generator Agent

**Purpose:** Converts test plans into working pytest-playwright test code by executing each step in a real browser.

**How to invoke in Claude Code:**
```
@playwright-test-generator Generate tests from the test plan in specs/plan.md
```

**What it does:**
1. Reads the test plan with all steps and verification criteria
2. Sets up the browser page and manually executes each step to validate it works
3. Generates Python test files following pytest conventions (`test_*.py`)

---

### 3. Test Healer Agent

**Purpose:** Automatically debugs and fixes failing Playwright tests.

**How to invoke in Claude Code:**
```
@playwright-test-healer Fix the failing tests
```

**What it does:**
1. Runs all tests to identify failures
2. Debugs each failure using MCP tools (snapshots, console, network)
3. Analyzes root cause: stale selectors, timing issues, data dependencies
4. Fixes the code, re-runs, and iterates until all tests pass

---

### Agent Workflow

```
     Test Planner                Test Generator              Test Healer
     ───────────                ───────────────             ────────────
    Explore app UI          Read test plan               Run tests
         │                       │                            │
    Map user flows          Execute steps in browser     Identify failures
         │                       │                            │
    Design scenarios        Read execution log           Debug with MCP tools
         │                       │                            │
    Save test plan ──────> Generate test_*.py files ──> Fix & verify
    (markdown)              (pytest + playwright)        (iterate until green)
```
