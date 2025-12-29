import os
from datetime import datetime
from selenium.webdriver.common.by import By
from utils.automation_utils import AutomationUtils
from utils.xpath_utils import XPathUtils


"""def take_screenshot(driver, name):
    if not os.path.exists("screenshots"):
        os.makedirs("screenshots")

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
file_path = f"screenshots/{name}_{timestamp}.png"
driver.save_screenshot(file_path)"""


def run_email_field_validations(driver, delay=0.7):
    utils = AutomationUtils(driver)
    print(f"Delay: {delay}")

    EMPTY_ERROR = "Email is required"
    INVALID_ERROR = "User with email {INVALID_EMAIL} not found"
    INVALID_EMAIL = "adminnn@gmail.com"

    try:
        # -------- Case 1: Empty email --------
        utils.click_and_clear_text_field(By.XPATH, XPathUtils.get("emailId"))
        utils.wait_and_click(XPathUtils.get("loginbutton"))

        actual_error = utils.get_text(By.XPATH, XPathUtils.get("emptyemailerror"))
        if actual_error == EMPTY_ERROR:
            print(f"Empty email error: {actual_error}")
        else:
            print(f"Empty email error: {actual_error} is not expected")


        # -------- Case 2: Invalid email --------
        utils.click_and_clear_text_field(By.XPATH, XPathUtils.get("emailId"))
        utils.wait_and_send_keys(XPathUtils.get("emailId"), INVALID_EMAIL)
        utils.wait_and_click(XPathUtils.get("loginbutton"))

        actual_error = utils.get_text(By.XPATH, XPathUtils.get("invalidemailerror"))
        if actual_error == INVALID_ERROR.format(INVALID_EMAIL=INVALID_EMAIL):
            print(f"Invalid email error: {actual_error}")
        else:
            print(f"Invalid email error: {actual_error}")    

        #clear the email field
        utils.click_and_clear_text_field(By.XPATH, XPathUtils.get("emailId"),delay=delay)

    except Exception as e:
        print(f"Error: {e}")
        yield
    # Browser will NOT close automatically anymore
    print("\nEmail validation completed. Browser will remain open.\n")
        #take_screenshot(driver, "email_validation_failed")
