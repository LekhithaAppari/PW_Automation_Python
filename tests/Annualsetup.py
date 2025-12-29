import os
import sys
import pytest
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
from utils.config_reader import ConfigReader
from utils.automation_utils import AutomationUtils
from utils.xpath_utils import XPathUtils
from utils.validate_quadrantnames import validate_quadrant_name_behavior
from utils.login import login
from utils.email_validation_utils import run_email_field_validations
        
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
        
        yield
    # Browser will NOT close automatically anymore
    print("\nTest completed. Browser will remain open.\n")
    
    def test_annual_setup_flow(self):
        # Load XPath configuration
        xpath_config_path = ConfigReader.get_property("xpathConfigPath")
        XPathUtils.load_xpaths(xpath_config_path)
        # Get email from configuration
        run_email_field_validations(self.driver, delay=0.5)
        emailid = ConfigReader.get_property("email")
        # Login and proceed with workflow
        login(self.driver)
        self.utils.safe_click(By.XPATH, XPathUtils.get("proceedbutton"))
        validate_quadrant_name_behavior(self)   
        

if __name__ == "__main__":
    pytest.main([__file__, "-v"])