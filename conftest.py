"""
Pytest configuration for Playwright tests
"""
import pytest
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# @pytest.fixture(scope="session")
# def browser_context_args():
#     """Configure browser context"""
#     return {
#         "viewport": {"width": 1920, "height": 1080},
#         "ignore_https_errors": True,
#     }

@pytest.fixture(scope="session")
def browser_type_launch_args():
    """Configure browser launch"""
    return {
        "headless": False,
        "slow_mo": 500,
    }

# FIXED: Changed scope from "function" to "session"
@pytest.fixture(scope="session")
def base_url():
    """Base URL for KO Planner"""
    return "https://koplanner-uat.coca-cola.com"

@pytest.fixture(scope="function")
def uat_credentials():
    """Get UAT credentials from environment"""
    return {
        "email": os.getenv("UAT_EMAIL", "test@example.com"),
        "password": os.getenv("UAT_PASSWORD", "password123")
    }