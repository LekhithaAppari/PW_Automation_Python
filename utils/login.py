import sys
import os
from time import sleep
from datetime import datetime
from pathlib import Path
import time

PROJECT_ROOT = os.path.dirname(os.path.dirname(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    NoSuchElementException,
    StaleElementReferenceException,
    TimeoutException,
)
from webdriver_manager.chrome import ChromeDriverManager

from utils.config_reader import ConfigReader
from utils.xpath_utils import XPathUtils

# Load XPath configuration
xpath_config_path = ConfigReader.get_property("xpathConfigPath")
XPathUtils.load_xpaths(xpath_config_path)

ACTION_DELAY = 0.7


# ------------------ COMMON HELPERS ------------------

def wait_and_click(driver, locator, timeout=15):
    element = WebDriverWait(driver, timeout).until(
        EC.element_to_be_clickable(locator)
    )
    element.click()
    sleep(ACTION_DELAY)


def wait_and_send_keys(driver, locator, text, timeout=15):
    element = WebDriverWait(driver, timeout).until(
        EC.visibility_of_element_located(locator)
    )
    element.clear()
    element.send_keys(text)
    sleep(ACTION_DELAY)


def is_element_present(driver, locator, timeout=15):
    try:
        WebDriverWait(driver, timeout).until(
            EC.presence_of_element_located(locator)
        )
        return True
    except Exception:
        return False


def get_local_storage_value(driver, key):
    return driver.execute_script("return window.localStorage.getItem(arguments[0]);", key)




# ------------------ CORE FUNCTIONS ------------------

def select_tenant_by_name(driver: WebDriver, tenant_name: str, timeout: int = 20) -> bool:
    try:
        wait = WebDriverWait(driver, timeout)
        wait.until(EC.presence_of_element_located((By.CLASS_NAME, "tenant-list")))

        tenant_tiles = driver.find_elements(By.CLASS_NAME, "tenant-name")
        print(f"Found {len(tenant_tiles)} tenant options")

        if not tenant_tiles:
            print("No tenant tiles found on the page")
            return False

        print("Available tenants:")
        for index, tile in enumerate(tenant_tiles, start=1):
            try:
                tenant_name_element = tile.find_element(By.XPATH, ".//p[1]")
                available_tenant_name = tenant_name_element.text.strip()
                print(f"  {index}. {available_tenant_name}")
            except Exception:
                print(f"  {index}. [Could not read tenant name]")

        for tile in tenant_tiles:
            try:
                tenant_name_element = tile.find_element(By.XPATH, ".//p[1]")
                available_tenant_name = tenant_name_element.text.strip()

                print(
                    f"Checking tenant: '{available_tenant_name}' against target: '{tenant_name}'"
                )

                if available_tenant_name.lower() == tenant_name.lower():
                    print(f"Found matching tenant: {available_tenant_name}")

                    driver.execute_script(
                        "arguments[0].scrollIntoView({block: 'center'});", tile
                    )

                    wait.until(EC.element_to_be_clickable(tile)).click()
                    print(f"Successfully clicked on tenant: {available_tenant_name}")

                    return True

            except (NoSuchElementException, StaleElementReferenceException) as e:
                print(f"Error processing tenant tile: {str(e)}")
                continue

        print(f"Tenant '{tenant_name}' not found in the available options")
        return False

    except TimeoutException as e:
        print(f"Error selecting tenant: {str(e)}")
        return False


def validate_people_page(driver):
    if is_element_present(driver, (By.XPATH, XPathUtils.get("altrchat"))):
        print("1. Altr chat is present")
    else:
        print("1.Altr chat is NOT present")

    if is_element_present(driver, (By.XPATH, XPathUtils.get("orgchart"))):
        print("2. Org chart is present")
    else:
        print("2. Org chart is NOT present")

    if is_element_present(driver, (By.XPATH, XPathUtils.get("avatarwrapper"))):
        print("3. Avatar wrapper is present")
    else:
        print("3. Avatar wrapper is NOT present")

    if is_element_present(driver, (By.XPATH, XPathUtils.get("logoinpeoplepage"))):
        print("4. Login in people page is present")
    else:
        print("4. Login in people page is NOT present")

    if is_element_present(driver, (By.XPATH, XPathUtils.get("chatcontainer"))):
        print("5. Chat container is present")
    else:
        print("5. Chat container is NOT present")  

    if is_element_present(driver, (By.XPATH, XPathUtils.get("attachfile"))):
        print("6. Attach file is present")
    else:
        print("6. Attach file is NOT present")

    if is_element_present(driver, (By.XPATH, XPathUtils.get("sendmessage"))):
        print("7. Send message is present")
    else:
        print("7.Send message is NOT present")

    if is_element_present(driver, (By.XPATH, XPathUtils.get("profileandcompany"))):
        print("8. Profile and company is present")
    else:
        print("8. Profile and company is NOT present")

    element = WebDriverWait(driver, 15).until(
        EC.presence_of_element_located((By.XPATH, XPathUtils.get("profileandcompany")))
    )
    element.click()
    sleep(ACTION_DELAY)

    if is_element_present(driver, (By.XPATH, XPathUtils.get("myprofiel"))):
        print("9. My profile is present")
    else:
        print("9. My profile is NOT present")

    if is_element_present(driver, (By.XPATH, XPathUtils.get("switchclient"))):
        print("10. Switch client is present")
    else:
        print("10. Switch client is NOT present")

    if is_element_present(driver, (By.XPATH, XPathUtils.get("logout"))):
        print("11. Logout is present")
    else:
        print("11. Logout is NOT present")

    element = WebDriverWait(driver, 15).until(
        EC.presence_of_element_located((By.XPATH, XPathUtils.get("profileandcompany")))
    )
    element.click()
    sleep(ACTION_DELAY)


# ------------------ MAIN LOGIN FUNCTION ------------------

def login(driver):
    url = ConfigReader.get_property("url")
    email = ConfigReader.get_property("email")
    tenant_from_config = ConfigReader.get_property("tenant_name")

    print(f"Opening URL: {url}")
    driver.get(url)
    sleep(ACTION_DELAY)

    if is_element_present(driver, (By.XPATH, XPathUtils.get("PeopleImage"))):
        print("People image is present")

    if is_element_present(driver, (By.XPATH, XPathUtils.get("pwlogo"))):
        print("PossibleWorks logo is present")

    if is_element_present(driver, (By.XPATH, XPathUtils.get("loginwithgoogle"))):
        print("Login with Google button is present")

    if is_element_present(driver, (By.XPATH, XPathUtils.get("loginwithmicrosoft"))):
        print("Login with Microsoft button is present")

    wait_and_send_keys(driver, (By.ID, "emailId"), email)
    wait_and_click(driver, (By.XPATH, XPathUtils.get("loginbutton")))

    otp = datetime.now().strftime("%d%m%y")
    print(f"OTP used: {otp}")

    for i, digit in enumerate(otp, start=1):
        box = WebDriverWait(driver, 15).until(
            EC.element_to_be_clickable((By.ID, f"codeBox{i}"))
        )
        box.clear()
        box.send_keys(digit)
        sleep(0.1 + ACTION_DELAY / 10)

    print("Login completed")
    time.sleep(5)
    #if the url is https://pw.lykkebook.com/tenant then only select the tenant
    if driver.current_url == "https://pw.lykkebook.com/tenant":
        print("Tenant page is opened current url is", driver.current_url)
        select_tenant_by_name(driver, tenant_from_config)
    else:
        print("Tenant page is opened current url is", driver.current_url)
        print("No tenant page is opened")
        print("No multi tenant found in the tenant list")
        
    
    print("\n-------------------Validating people page...-------------------")
    validate_people_page(driver)

    print("\n-------------------Getting tenant ID and auth token...-------------------")
    tenant_id = get_local_storage_value(driver, "tenantId")
    print(f"Tenant ID from local storage: {tenant_id}")
    session_id = driver.execute_script("return window.localStorage.getItem('sessionId');")
    auth_token = session_id
    print(f"Auth token from session ID found")
    print("Script finished. Browser is still open.")

    return tenant_id, auth_token


# ------------------ RUN DIRECTLY ------------------

def main():
    options = Options()
    options.add_argument("--disable-gpu")

    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=options
    )

    driver.maximize_window()

    try:
        tenant_id, session_id, auth_token = login(driver)
        print("\nReturned values:")
        print(f"tenant_id = {tenant_id}")
        print(f"session_id = {session_id}")
        print(f"auth_token = {auth_token}")

    except KeyboardInterrupt:
        print("Execution stopped manually")

    print("\nYou must close the browser manually when done.")


if __name__ == "__main__":
    main()
