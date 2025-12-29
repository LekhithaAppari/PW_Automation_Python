from selenium.webdriver.common.by import By
from utils.xpath_utils import XPathUtils
from utils.automation_utils import AutomationUtils
import time
 
 #check all the checkboxes and print the success message
def kesults(driver, delay=0.5):
    optionchipcheckbox = XPathUtils.get("optioncheckboxinsidegoalcard")
     # Uncheck all first, then check all again - to ensure not skipping (avoiding stale elements)
    checkboxes = driver.find_elements(By.XPATH, optionchipcheckbox)        
    print(f"Selecting all key result checkboxes ({len(checkboxes)} expected)...")
    for idx in range(len(checkboxes)):
        checkboxes = driver.find_elements(By.XPATH, optionchipcheckbox)
        print(f"Selecting all key result checkboxes ({len(checkboxes)} expected)...")
        for idx in range(len(checkboxes)):
            checkbox_xpath = f"({optionchipcheckbox})[{idx+1}]"
            try:
                utils.safe_click(By.XPATH, checkbox_xpath)
                print(f"Checked checkbox #{idx+1} (xpath: {checkbox_xpath})")
                # Optionally wait a bit to ensure DOM updates
                time.sleep(delay)
            except Exception as e:
                print(f"Failed to check checkbox #{idx+1} (xpath: {checkbox_xpath}): {e}")