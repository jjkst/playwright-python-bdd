"""Shared step definitions used across multiple feature files."""

import os
import re
from pytest_bdd import given
from playwright.sync_api import Page, expect


@given("Login to the application")
def login_to_application(page: Page):
    page.goto("/")
    users = os.getenv("USERS", "standard_user").split(",")
    page.fill("#user-name", users[0])
    page.fill("#password", os.getenv("PASSWORD", "secret_sauce"))
    page.click("#login-button")
    expect(page).to_have_url(re.compile(r".*inventory.*"))
