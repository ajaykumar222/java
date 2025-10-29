"""
Test suite for KO Planner login functionality
"""
import pytest
import re
from playwright.sync_api import Page, expect
from pages.login_page import LoginPage

def test_valid_login(page: Page, base_url: str, uat_credentials: dict):
    """Test successful login with valid credentials"""
    # Initialize login page
    login_page = LoginPage(page)
    
    # Navigate to login page
    login_page.navigate(base_url)
    
    # Perform login with valid credentials
    login_page.login(
        email=uat_credentials["email"],
        password=uat_credentials["password"]
    )
    
    # Verify successful login
    login_page.verify_successful_navigation(base_url)

def test_invalid_password(page: Page, base_url: str, uat_credentials: dict):
    """Test login failure with invalid password"""
    login_page = LoginPage(page)
    login_page.navigate(base_url)
    
    # Try login with invalid password
    login_page.login(
        email=uat_credentials["email"],
        password="InvalidPass123!"
    )
    
    # Verify error message (case-insensitive match for 'invalid' to be resilient)
    expect(login_page.error_message).to_be_visible(timeout=5000)
    expect(login_page.error_message).to_contain_text(re.compile(r"invalid", re.I))

def test_empty_fields_validation(page: Page, base_url: str):
    """Test form validation for empty fields"""
    login_page = LoginPage(page)
    login_page.navigate(base_url)
    
    # Test completely empty form
    login_page.login("", "")
    email_error, password_error = login_page.verify_validation_messages()
    assert email_error and password_error, "Validation messages should be shown for both fields"
    
    # Test empty email only
    login_page.login("", "somepassword")
    email_error, password_error = login_page.verify_validation_messages()
    assert email_error and not password_error, "Validation message should be shown for email only"
    
    # Test empty password only
    login_page.login("test@example.com", "")
    email_error, password_error = login_page.verify_validation_messages()
    assert not email_error and password_error, "Validation message should be shown for password only"