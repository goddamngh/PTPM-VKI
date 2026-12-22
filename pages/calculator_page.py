from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class CalculatorPage:
    """Page Object для https://www.globalsqa.com/angularJs-protractor/SimpleCalculator/"""

    URL = "https://www.globalsqa.com/angularJs-protractor/SimpleCalculator/"

    # Защищённые кортежи By (локаторы)
    _input_a = (By.CSS_SELECTOR, "input[ng-model='a']")
    _input_b = (By.CSS_SELECTOR, "input[ng-model='b']")
    _operation_select = (By.CSS_SELECTOR, "select[ng-model='operation']")
    _result = (By.CSS_SELECTOR, "b.result")

    _inc_a_btn = (By.CSS_SELECTOR, "button[ng-click='inca()']")
    _dec_a_btn = (By.CSS_SELECTOR, "button[ng-click='deca()']")
    _inc_b_btn = (By.CSS_SELECTOR, "button[ng-click='incb()']")
    _dec_b_btn = (By.CSS_SELECTOR, "button[ng-click='decb()']")

    def __init__(self, driver):
        self.driver = driver

    def open(self):
        """Открыть страницу калькулятора и дождаться загрузки."""
        self.driver.get(self.URL)
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located(self._input_a)
        )

    def enter_a(self, value):
        """Ввести значение в поле a."""
        el = self.driver.find_element(*self._input_a)
        el.clear()
        el.send_keys(str(value))

    def enter_b(self, value):
        """Ввести значение в поле b."""
        el = self.driver.find_element(*self._input_b)
        el.clear()
        el.send_keys(str(value))

    def select_operation(self, op):
        """Выбрать арифметическую операцию: '+', '-', '*', '/'."""
        select = Select(self.driver.find_element(*self._operation_select))
        select.select_by_value(op)

    def click_inc_a(self):
        self.driver.find_element(*self._inc_a_btn).click()

    def click_dec_a(self):
        self.driver.find_element(*self._dec_a_btn).click()

    def click_inc_b(self):
        self.driver.find_element(*self._inc_b_btn).click()

    def click_dec_b(self):
        self.driver.find_element(*self._dec_b_btn).click()

    def get_result_text(self):
        """Вернуть текст текущего результата (например, '2 + 3 = 5')."""
        return self.driver.find_element(*self._result).text

    def wait_for_result(self, expected_text):
        """Дождаться, пока в блоке результата появится ожидаемый текст."""
        WebDriverWait(self.driver, 10).until(
            EC.text_to_be_present_in_element(self._result, expected_text)
        )

    def get_available_operations(self):
        """Вернуть список текстов доступных операций в выпадающем списке."""
        select = Select(self.driver.find_element(*self._operation_select))
        return [option.text for option in select.options]