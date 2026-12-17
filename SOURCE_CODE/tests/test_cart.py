from pages.inventory_page import InventoryPage
from pages.cart_page import CartPage

def test_cart_page_loads(logged_in_driver):
    inventory = InventoryPage(logged_in_driver)
    inventory.click_cart()

    cart = CartPage(logged_in_driver)

    assert cart.get_title() == "Your Cart"

def test_verify_selected_product(logged_in_driver):
    inventory = InventoryPage(logged_in_driver)
    inventory.add_backpack_to_cart()
    inventory.click_cart()

    cart = CartPage(logged_in_driver)

    assert cart.get_product_names() == ["Sauce Labs Backpack"]

def test_verify_product_price(logged_in_driver):
    inventory = InventoryPage(logged_in_driver)
    inventory.add_backpack_to_cart()
    inventory.click_cart()

    cart = CartPage(logged_in_driver)

    assert cart.get_product_prices() == ["$29.99"]

def test_remove_product(logged_in_driver):
    inventory = InventoryPage(logged_in_driver)
    inventory.add_backpack_to_cart()
    inventory.click_cart()

    cart = CartPage(logged_in_driver)
    cart.remove_backpack_from_cart()

    assert "Sauce Labs Backpack" not in cart.get_product_names()

def test_remove_all_products(logged_in_driver):
    inventory = InventoryPage(logged_in_driver)
    inventory.add_all_items()
    inventory.click_cart()

    cart = CartPage(logged_in_driver)
    cart.remove_all_items()

    cart_count = cart.get_cart_count()

    assert cart_count == 0

def test_continue_shopping_button(logged_in_driver):
    inventory = InventoryPage(logged_in_driver)
    inventory.add_backpack_to_cart()
    inventory.click_cart()

    cart = CartPage(logged_in_driver)
    cart.click_continue_shopping()

    assert logged_in_driver.current_url == "https://www.saucedemo.com/inventory.html"

def test_checkout_button(logged_in_driver):
    inventory = InventoryPage(logged_in_driver)
    inventory.add_backpack_to_cart()
    inventory.click_cart()

    cart = CartPage(logged_in_driver)
    cart.proceed_to_checkout()

    assert logged_in_driver.current_url == "https://www.saucedemo.com/checkout-step-one.html"

def test_checkout_with_empty_cart(logged_in_driver):
    inventory = InventoryPage(logged_in_driver)
    inventory.click_cart()

    cart = CartPage(logged_in_driver)
    cart.proceed_to_checkout()

    cart_count = cart.get_cart_count()
    
    assert cart_count == 0
    assert logged_in_driver.current_url == "https://www.saucedemo.com/checkout-step-one.html"