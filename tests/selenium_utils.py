import os
import time
import random
import inspect
import json
import tempfile

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.desired_capabilities import DesiredCapabilities
from selenium.webdriver.chrome.service import Service as ChromeService

min_delay = 10
default_delay = 20


def chrome_initialization(show=False):

    error = False
    os.environ["DBUS_SESSION_BUS_ADDRESS"] = "/dev/null"
    try:
        # For latest version
        # chrome_options.set_capability("loggingPrefs", {'performance': 'ALL'})
        # service = ChromeService('/usr/local/bin/chromedriver')
        if not show:
            # display = Display(visible=0, size=(800, 600))
            # display.start()
            display = "no display"
            chrome_options = webdriver.ChromeOptions()
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--headless")
            chrome_options.add_argument("--disable-dev-shm-usage")
            capabilities = DesiredCapabilities.CHROME
            capabilities["loggingPrefs"] = {"browser": "ALL"}
            # driver = webdriver.Chrome(executable_path='/usr/local/bin/chromedriver', options=chrome_options, desired_capabilities=capabilities)
            service = ChromeService(executable_path="./chromedriver.exe")
            driver = webdriver.Chrome(service=service, options=chrome_options)

        else:
            chrome_options = webdriver.ChromeOptions()
            chrome_options.add_argument("--disable-notifications")
            capabilities = DesiredCapabilities.CHROME
            capabilities["loggingPrefs"] = {"browser": "ALL"}
            # driver = webdriver.Chrome(executable_path='/usr/local/bin/chromedriver', options=chrome_options, desired_capabilities=capabilities)
            service = ChromeService(executable_path="./chromedriver.exe")
            driver = webdriver.Chrome(service=service, options=chrome_options)

    except WebDriverException as e:
        print(e)
        driver = ""
        if not show:
            display.stop()
        error = True

    if show:
        return (driver, error)
    else:
        return (driver, display, error)


def chrome_settings_initialization(show=False):

    error = False
    if not show:
        display = Display(visible=0, size=(800, 600))
        display.start()

    dirpath = tempfile.mkdtemp()
    os.environ["DBUS_SESSION_BUS_ADDRESS"] = "/dev/null"
    chrome_options = webdriver.ChromeOptions()
    chrome_options.add_argument("--no-sandbox")
    if not show:
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--disable-dev-shm-usage")
    prefs = {"download.default_directory": dirpath}
    chrome_options.add_experimental_option("prefs", prefs)
    try:
        capabilities = DesiredCapabilities.CHROME
        capabilities["loggingPrefs"] = {"browser": "ALL"}
        # chrome_options.set_capability("loggingPrefs", {'performance': 'ALL'})
        # service = ChromeService('/usr/local/bin/chromedriver')
        driver = webdriver.Chrome("/usr/local/bin/chromedriver")

    except WebDriverException:
        driver = ""
        if not show:
            display.stop()
        error = True

    if show:
        return (dirpath, driver, error)
    else:
        return (dirpath, driver, display, error)


# To write console log messages into a file
def read_console_messages(driver, testcase_name, console_file):
    _file = open(console_file, "a")
    for entry in driver.get_log("browser"):
        entry["test_case_name"] = testcase_name
        _file.write(json.dumps(entry) + "\n")
        time.sleep(0.2)
    _file.close()
    return driver