import os
import re
from pathlib import Path
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from config import config
from pages.login_page import LoginPage

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SCREENSHOTS_DIR = PROJECT_ROOT / "SCREENSHOTS"

@pytest.fixture
def driver():
    options = Options()
    options.add_argument("--start-maximized")
    options.add_argument("--incognito")
    browser = webdriver.Chrome(options=options)
    browser.implicitly_wait(5)
    yield browser
    browser.quit()

@pytest.fixture
def logged_in_driver(driver):
    driver.get(config.BASE_URL)
    login = LoginPage(driver)
    login.login(config.USERNAME, config.PASSWORD)
    yield driver

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    if report.when == "call" and report.failed:

        driver = (item.funcargs.get("driver") or item.funcargs.get("logged_in_driver"))

        if driver:
            # Navigate from SOURCE_CODE to the project root
            project_root = Path(__file__).resolve().parent.parent

            # Target the SCREENSHOTS folder
            screenshot_dir = project_root / "SCREENSHOTS"
            screenshot_dir.mkdir(parents=True, exist_ok=True)

            # Sanitize the test name
            safe_name = re.sub(r'[\\/:*?"<>|]','',item.nodeid)

            screenshot_path = screenshot_dir / f"{safe_name}.png"

            # Capture screenshot
            driver.save_screenshot(str(screenshot_path))

            print(f"\nScreenshot saved to: {screenshot_path}")