from selenium.webdriver.common.by import By
from pages.base_page import BasePage
from selenium.webdriver.support.ui import Select

class InventoryPage(BasePage):
    TITLE = (By.CLASS_NAME,'title')
    INVENTORY_ITEMS = (By.CLASS_NAME,'inventory_item')
    ITEM_NAMES = (By.CLASS_NAME,'inventory_item_name')
    ITEM_PRICES = (By.CLASS_NAME,'inventory_item_price')
    ITEM_IMAGE = (By.CLASS_NAME,'inventory_item_img')
    ITEM_DESCRIPTION = (By.CLASS_NAME,'inventory_item_desc')
    
    ADD_ALL_ITEMS = (By.CSS_SELECTOR, '.btn.btn_primary.btn_small.btn_inventory')
    REMOVE_ALL_ITEMS = (By.CSS_SELECTOR,'.btn.btn_secondary.btn_small.btn_inventory')
    ADD_BACKPACK = (By.ID,'add-to-cart-sauce-labs-backpack')
    REMOVE_BACKPACK = (By.ID,'remove-sauce-labs-backpack')
    
    CART_ICON = (By.CLASS_NAME,'shopping_cart_link')
    SORT_DROPDOWN = (By.CLASS_NAME,'product_sort_container')

    MENU = (By.CLASS_NAME,'bm-burger-button')
    LOGOUT_BUTTON = (By.ID,'logout_sidebar_link')

    def click_cart(self):
        self.click(self.CART_ICON)

    def get_title(self):
        return self.find(self.TITLE).text

    def get_inventory_items(self):
        return self.find_all(self.INVENTORY_ITEMS)

    def get_product_names(self):
        items = self.get_inventory_items()
        return [item.find_element(*self.ITEM_NAMES).text for item in items]

    def get_product_prices(self):
        prices = self.get_inventory_items()
        return [price.find_element(*self.ITEM_PRICES).text for price in prices]

    def get_product_images(self):
        return self.find_all(self.ITEM_IMAGE)

    def get_product_description(self):
        elements = self.find_all(self.ITEM_DESCRIPTION)
        return [element.text for element in elements]

    def add_backpack_to_cart(self):
        self.click(self.ADD_BACKPACK)

    def remove_backpack_from_cart(self):
        self.click(self.REMOVE_BACKPACK)

    def add_all_items(self):
        buttons = self.find_all(self.ADD_ALL_ITEMS)

        for button in buttons:
            button.click()

    def get_cart_count(self):
        badges = self.driver.find_elements(*self.CART_ICON)

        if not badges or not badges[0].text.strip():
            return 0

        return int(badges[0].text)

    def sort_products(self, option):
        dropdown = self.find(self.SORT_DROPDOWN)
        Select(dropdown).select_by_value(option)

    def logout(self):
        self.click(self.MENU)
        self.click(self.LOGOUT_BUTTON)
