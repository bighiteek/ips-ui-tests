import allure
from playwright.sync_api import Page, expect


class DashboardPage:
    """Page Object для главной панели управления помпой (/dashboard)."""

    URL = "https://ips.alexgallax-edu.ru/dashboard"

    def __init__(self, page: Page):
        self.page = page

        # Выбор помпы
        self.pump_name_input = page.get_by_placeholder("например, student_ivanov")
        self.apply_pump_button = page.get_by_role("button", name="Применить")

        # Devpanel
        self.devpanel_glucose_input = page.get_by_label("Значение глюкозы")
        self.devpanel_send_button = page.get_by_role("button", name="Отправить")

        # Блок "Текущая глюкоза"
        self.glucose_section = page.get_by_label("Текущий уровень глюкозы")
        self.glucose_value = self.glucose_section.locator(".glucose-value")
        self.glucose_level_label = self.glucose_section.locator(".glucose-level-label")

        # Счётчик тревог в левом меню
        self.alerts_counter = page.locator("#alarms")

    @allure.step("Открыть страницу дашборда")
    def open(self) -> None:
        self.page.goto(self.URL, wait_until="networkidle")
        expect(self.pump_name_input).to_be_visible()

    @allure.step("Выбрать помпу с ID '{pump_id}'")
    def select_pump(self, pump_id: str) -> None:
        self.pump_name_input.fill(pump_id)
        expect(self.apply_pump_button).to_be_enabled()
        self.apply_pump_button.click()
        expect(self.apply_pump_button).to_be_disabled()

    @allure.step("Отправить значение глюкозы '{value}' через Devpanel")
    def send_glucose_via_devpanel(self, value: str | float) -> None:
        self.devpanel_glucose_input.fill(str(value))
        self.devpanel_send_button.click()

    @allure.step("Получить текущее значение счетчика тревог")
    def get_alerts_count(self) -> int:
        if not self.alerts_counter.is_visible():
            return 0
        text = self.alerts_counter.inner_text().strip()
        return int(text) if text.isdigit() else 0

    @allure.step("Прикрепить скриншот: {name}")
    def attach_screenshot(self, name: str) -> None:
        allure.attach(
            self.page.screenshot(full_page=True),
            name=name,
            attachment_type=allure.attachment_type.PNG,
        )