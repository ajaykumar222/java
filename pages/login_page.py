from playwright.sync_api import Page, expect
import re

class LoginPage:
    """Page object for the login page"""
    
    def __init__(self, page: Page):
        self.page = page
        # Using more reliable selectors that match the actual application
        self.email_input = page.locator("input[type='email'], input[name='email']")
        self.password_input = page.locator("input[type='password'], input[name='password']")
        # Do not bind a broad login_button here because multiple buttons may match.
        # Use _get_login_button() to resolve the correct visible login button at click time.
        self.error_message = page.locator(".error-message, .alert-error, [role='alert']")
        self.email_error = page.locator("input[type='email']:invalid, input[name='email']:invalid, #email-error")
        self.password_error = page.locator("input[type='password']:invalid, input[name='password']:invalid, #password-error")

    def navigate(self, base_url: str) -> None:
        """Navigate to the login page"""
        # Navigate to the base URL (app may redirect to login)
        self.page.goto(base_url)
        # Wait for login form to be ready
        self.page.wait_for_selector("input[type='email'], input[name='email']", state="visible", timeout=10000)

        
    def login(self, email: str, password: str) -> None:
        """Perform login with given credentials"""
        # Wait for and fill email
        self.email_input.wait_for(state="visible", timeout=5000)
        self.email_input.fill(email)
        
        # Wait for and fill password
        self.password_input.wait_for(state="visible", timeout=5000)
        self.password_input.fill(password)
        
        # Find the most appropriate login button and click it
        login_btn = self._get_login_button()
        login_btn.wait_for(state="visible", timeout=5000)
        login_btn.click()

    def _get_login_button(self):
        """Return the most likely login button locator (first visible match).

        Tries a list of selectors in priority order and returns the first visible
        button locator. Falls back to the first <button> on the page.
        """
        selectors = [
            "button#loginEmail",
            "button#login",
            "button[aria-label='Login']",
            "button:has-text('Login')",
            "button:has-text('Sign In')",
        ]
        for sel in selectors:
            loc = self.page.locator(sel).first
            try:
                if loc.is_visible():
                    return loc
            except Exception:
                # If resolving this locator fails, try the next one
                continue
        # fallback
        return self.page.locator('button').first

    def get_error_message(self) -> str:
        """Get the error message text if present"""
        return self.error_message.text_content()

    def verify_validation_messages(self) -> tuple[bool, bool]:
        """Verify if validation messages are shown for email and password
        Returns tuple of (email_error_visible, password_error_visible)
        """
        # Do not click again here; caller should have attempted submission already.
        # Small delay for any client-side validation to take effect
        self.page.wait_for_timeout(300)

        return (
            self.email_error.is_visible() or bool(self.email_input.evaluate("el => el.validationMessage")),
            self.password_error.is_visible() or bool(self.password_input.evaluate("el => el.validationMessage"))
        )

    def verify_successful_navigation(self, base_url: str) -> None:
        """Verify successful login by checking URL and user menu"""
        # Wait for navigation to complete
        self.page.wait_for_load_state("networkidle", timeout=10000)
        # Check URL to ensure we've been routed into the application.
        # Accept any path under /app/ to be resilient to app route changes.
        pattern = re.compile(rf"{re.escape(base_url)}/app/.*")
        expect(self.page).to_have_url(pattern, timeout=20000)

        try:
            # Debug: Save page state for selector inspection
            self.page.screenshot(path="debug_after_login.png")
            with open("debug_page.html", "w", encoding="utf-8") as f:
                f.write(self.page.content())
            
            # Try multiple common patterns for user/profile menu detection
            selectors = [
                "[aria-label*='user' i]",  # Case-insensitive aria-label containing 'user'
                "[aria-label*='profile' i]",  # Profile menu
                "[data-testid*='user']",  # Test IDs
                "[data-testid*='profile']",
                "header button:has(img)",  # Header buttons with images
                ".MuiAvatar-root",  # Material-UI avatar component
                "nav button:has(img[alt])",  # Nav buttons with image alt text
                "[class*='avatar' i]",  # Class containing 'avatar'
                "[class*='profile' i]"  # Class containing 'profile'
            ]
            
            # Try each selector and use the first visible match
            for selector in selectors:
                menu = self.page.locator(selector).first
                try:
                    if menu.is_visible():
                        print(f"Found visible menu with selector: {selector}")
                        expect(menu).to_be_visible(timeout=5000)  # Verify it stays visible
                        return  # Success - menu found and verified
                except Exception as e:
                    print(f"Selector {selector} failed: {str(e)}")
                    continue
            
            # If we get here, no menu was found - take a final screenshot
            self.page.screenshot(path="debug_no_menu_found.png")
            raise AssertionError("Could not find user menu with any known selector pattern")
            
        except Exception as e:
            print(f"Debug info saved to debug_after_login.png and debug_page.html")
            raise  # Re-raise the original error