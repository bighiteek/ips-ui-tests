from uuid import uuid4

import allure
import pytest
from playwright.sync_api import Browser, BrowserContext, Page, sync_playwright

from src.pages.dashboard_page import DashboardPage


@pytest.fixture(scope="session")
def browser() -> Browser:
    """Запуск браузера Chromium один раз на всю сессию."""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        yield browser
        browser.close()


@pytest.fixture
def context(browser: Browser) -> BrowserContext:
    """Изолированный контекст браузера для каждого теста."""
    context = browser.new_context(viewport={"width": 1440, "height": 900})
    yield context
    context.close()


@pytest.fixture
def page(context: BrowserContext, request: pytest.FixtureRequest) -> Page:
    """Новая вкладка для каждого теста + скриншот в Allure при падении."""
    page = context.new_page()
    yield page

    rep_call = getattr(request.node, "rep_call", None)
    if rep_call and rep_call.failed:
        allure.attach(
            page.screenshot(full_page=True),
            name="screenshot_on_failure",
            attachment_type=allure.attachment_type.PNG,
        )
    page.close()


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Хук для отслеживания статуса падения теста."""
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)


@pytest.fixture
def dashboard_page(page: Page) -> DashboardPage:
    """Фикстура Page Object дашборда."""
    dashboard = DashboardPage(page)
    dashboard.open()
    return dashboard


@pytest.fixture
def pump_id() -> str:
    """Случайный уникальный ID помпы для изоляции теста."""
    return f"ui-pump-{uuid4().hex[:8]}"