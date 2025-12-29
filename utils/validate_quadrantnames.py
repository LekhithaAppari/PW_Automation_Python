import time
from selenium.webdriver.common.by import By
from utils.xpath_utils import XPathUtils
from time import sleep

def validate_quadrant_name_behavior(testcase):
    empty_error_msg = "Quadrant names cannot be empty"       # <-- UPDATE FROM EXCEL
    duplicate_error_msg = "Quadrant names should be unique"  # <-- UPDATE FROM EXCEL
    next_button_xpath = XPathUtils.get("nextbutton")

    # values to use when fields are valid
    valid_values = [
        ("quadrantname1", "Revenue Growth"),
        ("quadrantname2", "Learning & People"),
        ("quadrantname3", "Internal Processes"),
        ("quadrantname4", "Financial / profitability"),
    ]

    # Helper: fill each and add a short sleep to make input process slower/more reliable
    def slow_fill_quadrant_fields(testcase, values, delay=0.7):
        for field_key, value in values:
            testcase.utils.clear_and_enter_text(By.XPATH, XPathUtils.get(field_key), value)
            print(f"Filled {field_key} with '{value}'\n")
            time.sleep(delay)  # slow it down between entries
    slow_fill_quadrant_fields(testcase, valid_values, 0.7)

    #clearing any one field to check the empty error message
    testcase.utils.safe_click(By.XPATH, XPathUtils.get("quadrantname1"))
    testcase.utils.click_and_clear_text_field(By.XPATH, XPathUtils.get("quadrantname1"))
    testcase.utils.safe_click(By.XPATH, XPathUtils.get("next"))
    # Wait for error message to appear with a brief delay
    sleep(1)
    try:
        testcase.utils.wait_for_element_presence(By.XPATH, XPathUtils.get("emptyquadranterror"))
        error_on_page = testcase.utils.get_text(By.XPATH, XPathUtils.get("emptyquadranterror"))
    except Exception as e:
        print(f"Error waiting for empty quadrant error: {e}")
        error_on_page = None
    print("Error displayed for empty quadrant:", error_on_page)
    if error_on_page == empty_error_msg:
        print(f"[EMPTY] error matched.\n"
              f"Expected: {empty_error_msg!r}\n"
              f"Actual:   {error_on_page!r}")
    else:
        print(f"[EMPTY] error mismatch.\n"
              f"Expected: {empty_error_msg!r}\n"
              f"Actual:   {error_on_page!r}")
    
    # make Quadrant 2 same as Quadrant 3 on purpose
    testcase.utils.safe_click(By.XPATH, XPathUtils.get("quadrantname1"))
    testcase.utils.clear_and_enter_text(By.XPATH, XPathUtils.get("quadrantname1"), "revenue")
    testcase.utils.safe_click(By.XPATH, XPathUtils.get("quadrantname2"))
    testcase.utils.clear_and_enter_text(By.XPATH, XPathUtils.get("quadrantname2"), "FinancialANDGrowth")
    testcase.utils.safe_click(By.XPATH, XPathUtils.get("quadrantname3"))
    testcase.utils.clear_and_enter_text(By.XPATH, XPathUtils.get("quadrantname3"), "FinancialANDGrowth")
    testcase.utils.safe_click(By.XPATH, XPathUtils.get("quadrantname4"))
    testcase.utils.clear_and_enter_text(By.XPATH, XPathUtils.get("quadrantname4"), "Growth")
    print("Made quadrantname2 same as quadrantname1 to test duplicate rule")
    testcase.utils.safe_click(By.XPATH,XPathUtils.get("next"))
    print("Clicked Next after aading same names for 2 quadrants to test duplicate rule")
    
    # Wait for error message to appear with a brief delay
    sleep(1)
    try:
        testcase.utils.wait_for_element_presence(By.XPATH, XPathUtils.get("samequadranterror"))
        error_on_page = testcase.utils.get_text(By.XPATH, XPathUtils.get("samequadranterror"))
    except Exception as e:
        print(f"Error waiting for duplicate quadrant error: {e}")
        error_on_page = None
    print("Error displayed for duplicate quadrant:", error_on_page)
    if error_on_page == duplicate_error_msg:
        print(f"[DUPLICATE] error matched.\n"
              f"Expected: {duplicate_error_msg!r}\n"
              f"Actual:   {error_on_page!r}")
    else:
        print(f"[DUPLICATE] error mismatch.\n"
              f"Expected: {duplicate_error_msg!r}\n"
              f"Actual:   {error_on_page!r}")                           
    
    

    for field_key, value in valid_values:
        testcase.utils.clear_and_enter_text(By.XPATH, XPathUtils.get(field_key), value)
        print("Refilled {field_key} with '{value}' for happy-path\n")

    testcase.utils.safe_click(By.XPATH, next_button_xpath)
    print("Clicked Next with all unique valid quadrant names (happy path)")
    # here you can add an assertion for next page if needed


if __name__ == "__main__":
    print(
        "\nThis module is meant to be executed via the pytest suite so it can reuse the "
        "browser instance created in the tests. Run:\n\n"
        "    pytest -s tests/tests/Annualsetup.py -k test_annual_setup_flow\n\n"
        "to stream the print statements above into your terminal.\n"
    )