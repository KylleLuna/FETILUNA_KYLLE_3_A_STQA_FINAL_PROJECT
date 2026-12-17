from selenium.webdriver.common.by import By
from pages.base_page import BasePage

class CheckoutPage(BasePage):
    TITLE = (By.CLASS_NAME,'title')
    FIRST_NAME = (By.ID,'first-name')
    LAST_NAME = (By.ID,'last-name')
    POSTAL_CODE = (By.ID,'postal-code')
    CONTINUE = (By.ID,'continue')
    ERROR_MESSAGE = (By.CSS_SELECTOR,"[data-test='error']")

    def get_title(self):
        return self.find(self.TITLE).text

    def form(self, fname, lname, pcode):
        self.type_text(self.FIRST_NAME, fname)
        self.type_text(self.LAST_NAME, lname)
        self.type_text(self.POSTAL_CODE, pcode)
        self.click(self.CONTINUE)

    def get_error_message(self):
        return self.find(self.ERROR_MESSAGE).text