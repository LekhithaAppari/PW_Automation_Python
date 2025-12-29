"""
Excel Reader - Simple version
Reads test data from Excel files
"""
import os
from pathlib import Path
from openpyxl import load_workbook


class ExcelReader:
    """Read data from Excel files easily"""
    
    @staticmethod
    def read_client_data(excel_path: str):
        """
        Read all client data from Excel file
        
        How to use:
            data = ExcelReader.read_client_data("data/pw.xlsx")
            email = data["email"]
            name = data["firstname"]
        
        Args:
            excel_path: Path to your Excel file (like "data/pw.xlsx")
        
        Returns:
            Dictionary with all your data
        """
        # Find the Excel file
        if not excel_path.startswith('/'):  # If not full path
            project_folder = Path(__file__).parent.parent  # Go up to project root
            excel_path = os.path.join(project_folder, excel_path)
        
        # Check if file exists
        if not os.path.exists(excel_path):
            raise FileNotFoundError(f"Can't find Excel file: {excel_path}")
        
        # Open Excel file
        workbook = load_workbook(excel_path)
        sheet = workbook.worksheets[0]  # First sheet
        
        # Helper function to read one cell from column B
        def read_cell(row_number):
            value = sheet.cell(row=row_number, column=2).value  # Column B = 2
            if value is None:
                return ""
            return str(value).strip()
        
        # Read all data (Column B, different rows)
        data = {
            "firstname": read_cell(1),           # Row 1
            "lastname": read_cell(2),            # Row 2
            "setupcode": read_cell(3),           # Row 3
            "email": read_cell(4),               # Row 4 ← Most important!
            "organisationname": read_cell(5),    # Row 5
            "displayname": read_cell(6),         # Row 6
            "organisationindustry": read_cell(7),# Row 7
            "operatingregion": read_cell(8),     # Row 8
            "preferredtimezone": read_cell(9),   # Row 9
            "currentrevenue": read_cell(10),     # Row 10
            "currencydropdown": read_cell(11),   # Row 11
            "orgsize": read_cell(12),            # Row 12
            "performance": read_cell(13),        # Row 13
            "websiteurl": read_cell(14),         # Row 14
            "pivotemail": read_cell(15),         # Row 15
            "confirmpivotemail": read_cell(16),  # Row 16
            "pivotdepartment": read_cell(17),    # Row 17
            "pivotdesignation": read_cell(18),   # Row 18
            "pivotexperience": read_cell(19),    # Row 19
            "description": read_cell(20)         # Row 20
        }
        
        workbook.close()
        return data
    
    @staticmethod
    def read_one_cell(excel_path: str, row: int, column: int):
        """
        Read just one cell from Excel
        
        Example:
            email = ExcelReader.read_one_cell("data/pw.xlsx", 4, 2)
            # Gets email from Row 4, Column B (2)
        """
        # Find the Excel file
        if not excel_path.startswith('/'):
            project_folder = Path(__file__).parent.parent
            excel_path = os.path.join(project_folder, excel_path)
        
        # Open and read
        workbook = load_workbook(excel_path)
        sheet = workbook.worksheets[0]
        value = sheet.cell(row=row, column=column).value
        workbook.close()
        
        if value is None:
            return ""
        return str(value).strip()


# Quick shortcut function
def get_test_data(excel_file="data/pw.xlsx"):
    """
    Quick way to get test data
    
    Usage:
        data = get_test_data()
        email = data["email"]
    """
    return ExcelReader.read_client_data(excel_file)


def read_excel_values(excel_file="data/pw.xlsx"):
    """
    Alias for get_test_data for backward compatibility
    
    Usage:
        inputs = read_excel_values()
        email = inputs["email"]
        url = inputs.get("url", "default_url")
    """
    data = ExcelReader.read_client_data(excel_file)
    # Add url if not present (can be read from config instead)
    if "url" not in data:
        data["url"] = ""  # Will be read from config if needed
    return data