# client_creation.py
"""
Translation of Java ClientCreation -> Python test using Selenium + openpyxl.
Assumes:
 - helper.AutomationUtils exists (your helper.py)
 - You either have a config_reader.py with get_property(key) OR a config.ini in the same folder.
 - You either have an xpath_utils module with load_xpaths(path) and get(key) OR you provide a JSON/INI file.
"""

import time
from datetime import datetime
from typing import Optional

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.edge.service import Service as EdgeService

# Excel reader
from openpyxl import load_workbook

# Attempt to import your helper + utilities; provide simple fallbacks if missing
try:
    from utils import helpers
except Exception as e:
    raise ImportError("Could not import AutomationUtils from helper.py. Make sure helper.py is on PYTHONPATH.") from e

# ConfigReader fallback: try import config_reader.get_property, otherwise read config.ini
try:
    import config_reader  # expected to provide get_property('key')
    get_property = lambda k: config_reader.get_property(k)
except Exception:
    import configparser
    _cfg = configparser.ConfigParser()
    _cfg.read("config.ini")

    def get_property(key: str) -> Optional[str]:
        # try default section then top-level
        for sec in _cfg.sections():
            if key in _cfg[sec]:
                return _cfg[sec][key]
        return _cfg.defaults().get(key)

# XPathUtils fallback: expects load_xpaths(path) and get(key)
try:
    import utils  # expected functions: load_xpaths(path), get(key)
    load_xpaths = xpath_utils.load_xpaths
    xpath_get = xpath_utils.get
except Exception:
    import json, os

    _xpaths = {}

    def load_xpaths(path: str):
        nonlocal_load = globals()
        if path is None:
            return
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                try:
                    data = json.load(f)
                except Exception:
                    # allow simple key=value lines
                    data = {}
                    for ln in f:
                        if "=" in ln:
                            k, v = ln.split("=", 1)
                            data[k.strip()] = v.strip()
                globals()["_xpaths"].clear()
                globals()["_xpaths"].update(data)
        else:
            # no-op if not present
            return

    def xpath_get(key: str) -> Optional[str]:
        return _xpaths.get(key)


class ClientCreation:
    def __init__(self, browser: Optional[str] = None):
        # read config for browser + url
        self.browser = browser or get_property("browser") or "chrome"
        self.url = get_property("url") or "https://pw.lykkeworks.com/signin"
        self.driver = None
        self.utils: Optional[AutomationUtils] = None

    def set_up(self):
        browser_type = (self.browser or "chrome").lower()
        if "chrome" in browser_type:
            self.driver = webdriver.Chrome(service=ChromeService())
        elif "edge" in browser_type:
            self.driver = webdriver.Edge(service=EdgeService())
        else:
            raise ValueError(f"Unsupported browser type: {self.browser}")

        self.driver.maximize_window()
        self.driver.get(self.url)
        # instantiate your AutomationUtils (helper.py)
        self.utils = AutomationUtils(self.driver)

    def read_excel(self, excel_path: str):
        wb = load_workbook(excel_path)
        sheet = wb.worksheets[0]

        # mapping the same rows/cols as Java (row index starts at 1 in openpyxl)
        def cell(r, c=2):
            # r = 1-based row, c = 1-based column. Java used getCell(1) -> column B
            val = sheet.cell(row=r, column=c).value
            return "" if val is None else str(val)

        data = {
            "firstname": cell(1),
            "lastname": cell(2),
            "setupcode": cell(3),
            "email": cell(4),
            "organisationname": cell(5),
            "displayname": cell(6),
            "organisationindustry": cell(7),
            "operatingregion": cell(8),
            "preferredtimezone": cell(9),
            "currentrevenue": cell(10),
            "currencydropdown": cell(11),
            "orgsize": cell(12),
            "performance": cell(13),
            "websiteurl": cell(14),
            "pivotemail": cell(15),
            "confirmpivotemail": cell(16),
            "pivotdepartment": cell(17),
            "pivotdesignation": cell(18),
            "pivotexperience": cell(19),
            "description": cell(20),
        }
        wb.close()
        return data

    def client_creation(self):
        if not self.utils:
            raise RuntimeError("Call set_up() before client_creation()")

        xpath_config_path = get_property("xpathConfigPath")
        if xpath_config_path:
            load_xpaths(xpath_config_path)

        excel_path = get_property("path")
        if not excel_path:
            raise RuntimeError("Excel path not configured in config (key: path)")

        data = self.read_excel(excel_path)

        u = self.utils
        X = xpath_get  # alias

        # Waits similar to Java: presence checks
        u.wait_for_element_presence((By.XPATH, X("PeopleImage")))
        u.wait_for_element_presence((By.XPATH, X("pwlogo")))
        u.wait_for_element_presence((By.XPATH, X("loginwithgoogle")))
        u.wait_for_element_presence((By.XPATH, X("loginwithmicrosoft")))

        u.wait_and_click((By.XPATH, X("setupnewclient")))
        u.wait_and_send_keys((By.XPATH, X("firstname")), data["firstname"])
        u.wait_and_send_keys((By.XPATH, X("lastname")), data["lastname"])
        u.wait_and_send_keys((By.XPATH, X("setupcode")), data["setupcode"])
        u.wait_and_click((By.XPATH, X("continuebtn")))
        u.wait_and_send_keys((By.XPATH, X("emailIdInput")), data["email"])
        u.wait_and_click((By.XPATH, X("signin")))

        # OTP filling
        otp = datetime.now().strftime("%d%m%y")
        for i, ch in enumerate(otp, start=1):
            field_id = f"codeBox{i}"
            u.wait_and_send_keys((By.ID, field_id), ch)

        u.clear_and_enter_text((By.XPATH, X("organisationame")), data["organisationname"])
        u.clear_and_enter_text((By.XPATH, X("displayname")), data["displayname"])
        u.clear_and_enter_button((By.XPATH, X("organisationdropdown")), data["organisationindustry"])
        u.clear_and_enter_button((By.XPATH, X("operatingregiondropdown")), data["operatingregion"])
        u.clear_and_enter_button((By.XPATH, X("preferredtimedropdown")), data["preferredtimezone"])
        u.wait_and_send_keys((By.XPATH, X("currentrevenue")), data["currentrevenue"])
        u.clear_and_enter_button((By.XPATH, X("currencydropdown")), data["currencydropdown"])

        # Org size mapping (kept same logic)
        orgsize = (data["orgsize"] or "").strip().lower()
        if orgsize == "0-250":
            u.wait_and_click((By.XPATH, X("250button")))
        elif orgsize == "251-500":
            u.wait_and_click((By.XPATH, X("2500button")))
        elif orgsize == "501-1000":
            u.wait_and_click((By.XPATH, X("2500+button")))

        # Performance cycle mapping
        perf = (data["performance"] or "").strip().lower()
        if perf == "january":
            u.wait_and_click((By.XPATH, X("januarybutton")))
        elif perf == "april":
            u.wait_and_click((By.XPATH, X("aprilbutton")))
        elif perf == "july":
            u.wait_and_click((By.XPATH, X("julybutton")))
        elif perf == "october":
            u.wait_and_click((By.XPATH, X("octoberbutton")))

        u.wait_and_click((By.XPATH, X("nextbutton")))

        u.clear_and_enter_text((By.XPATH, X("websiteurl")), data["websiteurl"])
        u.clear_and_enter_text((By.XPATH, X("pivotemail")), data["pivotemail"])
        u.clear_and_enter_text((By.XPATH, X("confirmpivotemail")), data["confirmpivotemail"])
        u.clear_and_enter_text((By.XPATH, X("pivotdepartment")), data["pivotdepartment"])
        u.clear_and_enter_text((By.XPATH, X("pivotdesignation")), data["pivotdesignation"])
        u.clear_and_enter_text((By.XPATH, X("pivotexperience")), data["pivotexperience"])

        # Press through a sequence of next buttons (mirrors Java)
        u.wait_and_click((By.XPATH, X("nextbutton")))
        u.wait_and_click((By.XPATH, X("nextbutton")))
        u.wait_and_click((By.XPATH, X("nextbutton")))
        u.wait_and_click((By.XPATH, X("nextbutton")))

        # Optional waits
        aianim = X("aianimation")
        if aianim:
            u.wait_for_invisibility((By.XPATH, aianim), 120)

        desc = X("description")
        if desc:
            u.wait_and_send_keys((By.XPATH, desc), data["description"])

        u.wait_and_click((By.XPATH, X("nextbutton")))
        u.wait_and_click((By.XPATH, X("completesetup")))
        u.safe_click((By.XPATH, X("userprofileicon")))
        u.safe_click((By.XPATH, X("logout")))

    def teardown(self):
        if self.driver:
            try:
                self.driver.quit()
            except Exception:
                pass


if __name__ == "__main__":
    test = ClientCreation()
    try:
        test.set_up()
        test.client_creation()
    except Exception as exc:
        print("Test failed:", exc)
        raise
    finally:
        test.teardown()
