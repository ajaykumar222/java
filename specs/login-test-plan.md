# KO Planner Login Functionality - Test Plan

## Application Overview

The KO Planner UAT environment login functionality provides secure access to the application's master configurator and DC priority mapping features. This test plan covers the core login functionality, validation, and error handling.

## Test Environment

- **Base URL**: https://koplanner-uat.coca-cola.com
- **Framework**: pytest-playwright
- **Browser**: Chromium (headless=False, slow_mo=500ms)
- **Viewport**: Default browser viewport

## Test Scenarios

### 1. Valid Login Flow

**Description**: Verify that users can successfully log in with valid credentials.

**Test Function**: `test_valid_login`

**Steps**:
1. Navigate to the login page
2. Enter valid email from environment variable `UAT_EMAIL`
3. Enter valid password from environment variable `UAT_PASSWORD`
4. Click the login button
5. Wait for successful navigation

**Expected Results**:
- User is successfully authenticated
- User is redirected to the master configurator page
- User session is established
- No error messages are displayed

### 2. Invalid Password

**Description**: Verify that appropriate error messages are shown when using incorrect password.

**Test Function**: `test_invalid_password`

**Steps**:
1. Navigate to the login page
2. Enter valid email from environment variable `UAT_EMAIL`
3. Enter incorrect password "InvalidPass123!"
4. Click the login button

**Expected Results**:
- User remains on login page
- Error message is displayed indicating invalid credentials
- No session is established
- User can attempt to log in again

### 3. Empty Fields Validation

**Description**: Verify that the system properly validates empty form fields.

**Test Function**: `test_empty_fields_validation`

#### 3.1 Empty Email and Password

**Steps**:
1. Navigate to the login page
2. Leave email field empty
3. Leave password field empty
4. Click the login button

**Expected Results**:
- Form submission is prevented
- Validation messages appear for both fields
- Focus remains on the first empty required field

#### 3.2 Empty Email Only

**Steps**:
1. Navigate to the login page
2. Leave email field empty
3. Enter valid password
4. Click the login button

**Expected Results**:
- Form submission is prevented
- Validation message appears for email field
- Focus remains on email field

#### 3.3 Empty Password Only

**Steps**:
1. Navigate to the login page
2. Enter valid email
3. Leave password field empty
4. Click the login button

**Expected Results**:
- Form submission is prevented
- Validation message appears for password field
- Focus remains on password field

## Implementation Notes

### Python Test Structure
```python
import pytest
from playwright.sync_api import Page, expect

def test_valid_login(page: Page, base_url: str, uat_credentials: dict):
    # Navigate to login page
    page.goto(f"{base_url}/login")
    
    # Fill login form
    page.fill("[data-test=email-input]", uat_credentials["email"])
    page.fill("[data-test=password-input]", uat_credentials["password"])
    
    # Click login button
    page.click("[data-test=login-button]")
    
    # Assert successful login
    expect(page).to_have_url(f"{base_url}/app/1/master-configurator/dc-priority-mapping")
    expect(page.locator("[data-test=user-menu]")).to_be_visible()

def test_invalid_password(page: Page, base_url: str, uat_credentials: dict):
    page.goto(f"{base_url}/login")
    
    # Fill form with invalid password
    page.fill("[data-test=email-input]", uat_credentials["email"])
    page.fill("[data-test=password-input]", "InvalidPass123!")
    
    page.click("[data-test=login-button]")
    
    # Assert error message
    expect(page.locator("[data-test=error-message]")).to_be_visible()
    expect(page.locator("[data-test=error-message]")).to_contain_text("Invalid credentials")

def test_empty_fields_validation(page: Page, base_url: str):
    page.goto(f"{base_url}/login")
    
    # Test empty fields
    page.click("[data-test=login-button]")
    
    # Assert validation messages
    expect(page.locator("[data-test=email-error]")).to_be_visible()
    expect(page.locator("[data-test=password-error]")).to_be_visible()
```

### Test Data Management
- Credentials are managed through environment variables
- Test fixtures are defined in conftest.py
- Each test function uses independent test data
- Tests are idempotent and can be run in any order

### Best Practices
1. Use page object pattern for maintainability
2. Implement proper waiting strategies
3. Use data-test attributes for stable selectors
4. Clear browser state between tests
5. Handle loading states appropriately
6. Log relevant test information for debugging

## Prerequisites
- Python environment with pytest-playwright installed
- Environment variables configured:
  - UAT_EMAIL
  - UAT_PASSWORD
- Network access to UAT environment
- Required permissions and valid test credentials