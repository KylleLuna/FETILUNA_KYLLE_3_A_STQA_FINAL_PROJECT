from selenium.webdriver.common.by import By
from pages.base_page import BasePage

class CartPage(BasePage):
    TITLE = (By.CLASS_NAME, 'title')
    ITEM_NAME = (By.CLASS_NAME, 'inventory_item_name')
    ITEM_PRICE = (By.CLASS_NAME, 'inventory_item_price')

    REMOVE_BACKPACK = (By.ID, 'remove-sauce-labs-backpack')
    REMOVE_ALL_ITEMS = (By.CSS_SELECTOR,'.btn.btn_secondary.btn_small.cart_button')

    CART_COUNT = (By.CLASS_NAME, 'shopping_cart_badge')
    CART_LIST = (By.CLASS_NAME, 'cart_list')

    CONTINUE_SHOPPING = (By.ID, 'continue-shopping')
    CHECKOUT = (By.ID, 'checkout')

    def get_title(self):
        return self.get_text(self.TITLE)

    def get_product_names(self):
        items = self.driver.find_elements(*self.ITEM_NAME)
        return [item.text for item in items]

    def get_product_prices(self):
        prices = self.driver.find_elements(*self.ITEM_PRICE)
        return [price.text for price in prices]

    def get_cart_list(self):
        return self.find(self.CART_LIST)

    def remove_backpack_from_cart(self):
        self.click(self.REMOVE_BACKPACK)

    def remove_all_items(self):
        buttons = self.driver.find_elements(*self.REMOVE_ALL_ITEMS)

        for button in buttons:
            button.click()

    def get_cart_count(self):
        badge = self.driver.find_elements(*self.CART_COUNT)

        if not badge:
            return 0

        return int(badge[0].text)

    def click_continue_shopping(self):
        self.click(self.CONTINUE_SHOPPING)

    def proceed_to_checkout(self):
        self.click(self.CHECKOUT)
