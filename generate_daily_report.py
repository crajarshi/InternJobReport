#!/usr/bin/env python3
"""
Daily Report Generator for Software Engineering Internships
Runs the scraper and generates reports
"""

import os
import sys
import logging
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime
import json

# Import our scraper
# Import the production scraper - NEVER use mock data here
from internship_scraper_v2 import InternshipScraper

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('daily_report.log'),
        logging.StreamHandler()
    ]
)

class DailyReportGenerator:
    """Generates daily internship reports"""
    
    def __init__(self, config_file='config.json'):
        """Initialize with optional config file"""
        self.config = self.load_config(config_file)
        self.scraper = InternshipScraper()
    
    def load_config(self, config_file):
        """Load configuration from file"""
        default_config = {
            'output_dir': 'reports',
            'email_enabled': False,
            'email_settings': {
                'smtp_server': '',
                'smtp_port': 587,
                'sender_email': '',
                'sender_password': '',
                'recipient_emails': []
            }
        }
        
        if os.path.exists(config_file):
            try:
                with open(config_file, 'r') as f:
                    user_config = json.load(f)
                    default_config.update(user_config)
            except Exception as e:
                logging.warning(f"Could not load config file: {e}")
        
        return default_config
    
    def generate_report(self):
        """Generate the daily report"""
        logging.info("=== Starting Daily Report Generation ===")
        
        try:
            # Scrape all sources
            all_jobs = self.scraper.scrape_all_sources()
            
            if not all_jobs:
                logging.error("No jobs found during scraping!")
                return False
            
            # Get top 50 jobs
            top_jobs = self.scraper.get_top_jobs(all_jobs, limit=50)
            
            # Save reports
            json_path, csv_path, html_path = self.scraper.save_report(
                top_jobs, 
                output_dir=self.config['output_dir']
            )
            
            # Log summary
            logging.info(f"""
            Report Generation Complete:
            - Total jobs scraped: {len(all_jobs)}
            - Top jobs selected: 50
            - Files generated:
              * JSON: {json_path}
              * CSV: {csv_path}
              * HTML: {html_path}
            """)
            
            # Send email if enabled
            if self.config['email_enabled']:
                self.send_email_report(html_path, csv_path)
            
            return True
            
        except Exception as e:
            logging.error(f"Error generating report: {e}")
            return False
    
    def send_email_report(self, html_path, csv_path):
        """Send email with the report"""
        email_config = self.config['email_settings']
        
        if not all([email_config['smtp_server'], email_config['sender_email'], 
                   email_config['sender_password'], email_config['recipient_emails']]):
            logging.warning("Email configuration incomplete, skipping email send")
            return
        
        try:
            # Create message
            msg = MIMEMultipart()
            msg['From'] = email_config['sender_email']
            msg['To'] = ', '.join(email_config['recipient_emails'])
            msg['Subject'] = f"Daily Internship Report - {datetime.now().strftime('%Y-%m-%d')}"
            
            # Add body
            body = f"""
            Hello,
            
            Your daily internship report is ready! 
            
            Today's report includes the top 50 software engineering internships for Summer 2026.
            All positions are:
            - Located in the USA
            - Open for applications
            - Have verified working links
            
            Please find the detailed report attached.
            
            Best regards,
            Internship Tracker Bot
            """
            
            msg.attach(MIMEText(body, 'plain'))
            
            # Attach CSV file
            with open(csv_path, 'rb') as f:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(f.read())
                encoders.encode_base64(part)
                part.add_header(
                    'Content-Disposition',
                    f'attachment; filename="internships_{datetime.now().strftime("%Y-%m-%d")}.csv"'
                )
                msg.attach(part)
            
            # Send email
            server = smtplib.SMTP(email_config['smtp_server'], email_config['smtp_port'])
            server.starttls()
            server.login(email_config['sender_email'], email_config['sender_password'])
            server.send_message(msg)
            server.quit()
            
            logging.info("Email report sent successfully!")
            
        except Exception as e:
            logging.error(f"Failed to send email: {e}")
    
    def create_sample_config(self):
        """Create a sample configuration file"""
        sample_config = {
            "output_dir": "reports",
            "email_enabled": False,
            "email_settings": {
                "smtp_server": "smtp.gmail.com",
                "smtp_port": 587,
                "sender_email": "your-email@gmail.com",
                "sender_password": "your-app-password",
                "recipient_emails": ["recipient1@example.com", "recipient2@example.com"]
            }
        }
        
        with open('config.sample.json', 'w') as f:
            json.dump(sample_config, f, indent=2)
        
        logging.info("Sample configuration file created: config.sample.json")


def main():
    """Main entry point"""
    generator = DailyReportGenerator()
    
    # Check for command line arguments
    if len(sys.argv) > 1:
        if sys.argv[1] == '--create-config':
            generator.create_sample_config()
            return
    
    # Generate the report
    success = generator.generate_report()
    
    if success:
        logging.info("Daily report generation completed successfully!")
        sys.exit(0)
    else:
        logging.error("Daily report generation failed!")
        sys.exit(1)


if __name__ == "__main__":
    main()