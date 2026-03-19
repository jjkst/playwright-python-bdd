"""Step definitions for saucedemo feature."""

from pytest_bdd import scenarios, when, then, parsers
from playwright.sync_api import Page, expect

scenarios("../features/saucedemo.feature")


@then("Validate all products exist")
def validate_all_products_exist(page: Page, datatable):
    products = [row[0] for row in datatable[1:]]  # Skip header row
    for product in products:
        expect(page.locator(".inventory_item_name", has_text=product)).to_be_visible()


@when("Add products to cart")
def add_products_to_cart(page: Page, datatable):
    products = [row[0] for row in datatable[1:]]
    for product in products:
        item = page.locator(".inventory_item", has=page.locator(".inventory_item_name", has_text=product))
        item.locator("button", has_text="Add to cart").click()


@when("Go to Cart")
def go_to_cart(page: Page):
    page.locator(".shopping_cart_link").click()


@then("Validate products in cart")
def validate_products_in_cart(page: Page, datatable):
    products = [row[0] for row in datatable[1:]]
    for product in products:
        expect(
            page.locator(".cart_item", has=page.locator(".inventory_item_name", has_text=product))
        ).to_be_visible()


@when("Click on checkout")
def click_on_checkout(page: Page):
    page.click("#checkout")


@when("Checkout")
def checkout(page: Page, datatable):
    data = datatable[1]  # First data row (skip header)
    page.fill("#first-name", data[0])
    page.fill("#last-name", data[1])
    page.fill("#postal-code", data[2])
    page.click("#continue")


@then("Validate products in checkout")
def validate_products_in_checkout(page: Page, datatable):
    products = [row[0] for row in datatable[1:]]
    for product in products:
        expect(
            page.locator(".cart_item", has=page.locator(".inventory_item_name", has_text=product))
        ).to_be_visible()


@then("Complete order")
def complete_order(page: Page):
    page.click("#finish")


@then("Validate order is complete")
def validate_order_is_complete(page: Page):
    expect(page.locator(".complete-header")).to_have_text("Thank you for your order!")


@when("Remove product from cart")
def remove_product_from_cart(page: Page, datatable):
    products = [row[0] for row in datatable[1:]]
    for product in products:
        item = page.locator(".cart_item", has=page.locator(".inventory_item_name", has_text=product))
        item.locator("button", has_text="Remove").click()


@then(parsers.parse('Validate product "{product_name}" is removed from checkout'))
def validate_product_removed_from_checkout(page: Page, product_name: str):
    expect(
        page.locator(".cart_item", has=page.locator(".inventory_item_name", has_text=product_name))
    ).not_to_be_visible()
