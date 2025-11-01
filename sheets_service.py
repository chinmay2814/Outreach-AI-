# /OutreachAI/sheets_service.py
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from config import GOOGLE_SHEET_ID, SHEET_NAME, FOLLOW_UP_DAYS
from datetime import datetime, timedelta

SCOPE = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive.file",
]
CREDS_FILE = "service_account.json"

def get_sheets_client():
    """
    Authenticates with the Google Sheets API using service account credentials.
    """
    try:
        creds = ServiceAccountCredentials.from_json_keyfile_name(CREDS_FILE, SCOPE)
        client = gspread.authorize(creds)
        return client.open_by_key(GOOGLE_SHEET_ID).worksheet(SHEET_NAME)
    except FileNotFoundError:
        raise FileNotFoundError(
            f"Error: The service account file '{CREDS_FILE}' was not found. "
            "Please follow the README to set it up."
        )
    except Exception as e:
        raise ConnectionError(f"Could not connect to Google Sheets. Check sharing permissions. Error: {e}")

def log_entry(worksheet, data: list):
    """
    Appends a new row of data to the Google Sheet.

    Args:
        worksheet: The authenticated gspread worksheet object.
        data: A list of values to be added as a row.
    """
    try:
        # Check if the sheet is empty to add headers
        if not worksheet.get_all_values():
            headers = [
                "Date Sent", "Company Name", "Contact Name", "Email Address",
                "Status", "Job Description Snippet", "Email Body Sent", "Notes", "Row Index"
            ]
            worksheet.append_row(headers)
        
        # Append the actual data row + its own index for easy updates later
        next_row_index = len(worksheet.get_all_values()) + 1
        data_to_append = data + ["", next_row_index] # Add empty notes and the row index
        worksheet.append_row(data_to_append)
        print("Successfully logged entry to Google Sheet.")
    except Exception as e:
        print(f"An error occurred while logging to Google Sheets: {e}")


def check_followups(worksheet):
    """
    Scans the sheet to find entries that need a follow-up.

    Returns:
        A list of dictionaries, where each dictionary represents a row
        that needs a follow-up.
    """
    try:
        records = worksheet.get_all_records()
        follow_up_list = []
        follow_up_threshold = datetime.now() - timedelta(days=FOLLOW_UP_DAYS)

        for record in records:
            # Skip if data is incomplete or status is not 'Sent Tier 1'
            if record.get("Status") != "Sent Tier 1" or not record.get("Date Sent"):
                continue

            try:
                sent_date = datetime.strptime(record["Date Sent"], "%Y-%m-%d")
                if sent_date < follow_up_threshold:
                    follow_up_list.append(record)
            except ValueError:
                print(f"Warning: Skipping row with invalid date format: {record.get('Date Sent')}")
                continue
        
        return follow_up_list
    except Exception as e:
        print(f"An error occurred while checking for follow-ups: {e}")
        return []

def update_status(worksheet, row_index: int, new_status: str):
    """
    Updates the 'Status' cell for a specific row.

    Args:
        worksheet: The authenticated gspread worksheet object.
        row_index: The row number to update (1-indexed).
        new_status: The new status string to write.
    """
    try:
        # Find the column index for "Status"
        headers = worksheet.row_values(1)
        status_col_index = headers.index("Status") + 1
        worksheet.update_cell(row_index, status_col_index, new_status)
        print(f"Updated status for row {row_index} to '{new_status}'.")
    except Exception as e:
        print(f"An error occurred while updating the sheet status: {e}")