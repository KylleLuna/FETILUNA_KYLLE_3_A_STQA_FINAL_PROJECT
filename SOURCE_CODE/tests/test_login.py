import pytest
from config import config
from pages.login_page import LoginPage

#POSITIVE TESTS
def test_valid_login(driver):
    login_page = LoginPage(driver)

    login_page.open()
    login_page.login(config.USERNAME, config.PASSWORD)

    assert 'https://www.saucedemo.com/inventory.html' in driver.current_url

#NEGATIVE TESTS
@pytest.mark.parametrize(
    "username, password, error_message",
    [
        ("invalid_user", "secret_sauce", "Epic sadface: Username and password do not match any user in this service"), 
        ("standard_user", "wrong_password", "Epic sadface: Username and password do not match any user in this service"), 
        ("", "secret_sauce","Epic sadface: Username is required"), 
        ("standard_user", "", "Epic sadface: Password is required"),
        ("locked_out_user", "secret_sauce", "Epic sadface: Sorry, this user has been locked out."),
        ("", "", "Epic sadface: Username is required"),
        ("STANDARD_USER", "secret_sauce", "Epic sadface: Username and password do not match any user in this service")
    ]
)
def test_invalid_login(driver, username, password, error_message):
    login_page = LoginPage(driver)

    login_page.open()
    login_page.login(username, password)

    assert login_page.get_error_message() == error_message