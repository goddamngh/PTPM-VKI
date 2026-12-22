import unittest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

from pages.calculator_page import CalculatorPage


class TestCalculator(unittest.TestCase):
    def setUp(self):
        # Запускаем браузер перед каждым тестом
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service)

        """Selenium запускает процесс chromedriver (тот файл, путь к которому в service).

            chromedriver поднимает HTTP-сервер на localhost на случайном порту.

            Selenium создаёт сессию: POST /session → получает sessionId.

            chromedriver запускает Chrome с флагами автоматизации.

            Selenium сохраняет объект-клиент в self.driver — через него ты шлёшь команды."""

        self.page = CalculatorPage(self.driver)
        self.page.open()

    def tearDown(self):
        # Закрываем браузер после каждого теста
        self.driver.quit()

    # ---------- Арифметические операции ----------

    def test_addition(self):
        self.page.enter_a(2)
        self.page.enter_b(3)
        self.page.select_operation("+")
        self.page.wait_for_result("2 + 3 = 5")

    def test_subtraction(self):
        self.page.enter_a(10)
        self.page.enter_b(4)
        self.page.select_operation("-")
        self.page.wait_for_result("10 - 4 = 6")

    def test_multiplication(self):
        self.page.enter_a(6)
        self.page.enter_b(7)
        self.page.select_operation("*")
        self.page.wait_for_result("6 * 7 = 42")

    def test_division(self):
        self.page.enter_a(15)
        self.page.enter_b(3)
        self.page.select_operation("/")
        self.page.wait_for_result("15 / 3 = 5")

    # ---------- Граничные случаи и деление на ноль ----------

    def test_division_by_zero(self):
        self.page.enter_a(5)
        self.page.enter_b(0)
        self.page.select_operation("/")
        # В JavaScript деление на 0 даёт null
        self.page.wait_for_result("5 / 0 = null")

    def test_zero_plus_zero(self):
        self.page.enter_a(0)
        self.page.enter_b(0)
        self.page.select_operation("+")
        self.page.wait_for_result("0 + 0 = 0")

    def test_negative_numbers(self):
        self.page.enter_a(-5)
        self.page.enter_b(3)
        self.page.select_operation("+")
        self.page.wait_for_result("-5 + 3 = -2")

    # ---------- Кнопки +1 / -1 ----------

    def test_inc_a_button(self):
        self.page.enter_a(0)
        self.page.enter_b(0)
        self.page.select_operation("+")
        self.page.click_inc_a()
        self.page.wait_for_result("1 + 0 = 1")

    def test_dec_b_button(self):
        self.page.enter_a(1)
        self.page.enter_b(1)
        self.page.select_operation("+")
        self.page.click_dec_b()
        self.page.wait_for_result("1 + 0 = 1")

    # ---------- Проверка отсутствия операции '**' ----------

    def test_power_operation_is_not_available(self):
        """В этом калькуляторе нет возведения в степень."""
        operations = self.page.get_available_operations()
        self.assertNotIn("**", operations)