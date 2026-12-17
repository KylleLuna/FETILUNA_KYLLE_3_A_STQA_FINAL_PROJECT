from selenium.webdriver.common.by import By
from pages.base_page import BasePage

class CompletePage(BasePage):
    TITLE = (By.CLASS_NAME,'title')
    CONFIRM_MSG = (By.CLASS_NAME,'complete-header')
    BACK_HOME = (By.ID,'back-to-products')

    def get_confirmation_title(self):
        return self.find(self.TITLE).text

    def get_success_message(self):
        return self.find(self.CONFIRM_MSG).text

    def click_back_home(self):
        self.click(self.BACK_HOME)