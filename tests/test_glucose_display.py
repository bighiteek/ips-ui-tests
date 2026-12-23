import re

import allure
import pytest
from playwright.sync_api import expect

from src.constants import (
    DEFAULT_UI_TIMEOUT_MS,
    HIGH_CRITICAL_LOWER_BOUNDARY,
    HIGH_NOTIFICATION_LOWER_BOUNDARY,
    INVALID_GLUCOSE_EMPTY,
    INVALID_GLUCOSE_LETTERS,
    INVALID_GLUCOSE_NEGATIVE,
    LOW_CRITICAL_UPPER_BOUNDARY,
    LOW_NOTIFICATION_UPPER_BOUNDARY,
    MAX_ALLOWED_GLUCOSE,
    MIN_ALLOWED_GLUCOSE,
    NO_CHANGE_WAIT_MS,
    NORMAL_GLUCOSE,
    NORMAL_LOWER_BOUNDARY,
    NORMAL_UPPER_BOUNDARY,
    GlucoseLabel,
)
from src.pages.dashboard_page import DashboardPage


@allure.epic("UI симулятора инфузионной помпы")
@allure.feature("Дашборд: отображение текущей глюкозы")
class TestGlucoseDisplay:

    @allure.story("Позитивные сценарии и граничные значения")
    @allure.title("Глюкоза {glucose_value} отображается со статусом '{expected_label.value}'")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize(
        "glucose_value, expected_label",
        [
            pytest.param(MIN_ALLOWED_GLUCOSE, GlucoseLabel.LOW, id="min_allowed_critical_low"),
            pytest.param(LOW_CRITICAL_UPPER_BOUNDARY, GlucoseLabel.LOW, id="low_critical_upper_boundary"),
            pytest.param(LOW_NOTIFICATION_UPPER_BOUNDARY, GlucoseLabel.LOW, id="low_notification_upper_boundary"),
            pytest.param(NORMAL_LOWER_BOUNDARY, GlucoseLabel.NORMAL, id="normal_lower_boundary"),
            pytest.param(NORMAL_GLUCOSE, GlucoseLabel.NORMAL, id="mid_normal_range"),
            pytest.param(NORMAL_UPPER_BOUNDARY, GlucoseLabel.NORMAL, id="normal_upper_boundary"),
            pytest.param(HIGH_NOTIFICATION_LOWER_BOUNDARY, GlucoseLabel.HIGH, id="high_notification_lower_boundary"),
            pytest.param(HIGH_CRITICAL_LOWER_BOUNDARY, GlucoseLabel.HIGH, id="high_critical_lower_boundary"),
            pytest.param(MAX_ALLOWED_GLUCOSE, GlucoseLabel.HIGH, id="max_allowed_critical_high"),
        ],
    )
    def test_glucose_value_and_label(
        self,
        dashboard_page: DashboardPage,
        pump_id: str,
        glucose_value: float,
        expected_label: GlucoseLabel,
    ):
        expected_text = f"{glucose_value:.1f}"

        dashboard_page.select_pump(pump_id)
        dashboard_page.send_glucose_via_devpanel(glucose_value)

        with allure.step(f"Проверить, что текущая глюкоза стала {expected_text}"):
            expect(dashboard_page.glucose_value).to_have_text(expected_text, timeout=DEFAULT_UI_TIMEOUT_MS)

        with allure.step(f"Проверить, что подпись уровня соответствует '{expected_label.value}'"):
            expect(dashboard_page.glucose_level_label).to_have_text(
                re.compile(rf"^{expected_label.value}$", re.IGNORECASE),
                timeout=DEFAULT_UI_TIMEOUT_MS,
            )

        dashboard_page.attach_screenshot(f"glucose_{expected_text}_{expected_label.value}")

    @allure.story("Негативные сценарии")
    @allure.title("Отправка невалидного значения '{invalid_value}' не меняет текущую глюкозу")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.parametrize(
        "invalid_value",
        [
            pytest.param(INVALID_GLUCOSE_LETTERS, id="non_numeric_letters"),
            pytest.param(INVALID_GLUCOSE_EMPTY, id="empty_input"),
            pytest.param(INVALID_GLUCOSE_NEGATIVE, id="negative_value"),
        ],
    )
    def test_invalid_glucose_does_not_update_display(
        self,
        dashboard_page: DashboardPage,
        pump_id: str,
        invalid_value: str,
    ):
        expected_initial_text = f"{NORMAL_GLUCOSE:.1f}"

        dashboard_page.select_pump(pump_id)
        dashboard_page.send_glucose_via_devpanel(NORMAL_GLUCOSE)
        expect(dashboard_page.glucose_value).to_have_text(expected_initial_text, timeout=DEFAULT_UI_TIMEOUT_MS)

        dashboard_page.send_glucose_via_devpanel(invalid_value)
        dashboard_page.page.wait_for_timeout(NO_CHANGE_WAIT_MS)

        actual_value = dashboard_page.glucose_value.inner_text().strip()
        assert actual_value == expected_initial_text, (
            f"После отправки невалидного значения '{invalid_value}' глюкоза не должна меняться, "
            f"ожидалось '{expected_initial_text}', получено '{actual_value}'"
        )