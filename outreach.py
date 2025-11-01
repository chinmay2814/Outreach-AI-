# /OutreachAI/outreach.py
import argparse
import sys
import csv
from datetime import datetime

# Import project modules
import file_parser
import ai_drafter
import gmail_service
import sheets_service

def confirm_action(prompt: str) -> bool:
    """Generic confirmation prompt."""
    reply = input(f"{prompt} [y/n]: ").lower().strip()
    return reply == 'y'

def handle_send(args):
    """Handles the 'send' command logic."""
    print("--- Starting OutreachAI: Send Mode ---")
    try:
        print(f"Reading resume from: {args.resume}")
        resume_text = file_parser.read_file(args.resume)

        print(f"Reading job description from: {args.jd}")
        jd_text = file_parser.read_file(args.jd)

        print("🤖 Drafting personalized email with Gemini AI...")
        email_body = ai_drafter.draft_email(resume_text, jd_text)
        
        subject = f"Aspiring Engineer | {args.company}"
        full_email_text = f"Subject: {subject}\n\nTo: {args.name} <{args.email}>\n\n---\n\n{email_body}"

        print("\n" + "="*50)
        print("📧 DRAFTED EMAIL PREVIEW 📧")
        print("="*50)
        print(full_email_text)
        print("="*50 + "\n")
        
        if args.dry_run:
            print("DRY RUN: Email will not be sent or logged.")
            return

        if confirm_action("Do you want to send this email?"):
            print("🚀 Sending email...")
            gmail_serv = gmail_service.get_gmail_service()
            if gmail_serv:
                gmail_service.send_email(gmail_serv, args.email, subject, email_body)
                
                print("📝 Logging to Google Sheet...")
                sheet = sheets_service.get_sheets_client()
                log_data = [
                    datetime.now().strftime("%Y-%m-%d"),
                    args.company,
                    args.name,
                    args.email,
                    "Sent Tier 1",
                    jd_text[:200].replace("\n", " ") + "...",
                    email_body
                ]
                sheets_service.log_entry(sheet, log_data)
                print("--- Process Complete ---")
        else:
            print("Aborted. Email not sent.")

    except (FileNotFoundError, ValueError, ConnectionError, RuntimeError) as e:
        print(f"\n❌ ERROR: {e}", file=sys.stderr)
        sys.exit(1)

def handle_batch(args):
    """Handles the 'batch' command logic."""
    print("--- Starting OutreachAI: Batch Mode ---")
    try:
        with open(args.csv, mode='r', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            contacts = list(reader)
        
        send_all = False
        for i, contact in enumerate(contacts):
            print(f"\n--- Processing Contact {i+1}/{len(contacts)}: {contact['contact_name']} at {contact['company_name']} ---")
            
            # Create a mock 'args' object for handle_send
            mock_args = argparse.Namespace(
                email=contact['email'],
                jd=contact['jd_path'],
                resume=args.resume, # Use the resume provided to the batch command
                company=contact['company_name'],
                name=contact['contact_name'],
                dry_run=False
            )
            
            try:
                resume_text = file_parser.read_file(mock_args.resume)
                jd_text = file_parser.read_file(mock_args.jd)
                email_body = ai_drafter.draft_email(resume_text, jd_text)
                subject = f"Aspiring Engineer | {mock_args.company}"

                print("\n" + "="*50)
                print(f"📧 DRAFT FOR: {mock_args.name} <{mock_args.email}> 📧")
                print("="*50)
                print(f"Subject: {subject}\n---\n{email_body}")
                print("="*50 + "\n")
                
                if not send_all:
                    choice = input("Send this email? (y)es / (n)o / (a)ll: ").lower().strip()
                    if choice == 'n':
                        print("Skipping.")
                        continue
                    if choice == 'a':
                        send_all = True
                
                print("🚀 Sending email...")
                gmail_serv = gmail_service.get_gmail_service()
                gmail_service.send_email(gmail_serv, mock_args.email, subject, email_body)
                
                print("📝 Logging to Google Sheet...")
                sheet = sheets_service.get_sheets_client()
                log_data = [
                    datetime.now().strftime("%Y-%m-%d"),
                    mock_args.company, mock_args.name, mock_args.email, "Sent Tier 1",
                    jd_text[:200].replace("\n", " ") + "...", email_body
                ]
                sheets_service.log_entry(sheet, log_data)

            except Exception as e:
                print(f"❌ ERROR processing {contact['email']}: {e}. Skipping.", file=sys.stderr)

    except FileNotFoundError:
        print(f"❌ ERROR: The CSV file '{args.csv}' was not found.", file=sys.stderr)
        sys.exit(1)

def handle_followup(args):
    """Handles the 'followup' command logic."""
    print("--- Starting OutreachAI: Follow-up Mode ---")
    try:
        sheet = sheets_service.get_sheets_client()
        print("🔍 Checking for applications needing a follow-up...")
        
        follow_ups = sheets_service.check_followups(sheet)

        if not follow_ups:
            print("✅ No applications currently need a follow-up. Great work!")
            return

        print(f"Found {len(follow_ups)} application(s) needing a follow-up.")
        
        gmail_serv = gmail_service.get_gmail_service()

        for record in follow_ups:
            contact_name = record.get('Contact Name', '').split(' ')[0] # Get first name
            email = record.get('Email Address')
            company = record.get('Company Name')
            row_index = record.get('Row Index') # Get the row index we stored

            if not all([contact_name, email, company, row_index]):
                print(f"Skipping invalid record: {record}")
                continue

            print(f"\n--- Follow-up for: {contact_name} at {company} ---")
            followup_body = ai_drafter.draft_followup(contact_name)
            subject = f"Re: Aspiring Engineer | {company}"
            
            print(f"Subject: {subject}\nTo: {email}\n---\n{followup_body}\n")
            
            if confirm_action("Send this follow-up?"):
                print("🚀 Sending follow-up...")
                gmail_service.send_email(gmail_serv, email, subject, followup_body)
                sheets_service.update_status(sheet, int(row_index), "Sent Follow-up")
            else:
                print("Skipped.")

    except (ConnectionError, RuntimeError) as e:
        print(f"\n❌ ERROR: {e}", file=sys.stderr)
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="OutreachAI: Automate your job application cold emails.")
    subparsers = parser.add_subparsers(dest="command", required=True, help="Available commands")

    # --- Send Command ---
    parser_send = subparsers.add_parser("send", help="Send a single personalized email.")
    parser_send.add_argument("--email", required=True, help="Recipient's email address.")
    parser_send.add_argument("--jd", required=True, help="Path to the job description file (.txt or .pdf).")
    parser_send.add_argument("--resume", required=True, help="Path to your resume file (.txt or .pdf).")
    parser_send.add_argument("--company", required=True, help="The target company name.")
    parser_send.add_argument("--name", required=True, help="The contact person's full name.")
    parser_send.add_argument("--dry-run", action="store_true", help="Draft the email but do not send or log it.")
    parser_send.set_defaults(func=handle_send)

    # --- Batch Command ---
    parser_batch = subparsers.add_parser("batch", help="Send emails in batch from a CSV file.")
    parser_batch.add_argument("--csv", required=True, help="Path to the contacts CSV file.")
    parser_batch.add_argument("--resume", required=True, help="Path to your resume file to be used for all contacts.")
    parser_batch.set_defaults(func=handle_batch)

    # --- Follow-up Command ---
    parser_followup = subparsers.add_parser("followup", help="Check for and send follow-up emails.")
    parser_followup.set_defaults(func=handle_followup)

    args = parser.parse_args()
    args.func(args)

if __name__ == "__main__":
    main()