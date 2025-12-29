import os
import sys

from selenium.webdriver.support.ui import WebDriverWait
# Ensure project root is on sys.path so utils can be imported when running directly
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from utils.xpath_utils import XPathUtils
from utils.login import is_element_present, login
from utils.automation_utils import AutomationUtils
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from utils.config_reader import ConfigReader
from utils.api_utils import get_api
from utils.excel_reader import read_excel_values
from selenium import webdriver
import pandas as pd

api_titles = []


def normalize_text(text):
    return str(text).strip().lower()


def test_bhagseelction(driver):

        print("\nSTEP 1: Login and get tenant + auth token")
        tenant_id, auth_token = login(driver)
        print("\nReturned from login()")
        assert tenant_id is not None, "Tenant ID was not returned from login()"
        assert auth_token is not None, "Auth token was not returned from login()"
        
        # Initialize AutomationUtils for safe clicking
        utils = AutomationUtils(driver)
        
        if is_element_present(driver, (By.XPATH, XPathUtils.get("atltchat"))):
            print("Atlt chat is present")
        else:
            print("Atlt chat is NOT present")        
        # Click proceed button using safe_click to handle overlays
        proceed_button_xpath = "//div[contains(@class,'button-container')]//button[normalize-space()='Proceed']"
        utils.safe_click(By.XPATH, proceed_button_xpath)
        print("Clicked proceed button")
        
        bhag_api_url = ConfigReader.get_property("bhag_api_url")
        print(f"\nCalling BHAG API with company ID from URL: {bhag_api_url}")
        # Call the bhag api using the auth token and the tenant id to get the objectives and akrs and quadrants for the bhag
        try:
            api_response = get_api(
                bhag_api_url,
                auth_token,
                tenant_id,
            )
        except Exception as e:
            error_msg = str(e)
            if "Company with provided id not found" in error_msg:
                print(f"\nERROR: The company ID in the URL does not exist for tenant '{tenant_id}'")
                print(f"Please verify the company ID in config.properties (bhag_api_url)")
                print(f"Current URL: {bhag_api_url}")
            raise
        assert api_response is not None, "API response is None"
        status = api_response.get("status")
        assert status == "Success", f"Expected status 'Success', got {status}"
        print("API call successful")
        objectives_block = api_response.get("objectivesAkrsAndQuadrants", {})
        akrs = objectives_block.get("akrs", [])
        global api_titles
        api_titles = []
        for kr in akrs:
            kr_title = kr.get("title")
            if kr_title:
                api_titles.append(normalize_text(kr_title))
        api_titles = list(set(api_titles))
        print(f"\nTotal API titles found: {len(api_titles)}")
        for t in api_titles:
            print(" ->", t)
        #now from the api titles, select the last one and click on it
        last_title = api_titles[-2]
        print("\nLast title: ", last_title, "and the index is: ", len(api_titles))
        #now save the last one in a variable
        last_one_title = api_titles[-1]
        #save the length in lenth variable
        length = len(api_titles)
        # click on the last title
        xpath = f"(//div[contains(@class,'option-chip')])[{length-1}]"
        utils.safe_click(By.XPATH, xpath)
        print(f"\nClicked on the last title: {last_one_title}")
        #click on the finalize button
        utils.safe_click(By.XPATH, XPathUtils.get("bhagfinalize"))
        print("\nClicked on the finalize button")

if __name__ == "__main__":
    driver = webdriver.Chrome()
    test_bhagseelction(driver)