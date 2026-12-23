import allure
import pytest
from playwright.sync_api import expect

from src.constants import (
    DEFAULT_UI_TIMEOUT_MS,
    HIGH_NOTIFICATION_LOWER_BOUNDARY,
    LOW_NOTIFICATION_UPPER_BOUNDARY,
    MAX_ALLOWED_GLUCOSE,
    MIN_ALLOWED_GLUCOSE,
    NORMAL_GLUCOSE,
    NORMAL_LOWER_BOUNDARY,
    NORMAL_UPPER_BOUNDARY,
)
from src.pages.dashboard_page import DashboardPage


@allure.epic("UI симулятора инфузионной помпы")
@allure.feature("Дашборд: счетчик тревог")
class TestAlertsCounter:

    @allure.story("Увеличение счетчика при выходе за норму")
    @allure.title("При глюкозе {glucose_value} счетчик 'Тревоги' увеличивается на 1")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize(
        "glucose_value",
        [
            pytest.param(MIN_ALLOWED_GLUCOSE, id="min_allowed_critical_low"),
            pytest.param(LOW_NOTIFICATION_UPPER_BOUNDARY, id="low_notification_upper_boundary"),
            pytest.param(HIGH_NOTIFICATION_LOWER_BOUNDARY, id="high_notification_lower_boundary"),
            pytest.param(MAX_ALLOWED_GLUCOSE, id="max_allowed_critical_high"),
        ],
    )
    def test_alerts_counter_increments_on_abnormal_glucose(
        self,
        dashboard_page: DashboardPage,
        pump_id: str,
        glucose_value: float,
    ):
        dashboard_page.select_pump(pump_id)
        count_before = dashboard_page.get_alerts_count()

        dashboard_page.send_glucose_via_devpanel(glucose_value)

        expected_count = count_before + 1
        with allure.step(f"Проверить, что счетчик тревог стал равен {expected_count}"):
            expect(dashboard_page.alerts_counter).to_have_text(
                str(expected_count), timeout=DEFAULT_UI_TIMEOUT_MS
            )

        dashboard_page.attach_screenshot(f"alerts_after_{glucose_value:.1f}")

    @allure.story("Отсутствие тревоги при нормальной глюкозе")
    @allure.title("При нормальной глюкозе {normal_glucose} счетчик 'Тревоги' не увеличивается")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.parametrize(
        "normal_glucose",
        [
            pytest.param(NORMAL_LOWER_BOUNDARY, id="normal_lower_boundary"),
            pytest.param(NORMAL_GLUCOSE, id="mid_normal_range"),
            pytest.param(NORMAL_UPPER_BOUNDARY, id="normal_upper_boundary"),
        ],
    )
    def test_alerts_counter_does_not_increment_on_normal_glucose(
        self,
        dashboard_page: DashboardPage,
        pump_id: str,
        normal_glucose: float,
    ):
        dashboard_page.select_pump(pump_id)
        count_before = dashboard_page.get_alerts_count()

        dashboard_page.send_glucose_via_devpanel(normal_glucose)
        expect(dashboard_page.glucose_value).to_have_text(
            f"{normal_glucose:.1f}", timeout=DEFAULT_UI_TIMEOUT_MS
        )

        count_after = dashboard_page.get_alerts_count()
        assert count_after == count_before, (
            f"При нормальной глюкозе {normal_glucose} счетчик тревог не должен расти: "
            f"было {count_before}, стало {count_after}"
        )