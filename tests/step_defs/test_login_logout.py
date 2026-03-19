"""Step definitions for login-logout feature."""

from pytest_bdd import scenarios, when, then
from playwright.sync_api import Page, expect

scenarios("../features/login_logout.feature")


@when("Open menu and click on Logout")
def open_menu_and_logout(page: Page):
    page.get_by_role("button", name="Open Menu").click()
    page.locator("#logout_sidebar_link").click()


@then("Validate user is logged out")
def validate_user_logged_out(page: Page):
    expect(page.locator("#login-button")).to_be_visible()
