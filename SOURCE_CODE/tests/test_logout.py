from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage

def test_logout(logged_in_driver):
    inventory = InventoryPage(logged_in_driver)
    inventory.logout()

    assert logged_in_driver.current_url == "https://www.saucedemo.com/"

def test_access_inventory_after_logout(driver):
    login_page = LoginPage(driver)
    login_page.open()
    login_page.login("standard_user", "secret_sauce")

    inventory = InventoryPage(driver)
    inventory.logout()

    driver.get("https://www.saucedemo.com/inventory.html")

    assert driver.current_url == "https://www.saucedemo.com/"