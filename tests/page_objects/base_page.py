"""Base page object with shared utilities."""

import logging
from playwright.sync_api import Page, Locator, expect

logger = logging.getLogger(__name__)


class BasePage:
    def __init__(self, page: Page):
        self.page = page
        self.dialog_message: str | None = None

    # --- Dialog Handling ---

    def _dialog_handler_accept(self, dialog):
        logger.info(f"Accepting dialog: {dialog.message}")
        self.dialog_message = dialog.message
        dialog.accept()

    def _dialog_handler_dismiss(self, dialog):
        logger.info(f"Dismissing dialog: {dialog.message}")
        self.dialog_message = dialog.message
        dialog.dismiss()

    def setup_dialog_handler(self, accept: bool = True):
        if accept:
            self.page.on("dialog", self._dialog_handler_accept)
        else:
            self.page.on("dialog", self._dialog_handler_dismiss)

    def remove_dialog_handler(self):
        self.page.remove_listener("dialog", self._dialog_handler_accept)
        self.page.remove_listener("dialog", self._dialog_handler_dismiss)

    # --- UI Actions ---

    def title_check(self, title: str):
        expect(self.page).to_have_title(title)

    def click_on_link(self, link_name: str):
        self.page.get_by_role("link", name=link_name).click()

    def is_element_visible(self, locator: Locator, timeout_seconds: int = 5) -> bool:
        try:
            locator.first.wait_for(state="visible", timeout=timeout_seconds * 1000)
            return locator.first.is_enabled()
        except Exception as e:
            logger.warning(f"Failed to verify element visibility: {e}")
            return False

    # --- API Capture ---

    def capture_api_responses(self, url_part: str, status: int, method: str, element: Locator) -> list:
        responses = []

        def on_response(response):
            if url_part in response.url and response.status == status and response.request.method == method:
                responses.append(response.json())

        self.page.on("response", on_response)
        element.click()
        self.page.wait_for_load_state("networkidle")
        self.page.remove_listener("response", on_response)
        return responses

    # --- JSON Utility ---

    @staticmethod
    def flatten_json(data: dict, path: str = "", result: dict | None = None) -> dict[str, str]:
        if result is None:
            result = {}
        for key, value in data.items():
            new_path = f"{path}.{key}" if path else key
            if isinstance(value, dict):
                BasePage.flatten_json(value, new_path, result)
            else:
                result[new_path] = str(value)
        return result
