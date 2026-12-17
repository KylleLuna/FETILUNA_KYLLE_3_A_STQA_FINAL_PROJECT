from selenium.webdriver.common.by import By
from pages.base_page import BasePage

class OverviewPage(BasePage):
    SELECTED_ITEMS = (By.CLASS_NAME,'cart_item')
    ITEM_NAMES = (By.CLASS_NAME,'inventory_item_name')

    SUBTOTAL = (By.CLASS_NAME,'summary_subtotal_label')
    TAX = (By.CLASS_NAME,'summary_tax_label')
    TOTAL = (By.CLASS_NAME,'summary_total_label')

    CANCEL = (By.ID,'cancel')
    FINISH = (By.ID,'finish')

    def get_selected_items(self):
        return self.find_all(self.SELECTED_ITEMS)

    def get_item_names(self):
        items = self.get_selected_items()
        return [item.find_element(*self.ITEM_NAMES).text for item in items]

    def get_subtotal(self):
        return self.find(self.SUBTOTAL).text

    def get_tax(self):
        return self.find(self.TAX).text

    def get_total(self):
        return self.find(self.TOTAL).text

    def click_cancel(self):
        self.click(self.CANCEL)

    def click_finish(self):
        self.click(self.FINISH)
        
                
