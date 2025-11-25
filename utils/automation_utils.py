from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException, ElementClickInterceptedException
from typing import List, Optional
import time


class AutomationUtils:

    def __init__(self, driver: webdriver.Chrome, timeout: int = 60):
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout)
        self.timeout = timeout


    def login(self, email: str):
        self.driver.get("https://pw.lykkeworks.com/signin")
        
        # Enter email
        email_input = self.wait.until(
            EC.visibility_of_element_located((By.ID, "emailId"))
        )
        email_input.send_keys(email)
        
        # Click login button
        login_button = self.wait.until(
            EC.element_to_be_clickable((By.XPATH, "//button[.//p[text()='Login']]"))
        )
        login_button.click()
        
        # Generate OTP from current date (ddMMyy format)
        otp = datetime.now().strftime("%d%m%y")
        
        # Enter OTP in individual code boxes
        for i, digit in enumerate(otp):
            code_box = self.driver.find_element(By.ID, f"codeBox{i + 1}")
            code_box.send_keys(digit)
        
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
        """Get sessionId from browser storage"""
        return self.driver.execute_script(
            "return window.localStorage.getItem('sessionId') || "
            "window.sessionStorage.getItem('sessionId');"
        )
    
    def get_tenant_id(self) -> Optional[str]:
        """Get tenantId from browser storage"""
        return self.driver.execute_script(
            "return window.localStorage.getItem('tenantId') || "
            "window.sessionStorage.getItem('tenantId');"
        )
    
    # --- General Utility Methods ---
    
    def wait_and_send_keys(self, by: By, locator: str, text: str):
        """
        Wait for element to be visible and send keys
        
        Args:
            by: By locator strategy (By.ID, By.XPATH, etc.)
            locator: Locator string
            text: Text to send
        """
        element = self.wait.until(EC.visibility_of_element_located((by, locator)))
        element.send_keys(text)
    
    def wait_and_click(self, by: By, locator: str):
        """
        Wait for element to be clickable and click
        
        Args:
            by: By locator strategy
            locator: Locator string
        """
        element = self.wait.until(EC.element_to_be_clickable((by, locator)))
        element.click()
    
    def wait_for_element_presence(self, by: By, locator: str):
        try:
            self.wait.until(EC.presence_of_element_located((by, locator)))
            print("Element found: {locator}")
        except TimeoutException:
            print("Element not found within the wait time: {locator}")
    
    def wait_for_element_visibility(self, by: By, locator: str):
        """
        Wait for element to be visible
        
        Args:
            by: By locator strategy
            locator: Locator string
        """
        self.wait.until(EC.visibility_of_element_located((by, locator)))
    
    # --- Scroll Methods ---
    
    def scroll_up(self, pixels: int = 500):
        """
        Scroll up by specified pixels
        
        Args:
            pixels: Number of pixels to scroll up (positive value)
        """
        self.driver.execute_script(f"window.scrollBy(0, -{pixels});")
    
    def scroll_to_top(self):
        """Scroll to the top of the page"""
        self.driver.execute_script("window.scrollTo(0, 0);")
    
    def scroll_and_click(self, by: By, locator: str):
        """
        Scroll element into view and click
        Note: Original code had hardcoded XPath for Next button
        
        Args:
            by: By locator strategy
            locator: Locator string
        """
        element = self.driver.find_element(by, locator)
        self.driver.execute_script(
            "arguments[0].scrollIntoView(true); arguments[0].click();",
            element
        )
    
    def scroll_into_view(self, element):
        """
        Scroll element into view
        
        Args:
            element: WebElement to scroll into view
        """
        self.driver.execute_script("arguments[0].scrollIntoView(true);", element)
    
    # --- Clear and Enter Methods ---
    def clear_and_enter_text(self, by: By, locator: str, text: str):
        element = self.wait.until(EC.visibility_of_element_located((by, locator)))
        element.send_keys(Keys.COMMAND + "a")  # or Keys.COMMAND for Mac
        element.send_keys(Keys.BACKSPACE)
        element.send_keys(text)
    
    def clear_and_enter_button(self, by: By, locator: str, text: str):
        element = self.wait.until(EC.visibility_of_element_located((by, locator)))
        element.send_keys(Keys.COMMAND + "a")  # or Keys.COMMAND for Mac
        element.send_keys(Keys.BACKSPACE)
        element.send_keys(text)
        element.send_keys(Keys.ENTER)
    
    def wait_for_invisibility(self, by: By, locator: str, timeout_seconds: int):
        """
        Wait for element to become invisible
        
        Args:
            by: By locator strategy
            locator: Locator string
            timeout_seconds: Timeout in seconds
        """
        custom_wait = WebDriverWait(self.driver, timeout_seconds)
        custom_wait.until(EC.invisibility_of_element_located((by, locator)))
    
    # --- Extra Utilities ---
    
    def safe_click(self, by: By, locator: str):
        element = self.wait.until(EC.element_to_be_clickable((by, locator)))
        try:
            element.click()
        except ElementClickInterceptedException:
            # If click is intercepted, scroll into view and try JavaScript click
            self.driver.execute_script("arguments[0].scrollIntoView(true);", element)
            time.sleep(0.5)  # Brief wait for scroll
            try:
                element.click()
            except ElementClickInterceptedException:
                # Fallback to JavaScript click
                self.driver.execute_script("arguments[0].click();", element)
    
    def enter_text(self, by: By, locator: str, text: str):
        """
        Clear element and enter text
        
        Args:
            by: By locator strategy
            locator: Locator string
            text: Text to enter
        """
        element = self.wait.until(EC.visibility_of_element_located((by, locator)))
        element.clear()
        element.send_keys(text)

    def get_text(self, by: By, locator: str, timeout: Optional[int] = None) -> Optional[str]:
        """
        Retrieve the text content of an element after waiting for it to be present.
        
        Args:
            by: By locator strategy
            locator: Locator string
            timeout: Optional timeout in seconds (uses default if not provided)
            
        Returns:
            Text content of element, or None if element not found
        """
        try:
            wait = self.wait if timeout is None else WebDriverWait(self.driver, timeout)
            element = wait.until(EC.presence_of_element_located((by, locator)))
            if element is not None:
                text = element.text
                return text.strip() if text else ""
            return None
        except (TimeoutException, NoSuchElementException):
            return None
    
    def find_element_with_multiple_xpaths(self, xpaths: List[str]):
        """
        Try multiple XPaths and return first found element
        
        Args:
            xpaths: List of XPath strings to try
            
        Returns:
            WebElement if found, None otherwise
        """
        for xpath in xpaths:
            try:
                element = self.wait.until(
                    EC.presence_of_element_located((By.XPATH, xpath))
                )
                return element
            except (TimeoutException, NoSuchElementException):
                continue
        return None
    
    def find_elements(self, by: By, locator: str) -> List:
        """
        Find multiple elements
        
        Args:
            by: By locator strategy
            locator: Locator string
            
        Returns:
            List of WebElements
        """
        return self.wait.until(EC.presence_of_all_elements_located_by((by, locator)))
    
    def wait_for_page_load(self):
        """Wait for page to fully load"""
        self.wait.until(
            lambda d: d.execute_script("return document.readyState") == "complete"
        )

    #click and clear the text field
    def click_and_clear_text_field(self, by: By, locator: str):
        element = self.wait.until(EC.visibility_of_element_located((by, locator)))
        element.send_keys(Keys.COMMAND + "a")  # or Keys.COMMAND for Mac
        element.send_keys(Keys.DELETE)
# Helper function to determine platform for key modifiers
def get_command_key():
    import platform
    return Keys.COMMAND if platform.system() == "Darwin" else Keys.CONTROL