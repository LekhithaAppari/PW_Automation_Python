import os
import sys

# Add project root (pw-Automation) to sys.path for absolute imports
PROJECT_ROOT = os.path.dirname(os.path.dirname(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import openpyxl
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.edge.service import Service as EdgeService
import pytest

from utils.config_reader import ConfigReader
from utils.automation_utils import AutomationUtils
from utils.xpath_utils import XPathUtils
from utils.validate_textfield import validate_quadrant_name_behavior


class TestAnnualSetup:
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup method that runs before each test"""
        browser_type = ConfigReader.get_property("browser")
        
        if browser_type.lower() == "chrome":
            self.driver = webdriver.Chrome()
        elif browser_type.lower() == "edge":
            self.driver = webdriver.Edge()
        else:
            raise ValueError(f"Unsupported browser type: {browser_type}")
        
        self.driver.maximize_window()
        
        url = ConfigReader.get_property("url")
        print(f"Opening URL: {url}")
        self.driver.get(url)
        
        self.utils = AutomationUtils(self.driver)
        
        yield  # Test runs here
    
    def test_annual_setup_flow(self):
        # Load XPath configuration
        xpath_config_path = ConfigReader.get_property("xpathConfigPath")
        XPathUtils.load_xpaths(xpath_config_path)
        
        # Read email from Excel
        excel_path = ConfigReader.get_property("path")
        workbook = openpyxl.load_workbook(excel_path)
        sheet = workbook["Annual setup"]  # or workbook.worksheets[0]
        
        quadrantname1 = sheet.cell(row=1, column=2).value
        quadrantname2 = sheet.cell(row=2, column=2).value
        quadrantname3 = sheet.cell(row=3, column=2).value
        quadrantname4 = sheet.cell(row=4, column=2).value
        
        # Get email from configuration
        email = ConfigReader.get_property("email")
        workbook.close()
        
        # Login with email
        self.utils.enter_text(By.XPATH, XPathUtils.get("emailIdInput"), email)
        self.utils.safe_click(By.XPATH, XPathUtils.get("loginbutton"))
        
        # Generate OTP based on current date (ddMMyy format)
        otp = datetime.now().strftime("%d%m%y")
        
        # Enter OTP in individual fields
        for i, digit in enumerate(otp):
            field_id = f"codeBox{i + 1}"
            self.utils.enter_text(By.ID, field_id, digit)
        
        # Proceed with workflow
        self.utils.safe_click(By.XPATH, XPathUtils.get("proceedbutton"))
        validate_quadrant_name_behavior(self)

        
if __name__ == "__main__":
    pytest.main([__file__, "-v"])
    input("\nTest run finished. Press Enter to close the browser and exit...\n")