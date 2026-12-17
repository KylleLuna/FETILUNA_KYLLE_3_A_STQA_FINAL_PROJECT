from pages.inventory_page import InventoryPage

#-----FUNCTIONAL TESTS-----
def test_sort_products_az(logged_in_driver):
    inventory = InventoryPage(logged_in_driver)
    inventory.sort_products('az')

    product_names = inventory.get_product_names()

    assert product_names == sorted(product_names)

def test_sort_products_za(logged_in_driver):
    inventory = InventoryPage(logged_in_driver)
    inventory.sort_products('za')

    product_names = inventory.get_product_names()

    assert product_names == sorted(product_names, reverse=True)

def test_sort_prices_lohi(logged_in_driver):
    inventory = InventoryPage(logged_in_driver)
    inventory.sort_products('lohi')

    product_prices = inventory.get_product_prices()

    price_num = [float(price.replace("$", "")) for price in product_prices]

    assert price_num == sorted(price_num)

def test_sort_prices_hilo(logged_in_driver):
    inventory = InventoryPage(logged_in_driver)
    inventory.sort_products('hilo')

    product_prices = inventory.get_product_prices()

    price_num = [float(price.replace("$", "")) for price in product_prices]

    assert price_num == sorted(price_num, reverse=True)

#-----POSITIVE TESTS-----
def test_add_one_product(logged_in_driver):
    inventory = InventoryPage(logged_in_driver)
    inventory.add_backpack_to_cart()
    cart_count = inventory.get_cart_count()

    assert cart_count > 0

def test_remove_one_product(logged_in_driver):
    inventory = InventoryPage(logged_in_driver)
    inventory.add_backpack_to_cart()
    inventory.remove_backpack_from_cart()
    cart_count = inventory.get_cart_count()

    assert cart_count == 0

def test_add_multiple_products(logged_in_driver):
    inventory = InventoryPage(logged_in_driver)
    inventory.add_all_items()
    cart_count = inventory.get_cart_count()

    assert cart_count == 6

#-----UI TESTING-----
def test_inventory_page_loads(logged_in_driver):
    inventory = InventoryPage(logged_in_driver)

    assert inventory.get_title() == "Products" 

def test_product_count(logged_in_driver):
    inventory = InventoryPage(logged_in_driver)

    assert len(inventory.get_inventory_items()) > 0

def test_visible_product_names(logged_in_driver):
    inventory = InventoryPage(logged_in_driver)

    product_names = inventory.get_product_names()

    assert len(product_names) > 0
    assert all(name.strip() for name in product_names)

def test_visible_product_image(logged_in_driver):
    inventory = InventoryPage(logged_in_driver)
    
    product_image = inventory.get_product_images()
    
    for image in product_image:
        assert image.is_displayed()
        assert image.get_attribute("naturalWidth") != "0"

def test_visible_product_desc(logged_in_driver):
    inventory = InventoryPage(logged_in_driver)

    product_descs = inventory.get_product_description()

    assert len(product_descs) > 0
    assert all(desc.strip() for desc in product_descs)

#-----DATA VALIDATION TESTS-----
def test_visible_product_prices(logged_in_driver):
    inventory = InventoryPage(logged_in_driver)

    product_prices = inventory.get_product_prices()

    assert len(product_prices) > 0
    assert all(price.strip() for price in product_prices)