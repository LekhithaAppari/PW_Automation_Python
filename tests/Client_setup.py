import sys
import os
from pathlib import Path

# Add parent directory to path so utils module can be imported
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from datetime import datetime
import json
from time import sleep
from utils.excel_reader import read_excel_values
inputs = read_excel_values()

url = inputs["url"]
email = inputs["email"]


# load xpaths.json file
xpaths_path = Path(__file__).with_name("xpaths.json")
with xpaths_path.open("r", encoding="utf-8") as _f:
    xpaths = json.load(_f)

# Helper function to wait for an element and click it
def wait_and_click(driver, locator, timeout=15):
    WebDriverWait(driver, timeout).until(EC.element_to_be_clickable(locator)).click()

#helper function to wait for an element and send keys
def wait_and_send_keys(driver, locator, text, timeout=15):
    WebDriverWait(driver, timeout).until(EC.visibility_of_element_located(locator)).send_keys(text)

#element presenent if not print the exception   
def is_element_present(driver, locator, timeout=15):
    try:
        WebDriverWait(driver, timeout).until(EC.presence_of_element_located(locator))
        return True
    except:
        print(f"Element with locator {locator} not found within {timeout} seconds.")
        return False

def main():
    # Setup driver
    options = Options()
    options.add_argument("--disable-gpu")
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()),options=options)
    driver.get(url)
    wait = WebDriverWait(driver, 15)

    #check the people image is present
    if(is_element_present(driver, (By.XPATH, xpaths["PeopleImage"]))):
        print("People image is present") 
    else:   
        print("People image is not present")

    #click the set new client button
    wait_and_click(driver, (By.XPATH, xpaths["setupnewclient"]))

    #first name
    wait_and_send_keys(driver, (By.XPATH, xpaths["firstname"]), inputs["firstname"])

    #last name
    wait_and_send_keys(driver, (By.XPATH, xpaths["lastname"]), inputs["lastname"])

    #setup code
    wait_and_send_keys(driver, (By.XPATH, xpaths["setupcode"]), inputs["setupcode"])

    #click the continue button
    wait_and_click(driver, (By.XPATH, xpaths["continuebtn"]))
    
    #email id input
    wait_and_send_keys(driver, (By.XPATH, xpaths["emailIdInput"]), email)

    #signup button  
    wait_and_click(driver, (By.XPATH, xpaths["signin"]))

    # Generate OTP (ddMMyy)
    otp = datetime.now().strftime("%d%m%y")
    print("OTP:", otp)

    # Enter OTP in codeBox1..codeBox6
    for i, digit in enumerate(otp, start=1):
        box = wait.until(EC.element_to_be_clickable((By.ID, f"codeBox{i}")))
        box.send_keys(digit)
        sleep(0.1)   
    
if __name__ == "__main__":
    main()
