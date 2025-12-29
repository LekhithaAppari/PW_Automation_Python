from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException, ElementClickInterceptedException, NoSuchWindowException
from typing import List, Optional
from utils.config_reader import ConfigReader
import time


class AutomationUtils:

    def __init__(self, driver: webdriver.Chrome, timeout: int = 60):
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout)
        self.timeout = timeout


    def login(self, email: str):
        self.driver.get(ConfigReader.get_property("url"))
        # Enter email
        email_input = self.wait.until(EC.visibility_of_element_located((By.ID, "emailId")))
        email_input.send_keys(email)
        
        # Wait for session storage to be set
        self._wait_for_storage_keys()
    
    def _wait_for_storage_keys(self):
        """Wait for sessionId to be available in storage"""
        self.wait.until(
            lambda d: d.execute_script(
                "return window.localStorage.getItem('sessionId') || "
                "window.sessionStorage.getItem('sessionId');"
            ) is not None
        )
    
    def get_session_id(self) -> Optional[str]:
        return self.driver.execute_script(
            "return window.localStorage.getItem('sessionId') || "
            "window.sessionStorage.getItem('sessionId');"
        )
    
    def get_tenant_id(self) -> Optional[str]:
        return self.driver.execute_script(
            "return window.localStorage.getItem('tenantId') || "
            "window.sessionStorage.getItem('tenantId');"
        )
    
    # --- General Utility Methods ---
    #waits and sends keys to the element without clicking
    def wait_and_send_keys(self, locator: str, text: str):
        element = self.wait.until(EC.visibility_of_element_located((By.XPATH, locator)))
        element.click()
        element.send_keys(text)
    
    #sends keyboard keys to an element by locator
    def send_keys_to_element(self, locator: str, keys):
        element = self.wait.until(EC.visibility_of_element_located((By.XPATH, locator)))
        # Wait for element to be interactable
        element = self.wait.until(EC.element_to_be_clickable((By.XPATH, locator)))
        element.send_keys(keys)
    
    def send_keys(self, by: By, locator: str, keys):
        """
        Sends keyboard keys to an element by locator strategy and locator.
        Waits for the element to be visible and interactable.
        
        Args:
            by: The locator strategy (By.XPATH, By.ID, etc.)
            locator: The locator string
            keys: The keys to send (e.g., Keys.ENTER, Keys.TAB, or text string)
        """
        element = self.wait.until(EC.visibility_of_element_located((by, locator)))
        # Wait for element to be interactable
        element = self.wait.until(EC.element_to_be_clickable((by, locator)))
        element.send_keys(keys)

    #waits and clicks the element
    def wait_and_click(self, locator: str):
        element = self.wait.until(EC.element_to_be_clickable((By.XPATH, locator)))
        element.click()
    
    #waits for the element to be present and prints the element found or not found
    def wait_for_element_presence(self, by: By, locator: str):
        try:
            self.wait.until(EC.presence_of_element_located((By.XPATH, locator)))
            print("Element found: {locator}")
        except TimeoutException:
            print("Element not found within the wait time: {locator}")
    
    #checks if element is present without waiting for full timeout
    def is_element_present(self, by: By, locator: str, timeout: int = 2) -> bool:
        """
        Check if an element is present on the page quickly
        
        Args:
            by: Locator strategy (By.XPATH, By.ID, etc.)
            locator: The locator string
            timeout: Maximum time to wait in seconds (default: 2)
        
        Returns:
            True if element is present, False otherwise
        """
        try:
            short_wait = WebDriverWait(self.driver, timeout)
            short_wait.until(EC.presence_of_element_located((by, locator)))
            return True
        except (TimeoutException, NoSuchElementException):
            return False
    
    #waits for the element to be visible without printing the element found or not found
    def wait_for_element_visibility_and_click(self, by: By, locator: str):
        element = self.wait.until(EC.visibility_of_element_located((By.XPATH, locator)))
        element.click()
    

    # --- Scroll Methods ---
    #scrolls up by the specified pixels
    def scroll_up(self, pixels: int = 500):
        self.driver.execute_script(f"window.scrollBy(0, -{pixels});")
    
    #scrolls to the top of the page
    def scroll_to_top(self):
        """Scroll to the top of the page"""
        self.driver.execute_script("window.scrollTo(0, 0);")
    
    #scrolls the element into view and clicks 
    def scroll_and_click(self, locator: str):
        element = self.driver.find_element(By.XPATH, locator)
        self.driver.execute_script("arguments[0].scrollIntoView(true); arguments[0].click();", element)
        element.click()
    
    #scrolls the element into view
    def scroll_into_view(self, by: By, locator: str):
        element = self.driver.find_element(by, locator)
        self.driver.execute_script("arguments[0].scrollIntoView(true);", element)
    
    #scrolls to the element (alias for scroll_into_view)
    def scroll_to_element(self, by: By, locator: str):
        element = self.wait.until(EC.presence_of_element_located((by, locator)))
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
    
    # --- Clear and Enter Methods ---
    #clears the text field and enters the text
    def clear_and_enter_text(self, by: By, locator: str, text: str):
        element = self.wait.until(EC.visibility_of_element_located((By.XPATH, locator)))
        element.send_keys(Keys.COMMAND + "a")  # or Keys.COMMAND for Mac
        element.send_keys(Keys.DELETE)
        element.send_keys(text)
    
    #clears the text field and enters the text and clicks the button
    def clear_and_enter_button(self, by: By, locator: str, text: str):
        element = self.wait.until(EC.visibility_of_element_located((By.XPATH, locator)))
        element.click()
        element.send_keys(Keys.COMMAND + "a")  # or Keys.COMMAND for Mac
        element.send_keys(Keys.DELETE)
        element.send_keys(text)
        element.send_keys(Keys.ENTER)
    
    #waits for the element to become invisible
    def wait_for_invisibility(self, by: By, locator: str, timeout_seconds: int):
        custom_wait = WebDriverWait(self.driver, timeout_seconds)
        custom_wait.until(EC.invisibility_of_element_located((By.XPATH, locator)))
    
    # --- Extra Utilities ---
    #waits for the element to be clickable and clicks the element
    def safe_click(self, by: By, locator: str):
        try:
            # Check if window is still open
            try:
                _ = self.driver.current_url
            except Exception as window_error:
                if "no such window" in str(window_error).lower() or "target window already closed" in str(window_error).lower():
                    raise Exception(f"Browser window closed. Cannot click element {locator}")
            
            element = self.wait.until(EC.presence_of_element_located((By.XPATH, locator)))
            # Scroll into view - center
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
            # Wait again until fully clickable
            element = self.wait.until(EC.element_to_be_clickable((By.XPATH, locator)))
            try:
                element.click()
            except ElementClickInterceptedException:
                # Fallback to JS click if something blocks it
                self.driver.execute_script("arguments[0].click();", element)
            time.sleep(0.5)
        except TimeoutException as e:
            raise TimeoutException(f"Element not found or not clickable: {locator}. Error: {str(e)}")
        except NoSuchWindowException as e:
            raise Exception(f"Browser window closed. Cannot click element {locator}")
        except Exception as e:
            error_msg = str(e).lower()
            # Check if it's a window closed error
            if "no such window" in error_msg or "target window already closed" in error_msg:
                raise Exception(f"Browser window closed. Cannot click element {locator}")
            # Re-raise with more context
            raise Exception(f"Error clicking element {locator}: {str(e)}")



    #clears the text field and enters the text
    def enter_text(self, by: By, locator: str, text: str):
        element = self.wait.until(EC.visibility_of_element_located((By.XPATH, locator)))
        element.send_keys(text)

    #gets the text of the element
    def get_text(self, by: By, locator: str, timeout: Optional[int] = None) -> Optional[str]:
        try:
            wait = self.wait if timeout is None else WebDriverWait(self.driver, timeout)
            element = wait.until(EC.presence_of_element_located((By.XPATH, locator)))
            if element is not None:
                text = element.text
                return text.strip() if text else ""
            return None
        except (TimeoutException, NoSuchElementException):
            return None
    
    #gets the value from an input field
    def get_input_value(self, by: By, locator: str, timeout: Optional[int] = None) -> Optional[str]:
        """
        Get the value from an input field (uses get_attribute('value'))
        
        Args:
            by: Locator strategy (By.XPATH, By.ID, etc.)
            locator: The locator string
            timeout: Maximum time to wait in seconds (default: None, uses default wait)
        
        Returns:
            The input field value as string, or None if not found
        """
        try:
            wait = self.wait if timeout is None else WebDriverWait(self.driver, timeout)
            element = wait.until(EC.presence_of_element_located((by, locator)))
            if element is not None:
                # Try getting value attribute first (for inputs)
                value = element.get_attribute('value')
                if value:
                    return value.strip()
                # If no value attribute, try text content (for divs)
                text = element.text
                if text:
                    return text.strip()
                # Try textContent attribute
                text_content = element.get_attribute('textContent')
                if text_content:
                    return text_content.strip()
                return ""
            return None
        except (TimeoutException, NoSuchElementException):
            return None

    #finds the element with the multiple xpaths
    def find_element_with_multiple_xpaths(self, xpaths: List[str]):
        for xpath in xpaths:
            try:
                element = self.wait.until(EC.presence_of_element_located((By.XPATH, xpath)))
                return element
            except (TimeoutException, NoSuchElementException):
                continue
        return None

    #finds the elements with the locator
    def find_elements(self, by: By, locator: str) -> List:
        return self.wait.until(EC.presence_of_all_elements_located_by((By.XPATH, locator)))
    
    #waits for the page to load
    def wait_for_page_load(self):
        self.wait.until(lambda d: d.execute_script("return document.readyState") == "complete")

    #clicks and clears the text field
    def click_and_clear_text_field(self, by: By, locator: str, delay: float = 0.0):
        element = self.wait.until(EC.visibility_of_element_located((by, locator)))
        element.click()
        element.send_keys(self.get_command_key() + "a")
        element.send_keys(Keys.DELETE)
        if delay > 0:
            time.sleep(delay)

    # gets the command key for the platform
    def get_command_key(self):
        import platform
        return Keys.COMMAND if platform.system() == "Darwin" else Keys.CONTROL