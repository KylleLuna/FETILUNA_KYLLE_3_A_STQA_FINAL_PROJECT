from pages.checkout_page import CheckoutPage
from pages.cart_page import CartPage
from pages.inventory_page import InventoryPage
from pages.overview_page import OverviewPage
from pages.complete_page import CompletePage

def test_verify_checkout_item_list(logged_in_driver):
    inventory = InventoryPage(logged_in_driver)
    inventory.add_all_items()
    inventory.click_cart()

    cart = CartPage(logged_in_driver)
    cart.proceed_to_checkout()

    checkout = CheckoutPage(logged_in_driver)
    checkout.form("John", "Doe", "W1B 5TG")

    overview = OverviewPage(logged_in_driver)
    items = overview.get_item_names()

    assert len(items) > 0

def test_item_subtotal(logged_in_driver):
    inventory = InventoryPage(logged_in_driver)
    inventory.add_all_items()
    prices = inventory.get_product_prices()
    expected_subtotal = sum(float(price.replace("$", "")) for price in prices)
    
    inventory.click_cart()

    cart = CartPage(logged_in_driver)
    cart.proceed_to_checkout()

    checkout = CheckoutPage(logged_in_driver)
    checkout.form("John", "Doe", "W1B 5TG")

    overview = OverviewPage(logged_in_driver)
    actual_subtotal = float(overview.get_subtotal().replace("Item total: $", ""))

    assert actual_subtotal == expected_subtotal

def test_order_subtotal(logged_in_driver):
    inventory = InventoryPage(logged_in_driver)
    inventory.add_all_items()
    prices = inventory.get_product_prices()
    expected_subtotal = sum(float(price.replace("$", "")) for price in prices)
    
    inventory.click_cart()

    cart = CartPage(logged_in_driver)
    cart.proceed_to_checkout()

    checkout = CheckoutPage(logged_in_driver)
    checkout.form("John", "Doe", "W1B 5TG")

    overview = OverviewPage(logged_in_driver)
    actual_subtotal = float(overview.get_subtotal().replace("Item total: $", ""))

    assert actual_subtotal == expected_subtotal

def test_order_tax(logged_in_driver):
    inventory = InventoryPage(logged_in_driver)
    inventory.add_all_items()
    inventory.click_cart()

    cart = CartPage(logged_in_driver)
    cart.proceed_to_checkout()

    checkout = CheckoutPage(logged_in_driver)
    checkout.form("John", "Doe", "W1B 5TG")

    overview = OverviewPage(logged_in_driver)

    subtotal = float(overview.get_subtotal().replace("Item total: $", ""))
    actual_tax = float(overview.get_tax().replace("Tax: $", ""))

    expected_tax = round(subtotal * 0.08, 2)

    assert actual_tax == expected_tax

def test_order_total(logged_in_driver):
    inventory = InventoryPage(logged_in_driver)
    inventory.add_all_items()
    inventory.click_cart()

    cart = CartPage(logged_in_driver)
    cart.proceed_to_checkout()

    checkout = CheckoutPage(logged_in_driver)
    checkout.form("John", "Doe", "W1B 5TG")

    overview = OverviewPage(logged_in_driver)
    subtotal = float(overview.get_subtotal().replace("Item total: $", ""))
    tax = float(overview.get_tax().replace("Tax: $", ""))
    expected_total = subtotal + tax

    actual_total = float(overview.get_total().replace("Total: $", ""))

    assert actual_total == expected_total

def test_cancel_order(logged_in_driver):
    inventory = InventoryPage(logged_in_driver)
    inventory.add_all_items()
    inventory.click_cart()

    cart = CartPage(logged_in_driver)
    cart.proceed_to_checkout()

    checkout = CheckoutPage(logged_in_driver)
    checkout.form("John", "Doe", "W1B 5TG")

    overview = OverviewPage(logged_in_driver)
    overview.click_cancel()

    assert logged_in_driver.current_url == "https://www.saucedemo.com/inventory.html"

def test_finish_order(logged_in_driver):
    inventory = InventoryPage(logged_in_driver)
    inventory.add_all_items()
    inventory.click_cart()

    cart = CartPage(logged_in_driver)
    cart.proceed_to_checkout()

    checkout = CheckoutPage(logged_in_driver)
    checkout.form("John", "Doe", "W1B 5TG")

    overview = OverviewPage(logged_in_driver)
    overview.click_finish()

    assert logged_in_driver.current_url == "https://www.saucedemo.com/checkout-complete.html"

def test_finish_empty_order(logged_in_driver):
    inventory = InventoryPage(logged_in_driver)
    inventory.click_cart()

    cart = CartPage(logged_in_driver)
    cart.proceed_to_checkout()

    checkout = CheckoutPage(logged_in_driver)
    checkout.form("John", "Doe", "W1B 5TG")

    overview = OverviewPage(logged_in_driver)
    overview.click_finish()

    assert logged_in_driver.current_url == "https://www.saucedemo.com/checkout-complete.html"

def test_complete_order(logged_in_driver):
    inventory = InventoryPage(logged_in_driver)
    inventory.add_backpack_to_cart()
    inventory.click_cart()

    cart = CartPage(logged_in_driver)
    cart.proceed_to_checkout()

    checkout = CheckoutPage(logged_in_driver)
    checkout.form("John", "Doe", "W1B 5TG")

    overview = OverviewPage(logged_in_driver)
    overview.click_finish()

    complete = CompletePage(logged_in_driver)

    assert complete.get_confirmation_title() == "Checkout: Complete!"

def test_confirm_message(logged_in_driver):
    inventory = InventoryPage(logged_in_driver)
    inventory.add_backpack_to_cart()
    inventory.click_cart()

    cart = CartPage(logged_in_driver)
    cart.proceed_to_checkout()

    checkout = CheckoutPage(logged_in_driver)
    checkout.form("John", "Doe", "W1B 5TG")

    overview = OverviewPage(logged_in_driver)
    overview.click_finish()

    complete = CompletePage(logged_in_driver)

    assert complete.get_success_message() == "Thank you for your order!"

def test_back_home(logged_in_driver):
    inventory = InventoryPage(logged_in_driver)
    inventory.add_backpack_to_cart()
    inventory.click_cart()

    cart = CartPage(logged_in_driver)
    cart.proceed_to_checkout()

    checkout = CheckoutPage(logged_in_driver)
    checkout.form("John", "Doe", "W1B 5TG")

    overview = OverviewPage(logged_in_driver)
    overview.click_finish()

    complete = CompletePage(logged_in_driver)
    complete.click_back_home()

    assert logged_in_driver.current_url == "https://www.saucedemo.com/inventory.html"