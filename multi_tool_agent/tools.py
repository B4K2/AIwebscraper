import json
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

class BrowserAgent:
    """
    Manages a persistent Selenium browser session and provides a set of
    general-purpose tools for an LLM to perform interactive browsing tasks.
    """
    def __init__(self):
        chrome_options = Options()
        user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        chrome_options.add_argument(f'user-agent={user_agent}')
        # chrome_options.add_argument('--headless') # Run in headless mode
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        self.driver = webdriver.Chrome(options=chrome_options)
        self.interactive_elements = {}
        print("--- BrowserAgent Initialized (Headless) ---")

    def navigate_to_url(self, url: str) -> str:
        """Navigates the browser to the specified URL."""
        print(f"--- Navigating to {url} ---")
        try:
            self.driver.get(url)
            return f"Successfully navigated to {url}."
        except Exception as e:
            return f"Error navigating to {url}: {e}"

    # --- THIS METHOD IS NOW CORRECTED ---
    def scan_page_smart(self) -> str:
        """
        Scans the current view. If a modal/popup is present, it scans only the popup.
        Otherwise, it scans the entire page. Returns a JSON object with the context,
        a text summary, and a list of interactive elements with IDs.
        """
        print("--- Performing smart scan ---")
        self.interactive_elements.clear()
        scan_context = self.driver
        scan_mode = "main_page"
        try:
            modal_xpath = "//div[contains(@class, 'modal-dialog') or @role='dialog']"
            modal_element = WebDriverWait(self.driver, 2).until(
                EC.visibility_of_element_located((By.XPATH, modal_xpath))
            )
            scan_context = modal_element
            scan_mode = "popup"
            print("--- Popup detected. Scanning inside the popup. ---")
        except TimeoutException:
            print("--- No popup detected. Scanning the main page. ---")
            pass

        try:
            element_id_counter = 1
            # Find elements within the current context (page or popup)
            elements_found = scan_context.find_elements(By.XPATH, ".//a | .//button | .//input | .//textarea")
            labeled_elements = []
            for element in elements_found:
                if element.is_displayed() and element.is_enabled():
                    text = element.text.strip() or element.get_attribute('value') or element.get_attribute('aria-label') or "No Text"
                    self.interactive_elements[element_id_counter] = element
                    labeled_elements.append({"id": element_id_counter, "text": text[:100]})
                    element_id_counter += 1

            # --- FIX IS HERE ---
            # If we are scanning the main page, we need to find the body element first
            # before we can get the text. If we're in a popup, scan_context is already
            # an element, so we can get its text directly.
            if scan_mode == "main_page":
                summary = self.driver.find_element(By.TAG_NAME, 'body').text
            else: # scan_mode == "popup"
                summary = scan_context.text

            return json.dumps({
                "scan_mode": scan_mode,
                "summary": summary,
                "interactive_elements": labeled_elements
            }, ensure_ascii=False)
        except Exception as e:
            # Provide a more specific error message for easier debugging
            return f"Error during smart scan: {e}"

    def click_element(self, element_id: int) -> str:
        """Clicks an interactive element identified by its ID from the last scan."""
        print(f"--- Attempting to click element with ID: {element_id} ---")
        if element_id not in self.interactive_elements:
            return f"Error: Element ID {element_id} not found. Please scan the page again."
        try:
            self.interactive_elements[element_id].click()
            WebDriverWait(self.driver, 5).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            return f"Successfully clicked element {element_id}. The page has likely changed. You should scan the page again to see the result."
        except Exception as e:
            return f"Error clicking element ID {element_id}: {e}"

    def type_into_element(self, element_id: int, text: str) -> str:
        """Types the given text into an input element identified by its ID."""
        print(f"--- Attempting to type into element ID: {element_id} ---")
        if element_id not in self.interactive_elements:
            return f"Error: Element ID {element_id} not found. Please scan the page again."
        try:
            element = self.interactive_elements[element_id]
            element.clear()
            element.send_keys(text)
            return f"Successfully typed '{text}' into element {element_id}."
        except Exception as e:
            return f"Error typing into element ID {element_id}: {e}"

    def get_full_text(self) -> str:
        """Returns all the visible text from the current page."""
        print("--- Extracting full text from current page ---")
        try:
            return self.driver.find_element(By.TAG_NAME, 'body').text
        except Exception as e:
            return f"Error extracting full text: {e}"

    def close(self):
        """Closes the browser session."""
        print("--- Closing BrowserAgent ---")
        self.driver.quit()