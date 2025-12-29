import os
import sys
import time
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.common.exceptions import StaleElementReferenceException

# Add project root (pw-Automation) to sys.path for absolute imports
PROJECT_ROOT = os.path.dirname(os.path.dirname(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# Project imports
from utils.config_reader import ConfigReader
from utils.automation_utils import AutomationUtils
from utils.xpath_utils import XPathUtils
from utils.login import login
from utils.api_utils import get_api


def ceo_setgoals(driver, delay=0.5):
    print("\nSTEP 1: Login and get tenant + auth token")
    tenant_id, auth_token = login(driver)
    utils = AutomationUtils(driver)
    # Click Set Goals
    utils.safe_click(By.XPATH, XPathUtils.get("setgoalsbutton"))
    print("\nClicked on the set goals button")
    time.sleep(10)
    #check how many goals are present in the UI
    utils.wait_for_element_presence(By.XPATH, XPathUtils.get("goalcardbody"))
    goal_cards = driver.find_elements(By.XPATH, XPathUtils.get("goalcardbody"))
    goal_card_titles = [card.text.strip() for card in goal_cards if card.text.strip()]
    print("Number of goal card titles present in UI:", len(goal_card_titles))
    if(len(goal_card_titles) > 9):
        print("Number of goals present in the UI is greater than 9")
        utils.safe_click(By.XPATH, XPathUtils.get("next"))
        error_message = utils.get_text(By.XPATH, XPathUtils.get("emptykeyresulterror"))
        max_goals_error_msg = "You can't select more than 9 Key Results"
        if(error_message == max_goals_error_msg):
            print(f"Max goals error message: {error_message} is matched")
        else:
            print(f"Max goals error message: {error_message} is not matched")
    else:
        print("Number of goals present in the UI is less than or equal to 9")
        print("Continuing the test")
    #wait for the regenerate buttons using a for loop
    utils.wait_for_element_presence(By.XPATH, XPathUtils.get("regenratebutton"))
    regenerate_buttons = driver.find_elements(By.XPATH, XPathUtils.get("regenratebutton"))
    length = len(regenerate_buttons)
    print(f"Total regenerate buttons found: {length}")  # Get key results from API
    api_url = ConfigReader.get_property("set_key_results_api_url")
    print(f"Calling Set Key Results API → {api_url}")
    #validate the error message
    max_goals_error_msg = "You can't select more than 9 Key Results"

    #checking the crucial key result
    try:
        api_response = get_api(api_url, auth_token, tenant_id)
    except Exception as e:
        print(f"Set Key Results API failed: {e}")
        return

    # Normalize key_results
    key_results = (api_response.get("data") or api_response.get("keyResults") or [])
    print(f"\nTotal Key Results found: {len(key_results)}")
    for kr in key_results:
        if isinstance(kr, dict):
            print(" →", kr.get("title") or kr.get("name"))
        else:
            print(" →", kr)
    # Print all the key results whose stretch_type is 4 (crucial KRs)
    print("All the key results whose stretch type is 4:")
    crucial_key_results = [
        kr for kr in key_results
        if isinstance(kr, dict) and kr.get("stretch_type") == 4
    ]
    for kr in crucial_key_results:
        print(" →", kr.get("title") or kr.get("name"))
    crucial_kr_length = len(crucial_key_results)
    print(f"Total crucial key results found: {crucial_kr_length}")
        #save the 1st crucial key result in a variable
    crucial_kr_title = crucial_key_results[0].get("title") or crucial_key_results[0].get("name")
    print(f"Crucial title: {crucial_kr_title}")
    #check if the crucial key result is present in the UI
    utils.wait_for_element_presence(By.XPATH, XPathUtils.get("goalcardbody"))
    print("Goal cards are present")
    goal_cards = driver.find_elements(By.XPATH, XPathUtils.get("goalcardbody"))
    goal_card_titles = [card.text.strip() for card in goal_cards if card.text.strip()]
    print("Number of goal card titles present in UI:", len(goal_card_titles))
    if crucial_kr_title in goal_card_titles:
        print(f"Crucial Key Result '{crucial_kr_title}' is present in the UI")
        #save the index number of the crucial key result in a variable
        crucial_kr_index_number = goal_card_titles.index(crucial_kr_title) + 1
        print(f"----sUI INDEX NUMBER FOR CRUCIAL Key Result-----: {crucial_kr_index_number}")
    else:
        print(f"Crucial Key Result '{crucial_kr_title}' is not present in the UI")
    if not crucial_key_results:
        print("No crucial key results found; stopping.")
        return
    # If there are exactly 2 crucial key results, select the first one as crucial and check its UI index
    if crucial_kr_length == 2:
        # Save the 1st crucial key result's title
        crucial_kr_title = crucial_key_results[0].get("title") or crucial_key_results[0].get("name")
        print(f"First Crucial Key Result selected: {crucial_kr_title}")

        # Wait for goal cards to appear and get their titles from the UI
        try:
            utils.wait_for_element_presence(By.XPATH, XPathUtils.get("goalcardbody"))
            print("Goal cards are present")
            goal_cards = driver.find_elements(By.XPATH, XPathUtils.get("goalcardbody"))
            goal_card_titles = [card.text.strip() for card in goal_cards if card.text.strip()]
            print("Number of goal card titles present in UI:", len(goal_card_titles))
            
            # Find the UI index number for the selected crucial key result
            if crucial_kr_title in goal_card_titles:
                ui_index = goal_card_titles.index(crucial_kr_title) + 1  # 1-based index
                print(f"UI INDEX NUMBER FOR CRUCIAL Key Result: {ui_index}")
            else:
                print(f"Crucial Key Result '{crucial_kr_title}' not found in UI goal cards")
        except Exception as e:
            print(f"Goal cards not present yet: {e}")
        print("Number of key results from API:", len(key_results))

    goal_cards = driver.find_elements(By.XPATH, XPathUtils.get("goalcardbody"))
    goal_card_body_data_list = [card.text.strip() for card in goal_cards if card.text.strip()] 
    #now check the crucial_kr_title with the goal_card_body_data_list and get the index number where it is matched
    if(crucial_kr_length ==2):
        #check the "Crucial KR title" is there in the goal_card_body_data_list
        if crucial_kr_title in goal_card_body_data_list:
            print(f"Crucial KR title: {crucial_kr_title} is present in the goal_card_body_data_list")
        else:
            print(f"Crucial KR title: {crucial_kr_title} is not present in the goal_card_body_data_list")
        utils.safe_click(By.XPATH, XPathUtils.get("next"))
        #validate the error message when two crucial key results
        two_crucial_error_msg="You can only take one crucial Key Result. Adjust the weightages and try again."
        error_message = utils.get_text(By.XPATH, XPathUtils.get("emptykeyresulterror"))
        if(error_message == two_crucial_error_msg):
            print(f"Two crucial error message: {error_message} is matched")
            index_number = goal_card_body_data_list.index(crucial_kr_title) + 1
            print(f"FOUND CRUCIAL KR :'{crucial_kr_title}' at UI index {index_number}")
        else:
            print(f"Two crucial error message: {error_message} is not matched")
        index_number = goal_card_body_data_list.index(crucial_kr_title) + 1
        print(f"FOUND CRUCIAL KR :'{crucial_kr_title}' at UI index {index_number}")
        crucial_kr_index_number = index_number
        print(f"UI INDEX NUMBER FOR CRUCIAL Key Result: {crucial_kr_index_number}")

        #edititng the key result which is not a crucial by checking the index number
        last_checkbox_index = crucial_kr_index_number
        print(f"Last checkbox index for editing the crucial key result: {last_checkbox_index}")
        #editing the crucial key result to medium stretch type
        keyresulteditbutton_xpath = f"(//div[contains(@class,'option-chip option-chip-unselected')]/following-sibling::div[contains(@class,'quadrant-goal-card-body-ai-goal-card')]//div[contains(@class,'expand-icon')]/i[text()='edit'])[{last_checkbox_index}]"
        print(f"xpath for the key result edit button: {keyresulteditbutton_xpath}")
        utils.safe_click(By.XPATH, keyresulteditbutton_xpath)
        print(f"Clicked on the key result edit button")
        utils.safe_click(By.XPATH, XPathUtils.get("mediumbutton"))
        utils.safe_click(By.XPATH, XPathUtils.get("savechangesbutton"))
        keyresultupdated="Key Result updated"
        error_message = utils.get_text(By.XPATH, XPathUtils.get("emptykeyresulterror"))
        if(error_message == keyresultupdated):
          print(f"Key result updated message: {error_message} is matched")
        else:
            print(f"Key result updated message: {error_message} is not matched") 
        print("Crucial Key Result edited successfully")
        #now delete the key result
        keyresultaccordion_xpath = f"(//i[text()='keyboard_arrow_down'])[{last_checkbox_index}]"
        print(f"xpath for the key result accordion: {keyresultaccordion_xpath}")
        try:
            utils.safe_click(By.XPATH, keyresultaccordion_xpath)
        except StaleElementReferenceException:
            print("Accordion element stale; re-fetching and clicking again.")
            time.sleep(1)
            utils.safe_click(By.XPATH, keyresultaccordion_xpath)
        print(f"Clicked on the key result accordion")
        utils.safe_click(By.XPATH, XPathUtils.get("deletebutton"))
        print(f"Clicked on the delete button")
        print("Key Result deleted successfully")
        #

    else:
        print("Crucial Key Result length is not 2")
        # Get the index of the crucial KR in the UI
        if crucial_kr_title in goal_card_body_data_list:
            crucial_kr_index_number = goal_card_body_data_list.index(crucial_kr_title) + 1
            print(f"UI INDEX NUMBER FOR CRUCIAL KR: {crucial_kr_index_number}")
        else:
            print(f"Crucial KR '{crucial_kr_title}' not found in UI; stopping.")
            return
        
        # Find a non-crucial KR to edit (use the last one if it's not the crucial one)
        not_crucial_kr_index_number = len(goal_card_body_data_list)
        if not_crucial_kr_index_number == crucial_kr_index_number:
            not_crucial_kr_index_number = len(goal_card_body_data_list) - 1
        
        print(f"Non-crucial KR index for editing: {not_crucial_kr_index_number}")
        
        # Edit the non-crucial key result
        keyresulteditbutton_xpath = f"(//div[contains(@class,'expand-icon')]/i[text()='edit'])[{not_crucial_kr_index_number}]"
        print(f"xpath for the key result edit button: {keyresulteditbutton_xpath}")
        try:
            utils.safe_click(By.XPATH, keyresulteditbutton_xpath)
            print(f"Clicked on the key result edit button")
            utils.safe_click(By.XPATH, XPathUtils.get("lowbutton"))
            utils.safe_click(By.XPATH, XPathUtils.get("savechangesbutton"))
            keyresultupdated = "Key Result updated"
            error_message = utils.get_text(By.XPATH, XPathUtils.get("emptykeyresulterror"))
            if error_message == keyresultupdated:
                print(f"Key result updated message: {error_message} is matched")
            else:
                print(f"Key result updated message: {error_message} is not matched")
        except Exception as e:
            print(f"Failed to edit key result: {e}")
        
        # Delete the non-crucial key result
        keyresultaccordion_xpath = f"(//i[text()='keyboard_arrow_down'])[{not_crucial_kr_index_number}]"
        print(f"xpath for the key result accordion: {keyresultaccordion_xpath}")
        try:
            utils.safe_click(By.XPATH, keyresultaccordion_xpath)
            print(f"Clicked on the key result accordion")
            utils.safe_click(By.XPATH, XPathUtils.get("deletebutton"))
            print(f"Clicked on the delete button")
            print("Key Result deleted successfully")
        except Exception as e:
            print(f"Failed to delete key result: {e}")
        
# ---------------- MASTER MAIN FUNCTION ----------------
if __name__ == "__main__":
    driver = webdriver.Chrome()
    try:
        driver.maximize_window()
    except:
        pass
    ceo_setgoals(driver, delay=0.7)