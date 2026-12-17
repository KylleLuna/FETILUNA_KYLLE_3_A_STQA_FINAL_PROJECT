from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

class BasePage:

  def __init__(self, driver):
    self.driver = driver
    self.wait = WebDriverWait(driver, 10)

  def find(self, locator):
    return self.wait.until(EC.visibility_of_element_located(locator))

  def find_all(self, locator):
    return self.wait.until(EC.visibility_of_all_elements_located(locator))

  def click(self, locator):
    element = self.wait.until(EC.element_to_be_clickable(locator))
    element.click()

  def type_text(self, locator, text):
    element = self.wait.until(EC.visibility_of_element_located(locator))
    element.clear()
    element.send_keys(text)

  def get_text(self, locator):
    element = self.wait.until(EC.visibility_of_element_located(locator))
    return element.text

  def is_visible(self, locator):
    try:
      self.wait.until(EC.visibility_of_element_located(locator))
      return True
    except TimeoutException:
      return False
