import os
import sys
import time
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By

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


def setkeyresults(driver, delay=0.5):

    print("\nSTEP 1: Login and get tenant + auth token")
    tenant_id, auth_token = login(driver)
    utils = AutomationUtils(driver)
    # Click Set Goals
    utils.safe_click(By.XPATH, XPathUtils.get("setgoalsbutton"))
    print("\nClicked on the set goals button")
    #click the floating arrow and scroll down
    utils.scroll_and_click(By.XPATH, XPathUtils.get("floatingarrow"))
    #wait upto this affect got is  not visible means the ai affect need to be loaded after that actions need to be done
    while utils.get_text(By.XPATH, XPathUtils.get("aiaffect")) is not None:
        time.sleep(1)
    print("Affect got is loaded successfully")
    #click the floating arrow and scroll down
    utils.scroll_and_click(By.XPATH, XPathUtils.get("floatingarrow"))
    print("Scrolled down and clicked on the floating arrow")
    #wait upto this affect got is  not visible means the ai affect need to be loaded after that actions need to be done
    while utils.get_text(By.XPATH, XPathUtils.get("aiaffect")) is not None:
        time.sleep(1)
    print("Affect got is loaded successfully")
   
    print("Scrolled down and clicked on the floating arrow")
    # Get key results from API
    api_url = ConfigReader.get_property("set_key_results_api_url")
    print(f"Calling Set Key Results API → {api_url}")
    #click the next button
    utils.safe_click(By.XPATH, XPathUtils.get("next"))
    print("Clicked on the next button")


    print("step-1 checking the max 9 goals error message ")
    #validate the error message
    max_goals_error_msg = "You can't select more than 9 Key Results"
    error_message = utils.get_text(By.XPATH, XPathUtils.get("emptykeyresulterror"))
    if(error_message == max_goals_error_msg):
        print(f"Max goals error message: {error_message} is matched")
    else:
        print(f"Max goals error message: {error_message} is not matched")

    
    #
    api_response = get_api(api_url, auth_token, tenant_id)
    # Normalize key_results
    key_results = (
        api_response.get("data")
        or api_response.get("keyResults")
        or api_response.get("results")
        or api_response
    )
    print(f"\nTotal Key Results found: {len(key_results)}")
    for kr in key_results:
         if isinstance(kr, dict):
             print(" →", kr.get("title") or kr.get("name"))
         else:
             print(" →", kr)
    # print("total kpi names found:",len(key_results))
    # Extract "goal_tracker" from each item inside "data"
    # all_data = api_response.get("data", [])
    
    # print("\nExtracting kpiName from each goal_tracker...\n")
    
    # for item in all_data:
    #     goal_tracker_list = item.get("goal_tracker", [])
        
    #     # Loop goal_tracker array
    #     for gt in goal_tracker_list:
            
    #         # "data" inside goal_tracker contains the kpiName field
    #         data_block = gt.get("data", {})
            
    #         kpi_name = data_block.get("kpiName")
            
    #         if kpi_name:
    #             print("kpiName:", kpi_name)
    #         else:
    #             print("kpiName not found")
    # ---------------------------------------------------------
    # STEP-1: Find crucial KR (stretch_type == 4) and click checkbox
    # ---------------------------------------------------------

    for kr in key_results:
        if isinstance(kr, dict):
            stretch_type = kr.get("stretch_type")
            title = kr.get("title")
            name = kr.get("name")

            if stretch_type == 4:
                print(f"\nFOUND CRUCIAL KR (stretch_type=4): {title}")
                #save that title in a variable
                crucial_kr_title = title

                # 1. Get KPI name for this crucial KR (if available) from API
                related_kpi_name = None
                for item in api_response.get("data", []):
                    if item.get("title") == title or item.get("name") == name:
                        goal_tracker_list = item.get("goal_tracker", [])
                        for gt in goal_tracker_list:
                            kpi_data = gt.get("data", {})
                            candidate_kpi_name = kpi_data.get("kpiName")
                            if candidate_kpi_name:
                                related_kpi_name = candidate_kpi_name
                                break
                        if related_kpi_name:
                            break

                # Wait for goal cards to appear before collecting text and print the success message
                try:
                    utils.wait_for_element_presence(By.XPATH, XPathUtils.get("goalcardbody"))
                except Exception as e:
                    print(f"Goal cards not present yet: {e}")
                goal_cards = driver.find_elements(By.XPATH, XPathUtils.get("goalcardbody"))
                goal_card_body_data_list = [card.text.strip() for card in goal_cards if card.text.strip()]
                #print each goal title in a line with the index number  
                #for idx, title in enumerate(goal_card_body_data_list):
                #  print(f"{idx+1}. {title}")
                #now check the crucial_kr_title with the goal_card_body_data_list and get the index number where it is matched
                index_number = goal_card_body_data_list.index(crucial_kr_title) + 1
                print(f"FOUND CRUCIAL KR :'{crucial_kr_title}' at UI index {index_number}")
                #now save that index number in a variableand print the success message
                crucial_kr_index_number = index_number
                print(f"UI INDEX NUMBER FOR CRUCIAL KR: {crucial_kr_index_number}")           
    # End of STEP-1
    print("\nSTEP-1 completed successfully.\n")
    
    
   
    #step-2.1: checking for two crucial key result and editing one key result
    #get all the checkboxes
    checkboxes = driver.find_elements(By.XPATH, XPathUtils.get("optioncheckboxinsidegoalcard"))
    print(f"Total checkboxes found: {len(checkboxes)}")
    #edititng the key result which is not a crucila by checking the index number
    last_checkbox_index = index_number
    if last_checkbox_index == crucial_kr_index_number:
        last_checkbox_index = last_checkbox_index - 1
    print(f"Last checkbox index: {last_checkbox_index}")
    print("step-2.1:editing one key result and marking it as crucial and checking the error message")
    two_crucial_error_msg="You can only take one crucial Key Result. Adjust the weightages and try again."
    keyresulteditbutton_xpath = f"(//div[contains(@class,'option-chip option-chip-unselected')]/following-sibling::div[contains(@class,'quadrant-goal-card-body-ai-goal-card')]//div[contains(@class,'expand-icon')]/i[text()='edit'])[{last_checkbox_index}]"
    print(f"xpath for the key result edit button: {keyresulteditbutton_xpath}")
    utils.safe_click(By.XPATH, keyresulteditbutton_xpath)
    print(f"Clicked on the key result edit button")
    utils.safe_click(By.XPATH, XPathUtils.get("crucialbutton"))
    utils.safe_click(By.XPATH, XPathUtils.get("savechangesbutton"))
    keyresultupdated="Key Result updated"
    error_message = utils.get_text(By.XPATH, XPathUtils.get("emptykeyresulterror"))
    if(error_message == keyresultupdated):
        print(f"Key result updated message: {error_message} is matched")
    else:
        print(f"Key result updated message: {error_message} is not matched") 
    #wait for 10 seconds
    time.sleep(10)
    utils.safe_click(By.XPATH, XPathUtils.get("next"))
    print("Clicked on the next button")
    error_message = utils.get_text(By.XPATH, XPathUtils.get("emptykeyresulterror"))
    if(error_message == two_crucial_error_msg):
        print(f"Two crucial error message: {error_message} is matched")
    else:
        print(f"Two crucial error message: {error_message} is not matched")
    print("step-2.2: unchecking the checkbox for the crucial KR and validating the error message")
    checkbox_xpath = f"(//div[contains(@class,'option-chip option-chip-unselected')])[{crucial_kr_index_number}]"
    print(f"Checkbox xpath: {checkbox_xpath}")
    utils.safe_click(By.XPATH, checkbox_xpath)
    print(f"Clicked checkbox index: {crucial_kr_index_number}")
    #click the next button
    utils.safe_click(By.XPATH, XPathUtils.get("next"))
    print("Clicked on the next button")
    crucial_goal_error_msg = "Select atleast one crucial Key Result to continue."
    error_message = utils.get_text(By.XPATH, XPathUtils.get("emptykeyresulterror"))
    if(error_message == crucial_goal_error_msg):
        print(f"Crucial goal error message: {error_message} is matched")
    else:
        print(f"Crucial goal error message: {error_message} is not matched")
    print("step-2 completed successfully.")
    
    #step-3: unchecking all the checkboxes and validating the error message
    print("step-3: unchecking all the checkboxes and validating the error message")
    checkbox_locator = XPathUtils.get("optioncheckboxinsidegoalcard")
    utils.wait_for_element_presence(By.XPATH, checkbox_locator)
    all_checkboxes = driver.find_elements(By.XPATH, checkbox_locator)
    print(f"Re-fetched total checkboxes: {len(all_checkboxes)}")
    for idx in range(1, len(all_checkboxes) + 1):
        checkbox_xpath = f"({checkbox_locator})[{idx}]"
        print(f"Unchecking checkbox xpath: {checkbox_xpath}")
        try:
            utils.safe_click(By.XPATH, checkbox_xpath)
        except Exception as e:
            print(f"Failed to uncheck checkbox {idx}: {e}")
            continue
    print("All checkboxes unchecked successfully.")
    #click the next button and validate the error message
    utils.safe_click(By.XPATH, XPathUtils.get("next"))
    print("Clicked on the next button")
    crucial_goal_error_msg = "Select at least two Key Results to continue."
    error_message = utils.get_text(By.XPATH, XPathUtils.get("emptykeyresulterror"))
    if(error_message == crucial_goal_error_msg):
        print(f"Crucial goal error message: {error_message} is matched")
    else:
        print(f"Crucial goal error message: {error_message} is not matched")
    print("step-3 completed successfully.")



        #save the 1st crucial key result in a variable
    crucial_kr_title = crucial_key_results[0].get("title") or crucial_key_results[0].get("name")
    #print(f"Crucial Key Result title: {crucial_kr_title}")
    # Wait for goal cards to appear before collecting text and print the success message
    #try:
    utils.wait_for_element_presence(By.XPATH, XPathUtils.get("goalcardbody"))
    print("Goal cards are present")
    goal_cards = driver.find_elements(By.XPATH, XPathUtils.get("goalcardbody"))
    goal_card_titles = [card.text.strip() for card in goal_cards if card.text.strip()]
    print("Number of goal card titles present in UI:", len(goal_card_titles))

# ---------------- MASTER MAIN FUNCTION ----------------
if __name__ == "__main__":
    driver = webdriver.Chrome()
    try:
        driver.maximize_window()
    except:
        pass

    setkeyresults(driver, delay=0.7)
