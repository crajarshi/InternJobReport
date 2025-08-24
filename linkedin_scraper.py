#!/usr/bin/env python3
"""
LinkedIn Scraper with Authentication
Scrapes LinkedIn jobs using Selenium with login
"""

import os
import json
import time
import random
import logging
from datetime import datetime
from typing import List, Dict, Optional
from dataclasses import dataclass
import pickle

try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.common.keys import Keys
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    import undetected_chromedriver as uc
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False
    print("Selenium not installed. Run: pip install selenium undetected-chromedriver")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

@dataclass 
class LinkedInJob:
    """LinkedIn job data structure"""
    company: str
    position: str
    location: str
    application_url: str
    posted_date: Optional[str] = None
    salary: Optional[str] = None
    description: Optional[str] = None
    easy_apply: bool = False
    applicants: Optional[str] = None

class LinkedInScraper:
    """LinkedIn job scraper with authentication"""
    
    def __init__(self, email: str = None, password: str = None):
        self.email = email or os.getenv('LINKEDIN_EMAIL')
        self.password = password or os.getenv('LINKEDIN_PASSWORD')
        self.driver = None
        self.wait = None
        self.jobs = []
        
        # US locations
        self.US_STATES = {
            'AL', 'AK', 'AZ', 'AR', 'CA', 'CO', 'CT', 'DE', 'FL', 'GA', 'HI', 'ID',
            'IL', 'IN', 'IA', 'KS', 'KY', 'LA', 'ME', 'MD', 'MA', 'MI', 'MN', 'MS',
            'MO', 'MT', 'NE', 'NV', 'NH', 'NJ', 'NM', 'NY', 'NC', 'ND', 'OH', 'OK',
            'OR', 'PA', 'RI', 'SC', 'SD', 'TN', 'TX', 'UT', 'VT', 'VA', 'WA', 'WV',
            'WI', 'WY', 'DC'
        }
    
    def setup_driver(self, headless: bool = False):
        """Setup undetected Chrome driver"""
        options = uc.ChromeOptions()
        
        # Add stealth options
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        if headless:
            options.add_argument('--headless')
        
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-gpu')
        options.add_argument('--window-size=1920,1080')
        
        # Random user agent
        user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        ]
        options.add_argument(f'user-agent={random.choice(user_agents)}')
        
        self.driver = uc.Chrome(options=options)
        self.wait = WebDriverWait(self.driver, 10)
        
        # Execute stealth scripts
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    def login(self):
        """Login to LinkedIn"""
        if not self.email or not self.password:
            logging.error("LinkedIn credentials not provided")
            return False
        
        try:
            logging.info("Logging into LinkedIn...")
            self.driver.get("https://www.linkedin.com/login")
            time.sleep(2)
            
            # Enter email
            email_field = self.wait.until(EC.presence_of_element_located((By.ID, "username")))
            email_field.send_keys(self.email)
            time.sleep(1)
            
            # Enter password
            password_field = self.driver.find_element(By.ID, "password")
            password_field.send_keys(self.password)
            time.sleep(1)
            
            # Click login
            login_button = self.driver.find_element(By.XPATH, "//button[@type='submit']")
            login_button.click()
            
            # Wait for login to complete
            time.sleep(5)
            
            # Check if logged in
            if "feed" in self.driver.current_url or "in/" in self.driver.current_url:
                logging.info("Successfully logged into LinkedIn")
                self.save_cookies()
                return True
            else:
                logging.error("Login failed - check credentials")
                return False
                
        except Exception as e:
            logging.error(f"Login error: {e}")
            return False
    
    def save_cookies(self):
        """Save cookies for future sessions"""
        with open('linkedin_cookies.pkl', 'wb') as f:
            pickle.dump(self.driver.get_cookies(), f)
    
    def load_cookies(self):
        """Load saved cookies"""
        try:
            self.driver.get("https://www.linkedin.com")
            with open('linkedin_cookies.pkl', 'rb') as f:
                cookies = pickle.load(f)
                for cookie in cookies:
                    self.driver.add_cookie(cookie)
            self.driver.refresh()
            return True
        except:
            return False
    
    def search_jobs(self, keywords: str, location: str = "United States", job_type: str = "internship"):
        """Search for jobs on LinkedIn"""
        try:
            # Build search URL
            search_url = f"https://www.linkedin.com/jobs/search/?keywords={keywords}&location={location}"
            
            # Add filters
            if job_type == "internship":
                search_url += "&f_E=1"  # Internship filter
            
            # Add time filter (past month)
            search_url += "&f_TPR=r2592000"
            
            # Add Easy Apply filter
            search_url += "&f_AL=true"
            
            self.driver.get(search_url)
            time.sleep(3)
            
            logging.info(f"Searching for '{keywords}' in '{location}'")
            
            # Wait for jobs to load
            self.wait.until(EC.presence_of_element_located((By.CLASS_NAME, "jobs-search__results-list")))
            
            return True
            
        except Exception as e:
            logging.error(f"Search error: {e}")
            return False
    
    def scroll_job_list(self):
        """Scroll through job listings to load more"""
        job_list = self.driver.find_element(By.CLASS_NAME, "jobs-search__results-list")
        last_height = self.driver.execute_script("return arguments[0].scrollHeight", job_list)
        
        while True:
            # Scroll down
            self.driver.execute_script("arguments[0].scrollTo(0, arguments[0].scrollHeight)", job_list)
            time.sleep(2)
            
            # Check new height
            new_height = self.driver.execute_script("return arguments[0].scrollHeight", job_list)
            if new_height == last_height:
                break
            last_height = new_height
    
    def extract_job_details(self, job_card):
        """Extract details from a job card"""
        try:
            # Click on job card to load details
            job_card.click()
            time.sleep(2)
            
            # Extract basic info
            title = job_card.find_element(By.CSS_SELECTOR, "h3.job-card-list__title").text
            company = job_card.find_element(By.CSS_SELECTOR, "h4.job-card-container__company-name").text
            location = job_card.find_element(By.CSS_SELECTOR, "span.job-card-container__metadata-item").text
            
            # Get job URL
            job_link = job_card.find_element(By.CSS_SELECTOR, "a.job-card-list__title").get_attribute("href")
            
            # Check for Easy Apply
            easy_apply = False
            try:
                job_card.find_element(By.CSS_SELECTOR, "span.job-card-container__easy-apply-label")
                easy_apply = True
            except:
                pass
            
            # Get posted date
            posted_date = None
            try:
                time_element = job_card.find_element(By.CSS_SELECTOR, "time")
                posted_date = time_element.get_attribute("datetime")
            except:
                pass
            
            # Get salary if available
            salary = None
            try:
                salary_element = self.driver.find_element(By.CSS_SELECTOR, "span.job-card-container__salary-info")
                salary = salary_element.text
            except:
                pass
            
            # Get description from right panel
            description = None
            try:
                desc_element = self.wait.until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "div.jobs-description"))
                )
                description = desc_element.text[:500]  # First 500 chars
            except:
                pass
            
            # Get applicant count
            applicants = None
            try:
                applicant_element = self.driver.find_element(By.CSS_SELECTOR, "span.jobs-unified-top-card__applicant-count")
                applicants = applicant_element.text
            except:
                pass
            
            return LinkedInJob(
                company=company,
                position=title,
                location=location,
                application_url=job_link,
                posted_date=posted_date,
                salary=salary,
                description=description,
                easy_apply=easy_apply,
                applicants=applicants
            )
            
        except Exception as e:
            logging.debug(f"Error extracting job details: {e}")
            return None
    
    def scrape_jobs(self, search_queries: List[str], max_jobs: int = 200):
        """Main scraping function"""
        if not SELENIUM_AVAILABLE:
            logging.error("Selenium not available")
            return []
        
        try:
            # Setup driver
            self.setup_driver(headless=False)  # Set to True for headless
            
            # Try to load cookies first
            if not self.load_cookies():
                # Login if cookies don't work
                if not self.login():
                    return []
            
            all_jobs = []
            
            # Search multiple queries
            for query in search_queries:
                if not self.search_jobs(query):
                    continue
                
                # Scroll to load more jobs
                self.scroll_job_list()
                
                # Get all job cards
                job_cards = self.driver.find_elements(By.CSS_SELECTOR, "div.job-card-container")
                logging.info(f"Found {len(job_cards)} job cards for '{query}'")
                
                # Extract details from each card
                for i, card in enumerate(job_cards[:max_jobs]):
                    if i % 10 == 0:
                        logging.info(f"Processing job {i+1}/{len(job_cards)}")
                    
                    job = self.extract_job_details(card)
                    if job and self.is_usa_location(job.location):
                        all_jobs.append(job)
                    
                    # Random delay to avoid detection
                    time.sleep(random.uniform(1, 3))
                    
                    # Take a break every 20 jobs
                    if i % 20 == 0 and i > 0:
                        logging.info("Taking a break to avoid rate limiting...")
                        time.sleep(random.uniform(10, 20))
                
                # Break between searches
                time.sleep(random.uniform(5, 10))
            
            logging.info(f"Total LinkedIn jobs scraped: {len(all_jobs)}")
            return all_jobs
            
        except Exception as e:
            logging.error(f"Scraping error: {e}")
            return []
        
        finally:
            if self.driver:
                self.driver.quit()
    
    def is_usa_location(self, location: str) -> bool:
        """Check if location is in USA"""
        if not location:
            return False
        
        location_upper = location.upper()
        
        # Check for US states
        for state in self.US_STATES:
            if f' {state}' in location_upper or f',{state}' in location_upper:
                return True
        
        # Check for US cities and terms
        us_indicators = ['UNITED STATES', 'USA', 'U.S.', 'REMOTE', 'NATIONWIDE']
        for indicator in us_indicators:
            if indicator in location_upper:
                return True
        
        # Exclude non-US
        non_us = ['CANADA', 'UK', 'EUROPE', 'ASIA', 'INDIA', 'AUSTRALIA']
        for country in non_us:
            if country in location_upper:
                return False
        
        return False


def main():
    """Example usage"""
    # Set LinkedIn credentials as environment variables or pass directly
    # export LINKEDIN_EMAIL="your-email@example.com"
    # export LINKEDIN_PASSWORD="your-password"
    
    scraper = LinkedInScraper()
    
    search_queries = [
        "software engineer intern 2026",
        "software developer internship",
        "computer science intern",
        "backend engineer intern",
        "frontend engineer intern",
        "full stack intern"
    ]
    
    jobs = scraper.scrape_jobs(search_queries, max_jobs=100)
    
    # Save results
    if jobs:
        output = {
            'scraped_date': datetime.now().isoformat(),
            'total_jobs': len(jobs),
            'jobs': [
                {
                    'company': job.company,
                    'position': job.position,
                    'location': job.location,
                    'url': job.application_url,
                    'posted_date': job.posted_date,
                    'salary': job.salary,
                    'easy_apply': job.easy_apply,
                    'applicants': job.applicants
                }
                for job in jobs
            ]
        }
        
        with open('linkedin_jobs.json', 'w') as f:
            json.dump(output, f, indent=2)
        
        logging.info(f"Saved {len(jobs)} LinkedIn jobs to linkedin_jobs.json")


if __name__ == "__main__":
    main()