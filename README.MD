# OutreachAI: AI-Powered Cold Email Automation

OutreachAI is a command-line tool that automates the process of sending personalized cold emails for job applications. It uses the Gemini API to draft emails based on your resume and a job description, sends them via Gmail, and tracks everything in a Google Sheet.

## Features

-   **AI-Powered Drafting**: Leverages the Gemini API to create personalized, context-aware emails.
-   **Gmail Integration**: Sends emails directly from your Gmail account.
-   **Google Sheets Tracking**: Logs every email sent for easy tracking of your application status.
-   **File Parsing**: Reads your resume and job descriptions from `.txt` or `.pdf` files.
-   **CLI Interface**: Manage everything from your terminal with simple commands.
-   **Safety First**: Includes a `--dry-run` mode to review emails before they are sent.
-   **Batch Sending**: Send emails to a list of contacts from a CSV file.
-   **Automated Follow-ups**: Scans your tracker and helps you send follow-up emails.

## Setup Instructions

### Step 1: Clone the Repository

```bash
git clone <your-repo-url>
cd OutreachAI