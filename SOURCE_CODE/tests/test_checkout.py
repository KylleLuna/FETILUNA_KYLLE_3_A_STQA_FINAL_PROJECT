import pytest
from pages.checkout_page import CheckoutPage
from pages.cart_page import CartPage
from pages.inventory_page import InventoryPage

#POSITIVE TESTS
def test_valid_credentials(logged_in_driver):
    inventory = InventoryPage(logged_in_driver)
    inventory.add_backpack_to_cart()
    inventory.click_cart()

    cart = CartPage(logged_in_driver)
    cart.proceed_to_checkout()

    checkout = CheckoutPage(logged_in_driver)
    checkout.form("John", "Doe", "W1B 5TG")

    assert logged_in_driver.current_url == "https://www.saucedemo.com/checkout-step-two.html"

def test_numeric_postal_code(logged_in_driver):
    inventory = InventoryPage(logged_in_driver)
    inventory.add_backpack_to_cart()
    inventory.click_cart()

    cart = CartPage(logged_in_driver)
    cart.proceed_to_checkout()

    checkout = CheckoutPage(logged_in_driver)
    checkout.form("John", "Doe", "12345")

    assert logged_in_driver.current_url == "https://www.saucedemo.com/checkout-step-two.html"

#UI TESTS
def test_checkout_page_loads(logged_in_driver):
    inventory = InventoryPage(logged_in_driver)
    inventory.add_backpack_to_cart()
    inventory.click_cart()

    cart = CartPage(logged_in_driver)
    cart.proceed_to_checkout()

    checkout = CheckoutPage(logged_in_driver)

    assert checkout.get_title() == "Checkout: Your Information"

#NEGATIVE TESTS
@pytest.mark.parametrize(
    "fname, lname, pcode, error_message",
    [
        ("", "Doe", "1234", "Error: First Name is required"), 
        ("John", "", "1234", "Error: Last Name is required"), 
        ("John", "Doe", "", "Error: Postal Code is required"), 
        ("", "", "", "Error: First Name is required"),
        ("?!_|\\/,.~$%^@#&*()-_=+><1", "Doe", "1234", "Error: Invalid Credentials")
    ]
)
def test_invalid_credentials(logged_in_driver, fname, lname, pcode, error_message):
    inventory = InventoryPage(logged_in_driver)
    inventory.add_backpack_to_cart()
    inventory.click_cart()

    cart = CartPage(logged_in_driver)
    cart.proceed_to_checkout()

    checkout = CheckoutPage(logged_in_driver)
    checkout.form(fname, lname, pcode)

    assert checkout.get_error_message() == error_message
