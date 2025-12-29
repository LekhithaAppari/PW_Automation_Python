"""
Excel Reader - Simple version
Reads test data from Excel files
"""
import os
from pathlib import Path
from openpyxl import load_workbook
from openpyxl import Workbook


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
    
    @staticmethod
    def read_column_values(excel_path: str, column: int, start_row: int = 1, end_row: int = None):
        """
        Read all non-empty values from a column
        
        Example:
            emails = ExcelReader.read_column_values("data/frappe.xlsx", column=1, start_row=1)
            # Gets all emails from Column A starting from row 1
        
        Args:
            excel_path: Path to Excel file
            column: Column number (1 = A, 2 = B, etc.)
            start_row: Starting row (default: 1)
            end_row: Ending row (default: None, reads until empty)
        
        Returns:
            List of non-empty string values
        """
        # Find the Excel file
        if not excel_path.startswith('/'):
            project_folder = Path(__file__).parent.parent
            excel_path = os.path.join(project_folder, excel_path)
        
        if not os.path.exists(excel_path):
            raise FileNotFoundError(f"Can't find Excel file: {excel_path}")
        
        # Check if file is actually an Excel file
        if not excel_path.lower().endswith(('.xlsx', '.xlsm', '.xltx', '.xltm')):
            raise ValueError(f"File is not a valid Excel file: {excel_path}")
        
        # Check file size (empty or corrupted files)
        file_size = os.path.getsize(excel_path)
        if file_size == 0:
            raise ValueError(f"Excel file is empty: {excel_path}")
        
        # Open and read
        try:
            workbook = load_workbook(excel_path)
        except Exception as e:
            raise ValueError(f"Failed to open Excel file '{excel_path}'. File may be corrupted or not a valid Excel file. Error: {str(e)}")
        sheet = workbook.worksheets[0]
        
        values = []
        max_row = end_row if end_row else sheet.max_row
        
        for row in range(start_row, max_row + 1):
            value = sheet.cell(row=row, column=column).value
            if value is not None:
                value_str = str(value).strip()
                if value_str:  # Only add non-empty values
                    values.append(value_str)
        
        workbook.close()
        return values
    
    @staticmethod
    def read_rows(excel_path: str, start_row: int = 1, end_row: int = None, max_columns: int = None):
        """
        Read all rows from Excel file as a list of lists
        
        Example:
            rows = ExcelReader.read_rows("data/frappe.xlsx", start_row=2)
            # Returns: [['email1', 'key1', 'secret1'], ['email2', 'key2', 'secret2'], ...]
        
        Args:
            excel_path: Path to Excel file
            start_row: Starting row (default: 1)
            end_row: Ending row (default: None, reads until last row with data)
            max_columns: Maximum number of columns to read per row (default: None, reads all)
        
        Returns:
            List of rows, where each row is a list of cell values (as strings, empty strings for None)
        """
        # Find the Excel file
        if not excel_path.startswith('/'):
            project_folder = Path(__file__).parent.parent
            excel_path = os.path.join(project_folder, excel_path)
        
        if not os.path.exists(excel_path):
            raise FileNotFoundError(f"Can't find Excel file: {excel_path}")
        
        # Check if file is actually an Excel file
        if not excel_path.lower().endswith(('.xlsx', '.xlsm', '.xltx', '.xltm')):
            raise ValueError(f"File is not a valid Excel file: {excel_path}")
        
        # Check file size (empty or corrupted files)
        file_size = os.path.getsize(excel_path)
        if file_size == 0:
            raise ValueError(f"Excel file is empty: {excel_path}")
        
        # Open and read
        try:
            workbook = load_workbook(excel_path)
        except Exception as e:
            raise ValueError(f"Failed to open Excel file '{excel_path}'. File may be corrupted or not a valid Excel file. Error: {str(e)}")
        
        sheet = workbook.worksheets[0]
        
        rows = []
        max_row = end_row if end_row else sheet.max_row
        max_col = max_columns if max_columns else sheet.max_column
        
        for row_num in range(start_row, max_row + 1):
            row_data = []
            for col_num in range(1, max_col + 1):
                cell_value = sheet.cell(row=row_num, column=col_num).value
                # Convert to string, empty string if None
                if cell_value is None:
                    row_data.append("")
                else:
                    row_data.append(str(cell_value).strip())
            
            # Only add row if it has at least one non-empty cell
            if any(cell for cell in row_data):
                rows.append(row_data)
        
        workbook.close()
        return rows
    
    @staticmethod
    def update_cell_value(excel_path: str, email: str, api_key: str = None, api_secret: str = None, email_column: int = 1, api_key_column: int = 2, api_secret_column: int = 3, start_row: int = 2):
        """
        Update API key and/or API secret for a specific email in Excel file
        
        Args:
            excel_path: Path to Excel file
            email: Email address to find and update
            api_key: API key value to write (optional)
            api_secret: API secret value to write (optional)
            email_column: Column number for email (default: 1 = A)
            api_key_column: Column number for API key (default: 2 = B)
            api_secret_column: Column number for API secret (default: 3 = C)
            start_row: Starting row to search from (default: 2, skipping header)
        
        Returns:
            True if update was successful, False if email not found
        """
        # Find the Excel file
        if not excel_path.startswith('/'):
            project_folder = Path(__file__).parent.parent
            excel_path = os.path.join(project_folder, excel_path)
        
        if not os.path.exists(excel_path):
            raise FileNotFoundError(f"Can't find Excel file: {excel_path}")
        
        # Open and read
        try:
            workbook = load_workbook(excel_path)
        except Exception as e:
            raise ValueError(f"Failed to open Excel file '{excel_path}'. Error: {str(e)}")
        
        sheet = workbook.worksheets[0]
        
        # Find the row with matching email
        found = False
        for row_num in range(start_row, sheet.max_row + 1):
            cell_email = sheet.cell(row=row_num, column=email_column).value
            if cell_email and str(cell_email).strip().lower() == email.lower():
                # Found the email, update the API key and/or secret
                if api_key is not None:
                    sheet.cell(row=row_num, column=api_key_column).value = api_key
                if api_secret is not None:
                    sheet.cell(row=row_num, column=api_secret_column).value = api_secret
                found = True
                break
        
        if found:
            workbook.save(excel_path)
            workbook.close()
            return True
        else:
            workbook.close()
            return False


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