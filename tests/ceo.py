import os
import sys
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.common.exceptions import StaleElementReferenceException, TimeoutException

# Add project root (pw-Automation) to sys.path
PROJECT_ROOT = os.path.dirname(os.path.dirname(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from utils.config_reader import ConfigReader
from utils.automation_utils import AutomationUtils
from utils.xpath_utils import XPathUtils
from utils.login import login
from utils.api_utils import get_api


def ceo_goals(driver, delay=0.5):
    print("\nSTEP 1: Login and fetch tenant + auth token")
    tenant_id, auth_token = login(driver)

    utils = AutomationUtils(driver)

    # ---------------- SET GOALS ----------------
    utils.safe_click(By.XPATH, XPathUtils.get("setgoalsbutton"))
    print("Clicked on Set Goals button")
    if XPathUtils.get("aiaffect") is not None:
        utils.wait_for_invisibility(By.XPATH, XPathUtils.get("aiaffect"), 120)
    else:
        print("AI animation element not found")

    time.sleep(5)

    utils.wait_for_element_presence(By.XPATH, XPathUtils.get("goalcardbody"))
    try:
        goal_cards = driver.find_elements(By.XPATH, XPathUtils.get("goalcardbody"))
        goal_titles = [card.text.strip() for card in goal_cards if card.text.strip()]
    except StaleElementReferenceException:
        print("Goal cards; re-fetching once.")
        time.sleep(1)
        goal_cards = driver.find_elements(By.XPATH, XPathUtils.get("goalcardbody"))
        goal_titles = [card.text.strip() for card in goal_cards if card.text.strip()]

    print(f"Total goal cards in UI: {len(goal_titles)}")

    # ---------------- MAX GOALS VALIDATION ----------------
    if len(goal_titles) > 9:
        utils.safe_click(By.XPATH, XPathUtils.get("next"))
        error_message = utils.get_text(By.XPATH, XPathUtils.get("emptykeyresulterror"))

        if error_message == "You can't select more than 9 Key Results":
            print("Max goals validation: PASSED")
        else:
            print("Max goals validation: FAILED")

    # ---------------- API CALL ----------------
    api_url = ConfigReader.get_property("set_key_results_api_url")
    print(f"Calling Set Key Results API → {api_url}")

    try:
        api_response = get_api(api_url, auth_token, tenant_id)
    except Exception as e:
        print(f"Set Key Results API failed: {e}")
        return

    key_results = api_response.get("data") or api_response.get("keyResults") or []
    print(f"Total Key Results from API: {len(key_results)}")

    # ---------------- CRUCIAL KR IDENTIFICATION ----------------
    crucial_krs = [
        kr for kr in key_results
        if isinstance(kr, dict) and kr.get("stretch_type") == 4
    ]

    print(f"Total Crucial Key Results: {len(crucial_krs)}")

    if not crucial_krs:
        print("No crucial key results found. ")
         #Get the last key result and change its weightage to crucial
        edit_index = len(goal_titles)
        edit_xpath = f"(//div[contains(@class,'expand-icon')]/i[text()='edit'])[{edit_index}]"
        utils.safe_click(By.XPATH, edit_xpath)
        utils.safe_click(By.XPATH, XPathUtils.get("crucialbutton"))
        utils.safe_click(By.XPATH, XPathUtils.get("savechangesbutton"))
        update_msg = utils.get_text(By.XPATH, XPathUtils.get("emptykeyresulterror"))
        if update_msg == "Key Result updated":
            print("Key Result update: SUCCESS")
        else:
            print("Key Result update: FAILED")
        #now update the crucial_krs list with the new crucial key result index number
        crucial_krs = [
            kr for kr in key_results
            if isinstance(kr, dict) and kr.get("stretch_type") == 4
        ]
        print(f"Total Crucial Key Results: {len(crucial_krs)}")
        if len(crucial_krs) == 1:
            edit_index = len(goal_titles)
            edit_xpath = f"(//div[contains(@class,'expand-icon')]/i[text()='edit'])[{edit_index}]"
            utils.safe_click(By.XPATH, edit_xpath)
            utils.safe_click(By.XPATH, XPathUtils.get("crucialbutton"))
            utils.safe_click(By.XPATH, XPathUtils.get("savechangesbutton"))
            update_msg = utils.get_text(By.XPATH, XPathUtils.get("emptykeyresulterror"))
            if update_msg == "Key Result updated":
                print("Key Result update: SUCCESS")
            else:
                print("Key Result update: FAILED")
            #now update the crucial_krs list with the new crucial key result index number
            crucial_krs = [
                kr for kr in key_results
                if isinstance(kr, dict) and kr.get("stretch_type") == 4
            ]
            print(f"Total Crucial Key Results: {len(crucial_krs)}")
        else:
            print("No crucial key results found. Stopping test.")
            return

    # ---------------- FIND CRUCIAL KR UI INDEX ----------------
    crucial_kr_index = None
    if crucial_krs:
        crucial_kr_title = crucial_krs[0].get("title") or crucial_krs[0].get("name")
        print(f"Crucial KR Title: {crucial_kr_title}")
        
        if crucial_kr_title and crucial_kr_title in goal_titles:
            crucial_kr_index = goal_titles.index(crucial_kr_title) + 1  # 1-based index for UI
            print(f"Crucial KR UI Index: {crucial_kr_index}")
        else:
            print("Crucial KR title not found in UI goal titles")

    # ---------------- SINGLE vs MULTIPLE CRUCIAL LOGIC ----------------
    if len(crucial_krs) == 2:
        utils.safe_click(By.XPATH, XPathUtils.get("next"))
        time.sleep(5)
        utils.safe_click(By.XPATH, XPathUtils.get("next"))
        error_message = utils.get_text(By.XPATH, XPathUtils.get("emptykeyresulterror"))
        print(f"Error message: {error_message}")
        if error_message == "You can only take one crucial Key Result. Adjust the weightages and try again.":
            print("Two crucial KR validation: PASSED")
        else:
            print("Two crucial KR validation: FAILED")
        # Edit the first crucial KR (need to find a non-crucial one to edit)
        edit_index = len(goal_titles)
        if edit_index == crucial_kr_index:
            edit_index -= 1
    elif len(crucial_krs) == 1:
        edit_index = len(goal_titles)
        if edit_index == crucial_kr_index:
            edit_index -= 1
    else:
        print("No crucial key results found. Stopping test.")
        return
        
    print(f"Editing KR at UI index: {edit_index}")
    
    # ---------------- EDIT KR ----------------
    edit_xpath = f"(//div[contains(@class,'expand-icon')]/i[text()='edit'])[{edit_index}]"
    utils.safe_click(By.XPATH, edit_xpath)

    utils.safe_click(By.XPATH, XPathUtils.get("lowbutton"))
    utils.safe_click(By.XPATH, XPathUtils.get("savechangesbutton"))

    update_msg = utils.get_text(By.XPATH, XPathUtils.get("emptykeyresulterror"))
    if update_msg == "Key Result updated":
        print("Key Result update: SUCCESS")
    else:
        print("Key Result update: FAILED")

    # ---------------- DELETE KR ----------------
    accordion_base = "//i[text()='keyboard_arrow_down']"
    accordion_xpath = f"({accordion_base})[{edit_index}]"
    try:
        utils.safe_click(By.XPATH, accordion_xpath)
    except (StaleElementReferenceException, TimeoutException):
        print("Accordion click failed (timeout), re-fetching and retrying once.")
        time.sleep(1)
        icons = driver.find_elements(By.XPATH, accordion_base)
        if icons:
            safe_index = min(edit_index, len(icons))
            accordion_xpath = f"({accordion_base})[{safe_index}]"
            utils.safe_click(By.XPATH, accordion_xpath)
    utils.safe_click(By.XPATH, XPathUtils.get("deletebutton"))
    print("Key Result deleted successfully")
    # now check the length of the key results
    print("---Checking the length of the key results and deleting if exceeding 9---")
    utils.wait_for_element_presence(By.XPATH, XPathUtils.get("goalcardbody"))
    goal_titles = []
    for attempt in range(2):
        try:
            goal_cards = driver.find_elements(By.XPATH, XPathUtils.get("goalcardbody"))
            goal_titles = [card.text.strip() for card in goal_cards if card.text.strip()]
            break
        except StaleElementReferenceException:
            print("Goal cards; retrying fetch.")
            time.sleep(1)
    print(f"Total goal cards in UI: {len(goal_titles)}")
    # Keep deleting until we have 9 or fewer items
    while len(goal_titles) > 9:
        print(f"Total goal cards in UI is greater than 9 ({len(goal_titles)}), deleting one item...")
        # Delete the last item (highest index), except if it's the crucial key result
        index_number = len(goal_titles)
        
        if crucial_kr_index is not None and index_number == crucial_kr_index:
            print(f"Skipping crucial key result at index {index_number}, trying previous index...")
            # Try the previous index if current is crucial
            if index_number > 1:
                index_number = index_number - 1
            else:
                print("Cannot delete - only crucial key result remains")
                break
        
        print(f"Deleting key result at index {index_number} (not crucial)")
        accordion_base = "//i[text()='keyboard_arrow_down']"
        accordion_xpath = f"({accordion_base})[{index_number}]"
        
        try:
            utils.safe_click(By.XPATH, accordion_xpath)
            time.sleep(1)  # Wait for accordion to expand
        except (StaleElementReferenceException, TimeoutException):
            print("Accordion click failed (timeout), refreshing elements...")
            time.sleep(1)
            icons = driver.find_elements(By.XPATH, accordion_base)
            if icons and len(icons) >= index_number:
                accordion_xpath = f"({accordion_base})[{index_number}]"
                utils.safe_click(By.XPATH, accordion_xpath)
                time.sleep(1)  # Wait for accordion to expand
            else:
                print(f"Accordion element not found at index {index_number}, refreshing goal cards...")
                # Refresh and continue
                utils.wait_for_element_presence(By.XPATH, XPathUtils.get("goalcardbody"))
                time.sleep(1)
                goal_cards = driver.find_elements(By.XPATH, XPathUtils.get("goalcardbody"))
                goal_titles = [card.text.strip() for card in goal_cards if card.text.strip()]
                continue
        
        # Wait for delete button to be visible/clickable
        try:
            utils.wait_for_element_presence(By.XPATH, XPathUtils.get("deletebutton"))
            time.sleep(0.5)  # Small additional wait
            utils.safe_click(By.XPATH, XPathUtils.get("deletebutton"))
            print(f"Key Result at index {index_number} deleted successfully")
            time.sleep(delay + 1)  # Wait for deletion to complete
        except (TimeoutException, StaleElementReferenceException) as e:
            print(f"Failed to delete key result at index {index_number}: {e}")
            # Try to close accordion if it's open
            try:
                utils.safe_click(By.XPATH, accordion_xpath)  # Click again to close
            except:
                pass
        
        # Refresh goal_titles after each deletion
        utils.wait_for_element_presence(By.XPATH, XPathUtils.get("goalcardbody"))
        time.sleep(1)  # Wait for UI to update
        goal_titles = []
        for attempt in range(3):
            try:
                goal_cards = driver.find_elements(By.XPATH, XPathUtils.get("goalcardbody"))
                goal_titles = [card.text.strip() for card in goal_cards if card.text.strip()]
                break
            except StaleElementReferenceException:
                print("Goal cards became stale after deletion; retrying fetch.")
                time.sleep(1)
        
        print(f"Total goal cards in UI after deletion: {len(goal_titles)}")
    
    print("Total goal cards in UI is less than or equal to 9")
    
    # Click Next button
    utils.safe_click(By.XPATH, XPathUtils.get("next"))
    time.sleep(2)  # Wait for page to load
    
    # Click Set Key Results button (if it exists)
    try:
        utils.safe_click(By.XPATH, XPathUtils.get("setkeyresultsbutton"))
        print("Clicked Set Key Results button")
    except (TimeoutException, Exception) as e:
        print(f"Set Key Results button not found or not clickable - may not be needed on this page: {e}")
# ---------------- MAIN ----------------
if __name__ == "__main__":
    driver = webdriver.Chrome()
    try:
        driver.maximize_window()
    except:
        pass

    ceo_goals(driver, delay=0.7)
