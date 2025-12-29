import sys
import os
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from utils.config_reader import ConfigReader
from utils.automation_utils import AutomationUtils
from utils.xpath_utils import XPathUtils
from utils.excel_reader import ExcelReader


# ---------------------------------------------------
# Load XPath Config
# ---------------------------------------------------
XPathUtils.load_xpaths(ConfigReader.get_property("frappe_xpath_config_path"))


# ---------------------------------------------------
# Helper Functions
# ---------------------------------------------------


def apply_email_filter(utils, email):
    if utils.is_element_present(By.XPATH, XPathUtils.get("filtercrossmark"), timeout=3):
        utils.safe_click(By.XPATH, XPathUtils.get("filtercrossmark"))
        time.sleep(2)
    # Click Filter button
    utils.safe_click(By.XPATH, XPathUtils.get("filterbtn"))
    time.sleep(1)

    # Enter email in filter input
    utils.wait_and_send_keys(XPathUtils.get("filterinput"), email)
    time.sleep(3)
    utils.send_keys(By.XPATH, XPathUtils.get("filterinput"), Keys.ENTER)
    utils.send_keys(By.XPATH, XPathUtils.get("filterinput"), Keys.ENTER)
    time.sleep(3)
    if utils.is_element_present(By.XPATH, XPathUtils.get("usernameselected"), timeout=5):
        print("User found, clicking")
        utils.safe_click(By.XPATH, XPathUtils.get("usernameselected"))
        return True
    if not utils.is_element_present(By.XPATH, XPathUtils.get("usernameselected"), timeout=5):
        print("User not found, skipping")
        return False

def generate_api_keys(utils):
    # Check if window is still open
    try:
        _ = utils.driver.current_url
    except Exception as e:
        if "no such window" in str(e).lower() or "target window already closed" in str(e).lower():
            raise Exception("Browser window closed. Cannot generate API keys.")
    
    utils.safe_click(By.XPATH, XPathUtils.get("settings"))
    time.sleep(1)
    utils.safe_click(By.XPATH, XPathUtils.get("apisettings"))
    time.sleep(1)
    utils.safe_click(By.XPATH, XPathUtils.get("generateapikey"))
    time.sleep(3)

    # Wait for modal to appear and values to be populated
    print("Waiting for API keys to be generated...")
    max_wait_attempts = 10
    values_loaded = False
    
    for attempt in range(max_wait_attempts):
        try:
            # Wait for modal to be visible
            utils.wait_for_element_presence(By.XPATH, "//div[contains(@class,'modal')]//*[contains(text(),'API Key')]", timeout=2)
            
            # Try to find and check if values are populated
            try:
                # Find API Key input/div
                api_key_label = utils.driver.find_element(By.XPATH, "//label[contains(text(),'API Key')] | //*[contains(text(),'API Key') and (self::label or self::span)]")
                control_div = api_key_label.find_element(By.XPATH, "./ancestor::div[contains(@class,'frappe-control')]")
                
                # Check if value exists
                try:
                    input_elem = control_div.find_element(By.XPATH, ".//input[@type='text' or not(@type)]")
                    val = input_elem.get_attribute('value')
                    if val and len(val) >= 8:  # API keys are usually 8+ characters
                        values_loaded = True
                        break
                except:
                    # Try control-value div
                    try:
                        value_div = control_div.find_element(By.XPATH, ".//div[contains(@class,'control-value')]")
                        val = value_div.text.strip() or value_div.get_attribute('textContent') or value_div.get_attribute('innerText')
                        if val and len(val) >= 8:
                            values_loaded = True
                            break
                    except:
                        pass
            except:
                pass
            
            time.sleep(0.5)  # Wait a bit before next attempt
        except:
            time.sleep(0.5)
    
    if not values_loaded:
        print("Warning: API keys may not be fully loaded, but continuing extraction...")
    else:
        print("API keys detected in modal, extracting...")

    api_key = None
    api_secret = None

    # Method 1: Find by label text and get adjacent input value (MOST RELIABLE)
    # Try extraction multiple times with small delays
    for extraction_attempt in range(3):
        try:
            # Find label containing "API Key" and get the input in the same control
            api_key_label = utils.driver.find_element(By.XPATH, "//label[contains(text(),'API Key')] | //*[contains(text(),'API Key') and (self::label or self::span)]")
            # Get the parent frappe-control div
            control_div = api_key_label.find_element(By.XPATH, "./ancestor::div[contains(@class,'frappe-control')]")
            # Find input or div with value in this control
            try:
                input_elem = control_div.find_element(By.XPATH, ".//input[@type='text' or not(@type)]")
                api_key = input_elem.get_attribute('value')
                if not api_key or len(api_key) < 8:
                    # Try textContent for divs
                    api_key = utils.driver.execute_script("return arguments[0].textContent || arguments[0].innerText;", input_elem)
            except:
                # Try control-value div
                try:
                    value_div = control_div.find_element(By.XPATH, ".//div[contains(@class,'control-value')]")
                    api_key = value_div.text.strip() or value_div.get_attribute('textContent') or value_div.get_attribute('innerText')
                except:
                    pass
            
            if api_key:
                api_key = api_key.strip()
                if len(api_key) >= 8:  # Valid API key length
                    break  # Success, exit retry loop
        except Exception as e:
            if extraction_attempt == 2:  # Last attempt
                print(f"Method 1 (API Key label-based) failed after 3 attempts: {e}")
            time.sleep(0.3)  # Small delay before retry

    # Try extraction multiple times with small delays
    for extraction_attempt in range(3):
        try:
            # Find label containing "API Secret" and get the input in the same control
            api_secret_label = utils.driver.find_element(By.XPATH, "//label[contains(text(),'API Secret')] | //*[contains(text(),'API Secret') and (self::label or self::span)]")
            # Get the parent frappe-control div
            control_div = api_secret_label.find_element(By.XPATH, "./ancestor::div[contains(@class,'frappe-control')]")
            # Find input or div with value in this control
            try:
                input_elem = control_div.find_element(By.XPATH, ".//input[@type='text' or not(@type)]")
                api_secret = input_elem.get_attribute('value')
                if not api_secret or len(api_secret) < 8:
                    # Try textContent for divs
                    api_secret = utils.driver.execute_script("return arguments[0].textContent || arguments[0].innerText;", input_elem)
            except:
                # Try control-value div
                try:
                    value_div = control_div.find_element(By.XPATH, ".//div[contains(@class,'control-value')]")
                    api_secret = value_div.text.strip() or value_div.get_attribute('textContent') or value_div.get_attribute('innerText')
                except:
                    pass
            
            if api_secret:
                api_secret = api_secret.strip()
                if len(api_secret) >= 8:  # Valid API secret length
                    break  # Success, exit retry loop
        except Exception as e:
            if extraction_attempt == 2:  # Last attempt
                print(f"Method 1 (API Secret label-based) failed after 3 attempts: {e}")
            time.sleep(0.3)  # Small delay before retry

    # Method 2: Try configured XPaths
    if not api_key or not api_secret:
        try:
            if not api_key:
                api_key = utils.get_input_value(By.XPATH, XPathUtils.get("apikeyinput"))
            if not api_secret:
                api_secret = utils.get_input_value(By.XPATH, XPathUtils.get("apisecretinput"))
        except Exception as e:
            print(f"Method 2 (configured XPaths) failed: {e}")

    # Method 3: Try getting from div elements directly
    if not api_key or not api_secret:
        try:
            if not api_key:
                api_key_elem = utils.driver.find_element(By.XPATH, XPathUtils.get("apikeyinput"))
                api_key = api_key_elem.text.strip() if api_key_elem.text else api_key_elem.get_attribute('value') or api_key_elem.get_attribute('textContent')
                if api_key:
                    api_key = api_key.strip()
        except:
            pass

        try:
            if not api_secret:
                api_secret_elem = utils.driver.find_element(By.XPATH, XPathUtils.get("apisecretinput"))
                api_secret = api_secret_elem.text.strip() if api_secret_elem.text else api_secret_elem.get_attribute('value') or api_secret_elem.get_attribute('textContent')
                if api_secret:
                    api_secret = api_secret.strip()
        except:
            pass

    # Method 4: Try getting from all inputs in modal and match by context
    if not api_key or not api_secret:
        try:
            inputs = utils.driver.find_elements(By.XPATH, "//div[contains(@class,'modal')]//input[@type='text' or not(@type)]")
            for inp in inputs:
                val = inp.get_attribute('value')
                if val and len(val) >= 8:  # API keys are usually 8+ characters
                    try:
                        # Get parent control div
                        parent = inp.find_element(By.XPATH, "./ancestor::div[contains(@class,'frappe-control')][1]")
                        parent_text = parent.text.lower()
                        if 'api key' in parent_text and not api_key:
                            api_key = val.strip()
                        elif 'api secret' in parent_text and not api_secret:
                            api_secret = val.strip()
                    except:
                        pass
        except:
            pass

    # Method 5: Try getting from control-value divs by matching labels
    if not api_key or not api_secret:
        try:
            labels = utils.driver.find_elements(By.XPATH, "//div[contains(@class,'modal')]//label | //div[contains(@class,'modal')]//span[contains(@class,'control-label')]")
            for label in labels:
                label_text = label.text.lower()
                if ('api key' in label_text and not api_key) or ('api secret' in label_text and not api_secret):
                    try:
                        parent = label.find_element(By.XPATH, "./ancestor::div[contains(@class,'frappe-control')]")
                        # Try input first
                        try:
                            value_elem = parent.find_element(By.XPATH, ".//input[@type='text' or not(@type)]")
                            val = value_elem.get_attribute('value')
                            if val:
                                if 'api key' in label_text and not api_key:
                                    api_key = val.strip()
                                elif 'api secret' in label_text and not api_secret:
                                    api_secret = val.strip()
                        except:
                            # Try control-value div
                            try:
                                value_elem = parent.find_element(By.XPATH, ".//div[contains(@class,'control-value')]")
                                val = value_elem.text.strip() or value_elem.get_attribute('textContent') or value_elem.get_attribute('innerText')
                                if val:
                                    if 'api key' in label_text and not api_key:
                                        api_key = val.strip()
                                    elif 'api secret' in label_text and not api_secret:
                                        api_secret = val.strip()
                            except:
                                pass
                    except:
                        pass
        except:
            pass

    # Final validation and reporting
    if api_key and len(api_key) >= 8:
        print(f"✓ API Key extracted: {api_key[:8]}... (length: {len(api_key)})")
    else:
        print(f"✗ API Key: {'(empty)' if not api_key else f'(too short: {api_key})'}")
    
    if api_secret and len(api_secret) >= 8:
        print(f"✓ API Secret extracted: {api_secret[:8]}... (length: {len(api_secret)})")
    else:
        print(f"✗ API Secret: {'(empty)' if not api_secret else f'(too short: {api_secret})'}")

    # Try to close modal, but don't fail if window is closed
    try:
        _ = utils.driver.current_url
        utils.safe_click(By.XPATH, XPathUtils.get("crossmark"))
        time.sleep(1)
    except Exception as e:
        error_msg = str(e).lower()
        if "no such window" in error_msg or "target window already closed" in error_msg:
            print("Warning: Browser window closed while trying to close modal")
        else:
            # Try pressing Escape as fallback
            try:
                utils.driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
                time.sleep(1)
            except:
                pass
    
    return api_key, api_secret


def reset_to_user_list(driver):
    try:
        # Check if window is still open
        _ = driver.current_url
        driver.get("https://gvs-uat.hashiraworks.com/desk/user")
        time.sleep(4)
    except Exception as e:
        error_msg = str(e).lower()
        if "no such window" in error_msg or "target window already closed" in error_msg:
            raise Exception("Browser window closed. Cannot reset to user list.")
        raise


def get_emails_with_missing_keys(excel_file):
    rows = ExcelReader.read_rows(excel_file, start_row=2)
    emails = []

    for row in rows:
        if not row or not row[0]:
            continue

        email = row[0].strip()
        api_key = row[1].strip() if len(row) > 1 and row[1] else ""
        api_secret = row[2].strip() if len(row) > 2 and row[2] else ""

        if not api_key or not api_secret:
            emails.append(email)

    return emails


# ---------------------------------------------------
# Main Test
# ---------------------------------------------------

def test_frappe_api_key_generation():
    driver = webdriver.Chrome()
    driver.maximize_window()
    utils = AutomationUtils(driver)

    # Login
    driver.get(ConfigReader.get_property("frappeurl"))

    utils.wait_and_send_keys(
        XPathUtils.get("email"),
        ConfigReader.get_property("frappe_user_email")
    )

    utils.wait_and_send_keys(
        XPathUtils.get("password"),
        ConfigReader.get_property("frappe_user_password")
    )

    utils.safe_click(By.XPATH, XPathUtils.get("loginbutton"))
    time.sleep(5)

    if utils.is_element_present(By.XPATH, XPathUtils.get("closebutton"), timeout=3):
        utils.safe_click(By.XPATH, XPathUtils.get("closebutton"))

    # Open User List
    reset_to_user_list(driver)

    excel_file = ConfigReader.get_property("input_file_frappe")
    emails = get_emails_with_missing_keys(excel_file)

    print(f"Total users to process: {len(emails)}")

    # ---------------------------------------------------
    # CLEAN LOOP
    # ---------------------------------------------------
    for index, email in enumerate(emails, start=1):
        print(f"\nProcessing {index}/{len(emails)} : {email}")

        try:
            # Check if window is still open before processing
            try:
                _ = driver.current_url
            except Exception as e:
                if "no such window" in str(e).lower() or "target window already closed" in str(e).lower():
                    print("Browser window closed. Stopping test execution.")
                    break
            
            apply_email_filter(utils, email)

            api_key, api_secret = generate_api_keys(utils)

            if api_key or api_secret:
                ExcelReader.update_cell_value(
                    excel_file,
                    email,
                    api_key=api_key,
                    api_secret=api_secret
                )
                print("Successfully updated to Excel")

            reset_to_user_list(driver)

        except Exception as e:
            error_msg = str(e).lower()
            print(f"Error for {email}: {e}")
            
            # Check if window is closed
            if "no such window" in error_msg or "target window already closed" in error_msg or "browser window closed" in error_msg:
                print("Browser window closed. Stopping test execution.")
                break
            
            # Try to reset to user list, but break if window is closed
            try:
                reset_to_user_list(driver)
            except Exception as reset_error:
                reset_error_msg = str(reset_error).lower()
                if "no such window" in reset_error_msg or "target window already closed" in reset_error_msg or "browser window closed" in reset_error_msg:
                    print("Browser window closed. Stopping test execution.")
                    break
            continue

    # Only quit if window is still open
    try:
        _ = driver.current_url
        driver.quit()
    except:
        print("Browser already closed.")


if __name__ == "__main__":
    test_frappe_api_key_generation()
