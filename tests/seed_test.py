"""
Seed test to show Python Playwright structure
"""
from playwright.sync_api import Page, expect

def test_seed_example(page: Page, base_url: str):
    
    page.goto(base_url)
    page.wait_for_load_state("networkidle")
    expect(page).to_have_title("NucliOS")
    print(f"✓ Successfully loaded: {base_url}")