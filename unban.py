Here's a comprehensive WhatsApp appeal management system that includes email integration and number verification features:

```python
"""
WhatsApp Ban Appeal Manager
Legitimate tool for managing WhatsApp ban appeals with proper contact information
"""

import json
import datetime
import time
import requests
import re
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, List, Optional, Tuple
import csv

class WhatsAppAppealManager:
    def __init__(self):
        self.appeals_file = "whatsapp_appeals.json"
        self.contacts_file = "contacts.csv"
        self.config_file = "config.json"
        self.load_config()
        
    def load_config(self):
        """Load configuration including user email"""
        default_config = {
            "user_email": "unbanemmanuel8@gmail.com",  # Replace with your email
            "backup_email": "webpro551@gmail.com",  # Replace with backup
            "whatsapp_support_email": "support@support.whatsapp.com",
            "appeal_cooldown_days": 7,
            "max_appeals_per_number": 3
        }
        
        try:
            with open(self.config_file, 'r') as f:
                self.config = json.load(f)
        except FileNotFoundError:
            self.config = default_config
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
    
    def verify_phone_number(self, phone_number: str) -> Dict:
        """Verify phone number format and validity"""
        # Remove any non-digit characters
        cleaned = re.sub(r'\D', '', phone_number)
        
        # Basic validation
        if not cleaned:
            return {"valid": False, "error": "Invalid phone number"}
        
        # Check length (typical phone number lengths)
        if len(cleaned) < 10 or len(cleaned) > 15:
            return {"valid": False, "error": "Invalid phone number length"}
        
        # Format for display
        formatted = f"+{cleaned}" if not cleaned.startswith('+') else cleaned
        
        return {
            "valid": True,
            "cleaned": cleaned,
            "formatted": formatted,
            "country_code": cleaned[:3] if len(cleaned) > 10 else None
        }
    
    def check_number_status(self, phone_number: str) -> Dict:
        """
        Check if a number appears to be banned by checking public WhatsApp links
        This is a LEGITIMATE check using WhatsApp's public API
        """
        verification = self.verify_phone_number(phone_number)
        if not verification["valid"]:
            return {"status": "invalid", "error": verification["error"]}
        
        try:
            # This is a legitimate check using WhatsApp's click-to-chat feature
            whatsapp_url = f"https://wa.me/{verification['cleaned']}"
            
            response = requests.get(
                whatsapp_url,
                headers={
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                },
                timeout=10,
                allow_redirects=True
            )
            
            # Analyze response
            if response.status_code == 200:
                if "This phone number is not available on WhatsApp" in response.text:
                    return {
                        "status": "likely_banned_or_invalid",
                        "url": whatsapp_url,
                        "suggestion": "This number may be banned or not registered"
                    }
                elif "Continue to Chat" in response.text:
                    return {
                        "status": "active",
                        "url": whatsapp_url,
                        "message": "Number appears to be active on WhatsApp"
                    }
                else:
                    return {
                        "status": "unknown",
                        "url": whatsapp_url,
                        "message": "Unable to determine status from response"
                    }
            else:
                return {
                    "status": "error",
                    "url": whatsapp_url,
                    "error": f"HTTP {response.status_code}"
                }
                
        except requests.RequestException as e:
            return {
                "status": "error",
                "error": str(e),
                "suggestion": "Check internet connection and try again"
            }
    
    def generate_appeal_email(self, phone_number: str, ban_reason: str, 
                            additional_info: str = "") -> Dict:
        """Generate a professional appeal email for WhatsApp support"""
        
        verification = self.verify_phone_number(phone_number)
        if not verification["valid"]:
            return {"success": False, "error": verification["error"]}
        
        # Generate appeal ID
        appeal_id = f"WA-{datetime.datetime.now().strftime('%Y%m%d')}-{verification['cleaned'][-6:]}"
        
        # Create email template
        subject = f"Appeal for WhatsApp Account - {verification['formatted']} - {appeal_id}"
        
        body = f"""Dear WhatsApp Support Team,

I am writing to appeal the ban/restriction on my WhatsApp account associated with phone number: {verification['formatted']}

Appeal ID: {appeal_id}
Date: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
User Email: {self.config['user_email']}
Backup Email: {self.config['backup_email']}

Reason for Appeal:
{ban_reason}

Additional Information:
{additional_info if additional_info else 'No additional information provided'}

I believe this action may have been taken due to:
1. Possible misunderstanding or automated system error
2. Unintentional violation of terms
3. Account compromise (if applicable)

Steps I've taken:
- Reviewed WhatsApp Terms of Service and Privacy Policy
- Ensured my device and WhatsApp are updated to latest version
- Removed any unauthorized third-party applications
- Secured my account with two-step verification

I value my WhatsApp account and the connections I've made. I assure you that I will:
1. Strictly adhere to WhatsApp's Terms of Service
2. Not use unauthorized modifications or third-party apps
3. Maintain respectful communication with all contacts
4. Report any suspicious activity immediately

Could you please:
1. Review my account status
2. Provide details about the specific violation (if possible)
3. Consider reinstating my account with a warning if this was a first offense

Thank you for your time and consideration. I look forward to your response.

Sincerely,
{self.config['user_email']}
Phone: {verification['formatted']}
Appeal ID: {appeal_id}
"""
        
        return {
            "success": True,
            "appeal_id": appeal_id,
            "subject": subject,
            "body": body,
            "to_email": self.config['whatsapp_support_email'],
            "from_email": self.config['user_email'],
            "phone_number": verification['formatted'],
            "timestamp": datetime.datetime.now().isoformat()
        }
    
    def save_appeal(self, phone_number: str, ban_reason: str, 
                   appeal_data: Dict, status: str = "pending") -> None:
        """Save appeal to JSON file"""
        
        appeal_record = {
            'appeal_id': appeal_data['appeal_id'],
            'phone_number': phone_number,
            'ban_reason': ban_reason,
            'email_subject': appeal_data['subject'],
            'email_body': appeal_data['body'],
            'status': status,
            'date_submitted': datetime.datetime.now().isoformat(),
            'user_email': self.config['user_email'],
            'last_checked': None,
            'attempts': 1
        }
        
        try:
            with open(self.appeals_file, 'r') as f:
                appeals = json.load(f)
        except FileNotFoundError:
            appeals = []
        
        appeals.append(appeal_record)
        
        with open(self.appeals_file, 'w') as f:
            json.dump(appeals, f, indent=2, ensure_ascii=False)
        
        # Also save to CSV for easy viewing
        self.save_to_csv(appeal_record)
    
    def save_to_csv(self, appeal_record: Dict):
        """Save appeal to CSV file"""
        file_exists = False
        try:
            with open(self.contacts_file, 'r') as f:
                file_exists = True
        except FileNotFoundError:
            pass
        
        with open(self.contacts_file, 'a', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=[
                'appeal_id', 'phone_number', 'ban_reason', 'status',
                'date_submitted', 'user_email', 'attempts'
            ])
            
            if not file_exists:
                writer.writeheader()
            
            writer.writerow({
                'appeal_id': appeal_record['appeal_id'],
                'phone_number': appeal_record['phone_number'],
                'ban_reason': appeal_record['ban_reason'][:100],  # Truncate if too long
                'status': appeal_record['status'],
                'date_submitted': appeal_record['date_submitted'],
                'user_email': appeal_record['user_email'],
                'attempts': appeal_record['attempts']
            })
    
    def send_email_via_smtp(self, appeal_data: Dict, smtp_config: Dict) -> bool:
        """
        Send appeal email via SMTP
        Requires SMTP configuration (Gmail, Outlook, etc.)
        """
        try:
            msg = MIMEMultipart()
            msg['From'] = smtp_config.get('from_email', self.config['user_email'])
            msg['To'] = appeal_data['to_email']
            msg['Subject'] = appeal_data['subject']
            msg.attach(MIMEText(appeal_data['body'], 'plain'))
            
            with smtplib.SMTP(smtp_config['smtp_server'], smtp_config['smtp_port']) as server:
                server.starttls()
                server.login(smtp_config['username'], smtp_config['password'])
                server.send_message(msg)
            
            return True
            
        except Exception as e:
            print(f"Error sending email: {e}")
            return False
    
    def display_appeal_instructions(self, appeal_data: Dict):
        """Display instructions for manual appeal submission"""
        print("\n" + "="*60)
        print("WHATSAPP APPEAL GENERATED SUCCESSFULLY!")
        print("="*60)
        print(f"\nAppeal ID: {appeal_data['appeal_id']}")
        print(f"Phone Number: {appeal_data['phone_number']}")
        print(f"\nTo submit your appeal:")
        print("1. Go to: https://support.whatsapp.com/")
        print("2. Click 'Contact Us'")
        print("3. Select 'Ban Appeal' or 'Account Issues'")
        print("4. Use the following information:")
        
        print("\n" + "-"*60)
        print("EMAIL TEMPLATE (Copy and paste):")
        print("-"*60)
        print(f"\nTo: {appeal_data['to_email']}")
        print(f"Subject: {appeal_data['subject']}")
        print(f"\nBody:\n{appeal_data['body']}")
        print("-"*60)
        
        print("\nAlternative methods:")
        print("• Twitter/X: @WhatsApp")
        print("• Facebook: @WhatsApp")
        print("• In-app support (if partially accessible)")
    
    def check_existing_appeals(self, phone_number: str) -> List[Dict]:
        """Check if appeals already exist for this number"""
        try:
            with open(self.appeals_file, 'r') as f:
                appeals = json.load(f)
            
            number_appeals = [
                appeal for appeal in appeals 
                if appeal['phone_number'] == phone_number
            ]
            
            return number_appeals
            
        except FileNotFoundError:
            return []
    
    def update_config_email(self, new_email: str):
        """Update user email in configuration"""
        if self.validate_email(new_email):
            self.config['user_email'] = new_email
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
            return True
        return False
    
    @staticmethod
    def validate_email(email: str) -> bool:
        """Basic email validation"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None

def main():
    print("="*60)
    print("WHATSAPP BAN APPEAL MANAGER")
    print("="*60)
    print(f"Version: 1.0 | For legitimate appeal assistance only")
    print()
    
    manager = WhatsAppAppealManager()
    
    # Check current email
    print(f"Current email: {manager.config['user_email']}")
    change_email = input("Change email? (y/n): ").lower()
    
    if change_email == 'y':
        new_email = input("Enter your email: ")
        backup_email = input("Enter backup email: ")
        
        if manager.validate_email(new_email):
            manager.config['user_email'] = new_email
        if manager.validate_email(backup_email):
            manager.config['backup_email'] = backup_email
        
        with open(manager.config_file, 'w') as f:
            json.dump(manager.config, f, indent=2)
    
    while True:
        print("\n" + "="*60)
        print("MAIN MENU")
        print("="*60)
        print("1. Check Phone Number Status")
        print("2. Generate WhatsApp Appeal")
        print("3. View Previous Appeals")
        print("4. Update Contact Information")
        print("5. Export Appeals to CSV")
        print("6. Exit")
        
        choice = input("\nSelect option (1-6): ").strip()
        
        if choice == '1':
            print("\n--- CHECK PHONE NUMBER STATUS ---")
            phone = input("Enter phone number (with country code): ").strip()
            
            print("\nChecking status...")
            status = manager.check_number_status(phone)
            
            print(f"\nStatus: {status['status']}")
            if 'message' in status:
                print(f"Message: {status['message']}")
            if 'url' in status:
                print(f"WhatsApp Link: {status['url']}")
            if 'error' in status:
                print(f"Error: {status['error']}")
            if 'suggestion' in status:
                print(f"Suggestion: {status['suggestion']}")
        
        elif choice == '2':
            print("\n--- GENERATE WHATSAPP APPEAL ---")
            phone = input("Enter banned phone number: ").strip()
            
            # Check existing appeals
            existing = manager.check_existing_appeals(phone)
            if existing:
                print(f"\n⚠️  Found {len(existing)} previous appeal(s) for this number:")
                for appeal in existing[-3:]:  # Show last 3 appeals
                    print(f"  • {appeal['date_submitted']} - {appeal['status']}")
                
                continue_anyway = input("\nGenerate new appeal anyway? (y/n): ").lower()
                if continue_anyway != 'y':
                    continue
            
            print("\nCommon ban reasons:")
            print("1. Using unofficial WhatsApp version")
            print("2. Spam or bulk messaging")
            print("3. Violating community guidelines")
            print("4. Account reported multiple times")
            print("5. Automated behavior detected")
            print("6. Other (specify)")
            
            reason_choice = input("\nSelect reason (1-6) or describe: ").strip()
            
            reason_map = {
                '1': 'Using unofficial WhatsApp version (GBWhatsApp, WhatsApp Plus, etc.)',
                '2': 'Accidental spam or bulk messaging',
                '3': 'Possible violation of community guidelines',
                '4': 'Account may have been falsely reported',
                '5': 'Automated behavior possibly detected',
                '6': 'Unknown reason - requires investigation'
            }
            
            ban_reason = reason_map.get(reason_choice, reason_choice)
            
            additional_info = input("\nAdditional information (optional): ").strip()
            
            print("\nGenerating appeal...")
            appeal_data = manager.generate_appeal_email(phone, ban_reason, additional_info)
            
            if appeal_data['success']:
                manager.save_appeal(phone, ban_reason, appeal_data)
                manager.display_appeal_instructions(appeal_data)
                
                # Option to send via SMTP
                send_email = input("\nSend email via SMTP? (Requires configuration) (y/n): ").lower()
                if send_email == 'y':
                    print("\nSMTP Configuration needed:")
                    print("Please edit config.json or use your email client manually")
            
            else:
                print(f"Error: {appeal_data['error']}")
        
        elif choice == '3':
            print("\n--- PREVIOUS APPEALS ---")
            try:
                with open(manager.appeals_file, 'r') as f:
                    appeals = json.load(f)
                
                if not appeals:
                    print("No appeals found.")
                else:
                    for i, appeal in enumerate(appeals[-10:], 1):  # Show last 10
                        print(f"\n{i}. {appeal['appeal_id']}")
                        print(f"   Phone: {appeal['phone_number']}")
                        print(f"   Date: {appeal['date_submitted'][:10]}")
                        print(f"   Status: {appeal['status']}")
                        print(f"   Email: {appeal['user_email']}")
            
            except FileNotFoundError:
                print("No appeals file found.")
        
        elif choice == '4':
            print("\n--- UPDATE CONTACT INFORMATION ---")
            print(f"Current email: {manager.config['user_email']}")
            print(f"Backup email: {manager.config['backup_email']}")
            
            new_email = input("\nNew primary email (press Enter to keep): ").strip()
            new_backup = input("New backup email (press Enter to keep): ").strip()
            
            if new_email and manager.validate_email(new_email):
                manager.config['user_email'] = new_email
            
            if new_backup and manager.validate_email(new_backup):
                manager.config['backup_email'] = new_backup
            
            with open(manager.config_file, 'w') as f:
                json.dump(manager.config, f, indent=2)
            
            print("Contact information updated!")
        
        elif choice == '5':
            print("\n--- EXPORT APPEALS ---")
            try:
                with open(manager.appeals_file, 'r') as f:
                    appeals = json.load(f)
                
                export_file = f"whatsapp_appeals_export_{datetime.datetime.now().strftime('%Y%m%d')}.csv"
                
                with open(export_file, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.DictWriter(f, fieldnames=[
                        'appeal_id', 'phone_number', 'ban_reason', 'status',
                        'date_submitted', 'user_email', 'attempts'
                    ])
                    writer.writeheader()
                    writer.writerows([
                        {k: appeal.get(k, '') for k in [
                            'appeal_id', 'phone_number', 'ban_reason', 'status',
                            'date_submitted', 'user_email', 'attempts'
                        ]} for appeal in appeals
                    ])
                
                print(f"Exported {len(appeals)} appeals to {export_file}")
                
            except FileNotFoundError:
                print("No appeals to export.")
        
        elif choice == '6':
            print("\nThank you for using WhatsApp Appeal Manager!")
            print("Remember: Always follow WhatsApp's Terms of Service.")
            break
        
        else:
            print("Invalid option. Please try again.")
        
        input("\nPress Enter to continue...")

if __name__ == "__main__":
    # Create necessary files if they don't exist
    for filename in ["whatsapp_appeals.json", "contacts.csv", "config.json"]:
        try:
            with open(filename, 'r'):
                pass
        except FileNotFoundError:
            if filename == "config.json":
                with open(filename, 'w') as f:
                    json.dump({
                        "user_email": "your-email@example.com",
                        "backup_email": "backup-email@example.com",
                        "whatsapp_support_email": "support@support.whatsapp.com",
                        "appeal_cooldown_days": 7,
                        "max_appeals_per_number": 3
                    }, f, indent=2)
            else:
                with open(filename, 'w') as f:
                    if filename.endswith('.json'):
                        json.dump([], f)
                    else:
                        pass  # CSV will be created when needed
    
    main()