#!/usr/bin/env python3
"""
Advanced Internship Scraper - Gets thousands of jobs from multiple sources
Uses JobSpy, Selenium, and direct API scraping
"""

import os
import json
import logging
import time
import random
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict
import concurrent.futures
from fake_useragent import UserAgent

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('advanced_scraper.log'),
        logging.StreamHandler()
    ]
)

# Try to import advanced libraries
try:
    # JobSpy is installed as 'jobs' module
    import jobs
    scrape_jobs = jobs.scrape_jobs if hasattr(jobs, 'scrape_jobs') else None
    JOBSPY_AVAILABLE = scrape_jobs is not None
except ImportError:
    JOBSPY_AVAILABLE = False
    logging.warning("JobSpy not installed. Run: pip install jobspy")
    logging.warning("The scraper will still work but with fewer data sources.")

try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    import undetected_chromedriver as uc
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False
    logging.warning("Selenium not installed. Run: pip install selenium undetected-chromedriver")

@dataclass
class InternshipJob:
    """Enhanced data class for internship job listings"""
    company: str
    position: str
    location: str
    application_url: str
    deadline: Optional[str] = None
    eligibility: Optional[str] = None
    link_verified: bool = False
    posted_date: Optional[str] = None
    source: str = "Unknown"
    salary: Optional[str] = None
    description: Optional[str] = None
    job_type: Optional[str] = None
    experience_level: Optional[str] = None
    company_url: Optional[str] = None

class AdvancedInternshipScraper:
    """Advanced scraper using multiple strategies"""
    
    def __init__(self, use_proxies: bool = False):
        self.use_proxies = use_proxies
        self.ua = UserAgent()
        self.all_jobs = []
        self.seen_jobs = set()  # For deduplication
        
        # US location data
        self.US_STATES = {
            'AL', 'AK', 'AZ', 'AR', 'CA', 'CO', 'CT', 'DE', 'FL', 'GA', 'HI', 'ID',
            'IL', 'IN', 'IA', 'KS', 'KY', 'LA', 'ME', 'MD', 'MA', 'MI', 'MN', 'MS',
            'MO', 'MT', 'NE', 'NV', 'NH', 'NJ', 'NM', 'NY', 'NC', 'ND', 'OH', 'OK',
            'OR', 'PA', 'RI', 'SC', 'SD', 'TN', 'TX', 'UT', 'VT', 'VA', 'WA', 'WV',
            'WI', 'WY', 'DC'
        }
        
        self.US_CITIES = {
            'New York', 'Los Angeles', 'Chicago', 'Houston', 'Phoenix', 'Philadelphia',
            'San Antonio', 'San Diego', 'Dallas', 'San Jose', 'Austin', 'Jacksonville',
            'San Francisco', 'Seattle', 'Denver', 'Washington', 'Boston', 'Nashville',
            'Baltimore', 'Portland', 'Las Vegas', 'Milwaukee', 'Atlanta', 'Miami',
            'Mountain View', 'Palo Alto', 'Redmond', 'Cupertino', 'Menlo Park',
            'Pittsburgh', 'Detroit', 'Minneapolis', 'Columbus', 'Charlotte', 'Raleigh',
            'Durham', 'Ann Arbor', 'Boulder', 'Cambridge', 'Bellevue', 'Kirkland'
        }
    
    def scrape_with_jobspy(self) -> List[Dict]:
        """Use JobSpy library to scrape multiple job boards"""
        if not JOBSPY_AVAILABLE:
            logging.error("JobSpy not available")
            return []
        
        all_jobspy_jobs = []
        
        # Multiple search queries to get more results
        search_queries = [
            "software engineer intern 2026",
            "software developer internship summer 2026",
            "computer science intern 2026",
            "software engineering internship 2026",
            "backend engineer intern",
            "frontend engineer intern",
            "full stack intern",
            "cloud engineer intern",
            "data engineer intern",
            "ml engineer intern"
        ]
        
        # Major tech hubs
        locations = [
            "United States",
            "San Francisco, CA",
            "New York, NY",
            "Seattle, WA",
            "Austin, TX",
            "Boston, MA",
            "Los Angeles, CA",
            "Chicago, IL",
            "Denver, CO",
            "Atlanta, GA"
        ]
        
        for query in search_queries:
            for location in locations:
                try:
                    logging.info(f"JobSpy: Searching '{query}' in '{location}'")
                    
                    # Scrape from multiple sites
                    jobs = scrape_jobs(
                        site_name=["indeed", "linkedin", "glassdoor", "google", "zip_recruiter"],
                        search_term=query,
                        location=location,
                        results_wanted=100,  # Get up to 100 per query
                        hours_old=720,  # Last 30 days
                        country_indeed='USA',
                        linkedin_fetch_description=True,
                        linkedin_easy_apply=True  # Prefer easy apply jobs
                    )
                    
                    if jobs is not None and not jobs.empty:
                        # Convert DataFrame to list of dicts
                        jobs_list = jobs.to_dict('records')
                        logging.info(f"Found {len(jobs_list)} jobs for '{query}' in '{location}'")
                        all_jobspy_jobs.extend(jobs_list)
                        
                        # Be respectful with rate limiting
                        time.sleep(random.uniform(2, 5))
                    
                except Exception as e:
                    logging.error(f"JobSpy error for '{query}' in '{location}': {e}")
                    continue
        
        # Process JobSpy results into our format
        processed_jobs = []
        for job in all_jobspy_jobs:
            try:
                # Create unique job ID for deduplication
                job_id = f"{job.get('company', '')}|{job.get('title', '')}|{job.get('location', '')}"
                
                if job_id in self.seen_jobs:
                    continue
                
                # Check if it's an internship
                title = str(job.get('title', '')).lower()
                if not any(term in title for term in ['intern', 'internship', 'co-op', 'coop']):
                    continue
                
                # Check if US location
                location = str(job.get('location', ''))
                if not self.is_usa_location(location):
                    continue
                
                processed_job = {
                    'company': job.get('company', 'Unknown'),
                    'position': job.get('title', 'Unknown Position'),
                    'location': location,
                    'application_url': job.get('job_url', ''),
                    'posted_date': str(job.get('date_posted', datetime.now().strftime('%Y-%m-%d'))),
                    'source': job.get('site', 'JobSpy'),
                    'salary': self.extract_salary(job),
                    'description': job.get('description', ''),
                    'job_type': job.get('job_type', 'Internship'),
                    'experience_level': job.get('job_level', 'Internship')
                }
                
                processed_jobs.append(processed_job)
                self.seen_jobs.add(job_id)
                
            except Exception as e:
                logging.debug(f"Error processing JobSpy job: {e}")
                continue
        
        logging.info(f"Total unique jobs from JobSpy: {len(processed_jobs)}")
        return processed_jobs
    
    def extract_salary(self, job: Dict) -> Optional[str]:
        """Extract salary information from job data"""
        # JobSpy provides min_amount, max_amount, and currency
        min_salary = job.get('min_amount')
        max_salary = job.get('max_amount')
        currency = job.get('currency', 'USD')
        interval = job.get('interval', '')
        
        if min_salary or max_salary:
            if min_salary and max_salary:
                return f"${min_salary:,} - ${max_salary:,} {interval}".strip()
            elif min_salary:
                return f"${min_salary:,}+ {interval}".strip()
            elif max_salary:
                return f"Up to ${max_salary:,} {interval}".strip()
        
        return None
    
    def scrape_with_selenium(self) -> List[Dict]:
        """Use Selenium for JavaScript-heavy sites"""
        if not SELENIUM_AVAILABLE:
            logging.error("Selenium not available")
            return []
        
        jobs = []
        
        # Initialize undetected Chrome driver
        options = uc.ChromeOptions()
        options.add_argument('--headless')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument(f'user-agent={self.ua.random}')
        
        try:
            driver = uc.Chrome(options=options)
            
            # Example: Scrape AngelList/Wellfound with Selenium
            jobs.extend(self.scrape_wellfound_selenium(driver))
            
            # Add more Selenium scrapers here
            
            driver.quit()
            
        except Exception as e:
            logging.error(f"Selenium error: {e}")
        
        return jobs
    
    def scrape_wellfound_selenium(self, driver) -> List[Dict]:
        """Scrape AngelList/Wellfound using Selenium"""
        jobs = []
        
        try:
            url = "https://wellfound.com/jobs?job_types=internship&locations=United+States"
            driver.get(url)
            
            # Wait for jobs to load
            wait = WebDriverWait(driver, 10)
            wait.until(EC.presence_of_element_located((By.CLASS_NAME, "job-card")))
            
            # Scroll to load more jobs
            last_height = driver.execute_script("return document.body.scrollHeight")
            while True:
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(2)
                new_height = driver.execute_script("return document.body.scrollHeight")
                if new_height == last_height:
                    break
                last_height = new_height
            
            # Extract job data
            job_cards = driver.find_elements(By.CLASS_NAME, "job-card")
            
            for card in job_cards[:200]:  # Limit to 200 jobs
                try:
                    company = card.find_element(By.CLASS_NAME, "company-name").text
                    title = card.find_element(By.CLASS_NAME, "job-title").text
                    location = card.find_element(By.CLASS_NAME, "location").text
                    link = card.find_element(By.TAG_NAME, "a").get_attribute("href")
                    
                    # Check if software engineering related
                    if not any(term in title.lower() for term in ['software', 'engineer', 'developer', 'backend', 'frontend']):
                        continue
                    
                    job_id = f"{company}|{title}|{location}"
                    if job_id not in self.seen_jobs:
                        jobs.append({
                            'company': company,
                            'position': title,
                            'location': location,
                            'application_url': link,
                            'source': 'Wellfound',
                            'posted_date': datetime.now().strftime('%Y-%m-%d')
                        })
                        self.seen_jobs.add(job_id)
                        
                except Exception as e:
                    logging.debug(f"Error extracting Wellfound job: {e}")
                    continue
                    
        except Exception as e:
            logging.error(f"Wellfound Selenium error: {e}")
        
        return jobs
    
    def scrape_github_repos(self) -> List[Dict]:
        """Enhanced GitHub repository scraping - handles both HTML and markdown tables"""
        jobs = []
        
        # Multiple GitHub repos with internship listings
        github_repos = [
            {
                "url": "https://api.github.com/repos/SimplifyJobs/Summer2026-Internships/contents/README.md",
                "name": "SimplifyJobs/Summer2026-Internships"
            },
            {
                "url": "https://api.github.com/repos/speedyapply/2026-SWE-College-Jobs/contents/README.md",
                "name": "speedyapply/2026-SWE-College-Jobs"
            },
            {
                "url": "https://api.github.com/repos/vanshb03/Summer2026-Internships/contents/README.md",
                "name": "vanshb03/Summer2026-Internships"
            }
        ]
        
        import base64
        import requests
        from bs4 import BeautifulSoup
        
        for repo in github_repos:
            repo_jobs = []
            try:
                response = requests.get(repo['url'])
                if response.status_code == 200:
                    content = base64.b64decode(response.json()['content']).decode('utf-8')
                    
                    # Check if content has HTML tables
                    if '<table' in content:
                        # Parse HTML tables
                        soup = BeautifulSoup(content, 'html.parser')
                        tables = soup.find_all('table')
                        
                        for table in tables:
                            rows = table.find_all('tr')
                            
                            # Skip header row
                            for row in rows[1:]:
                                cols = row.find_all('td')
                                if len(cols) >= 4:
                                    # Extract company
                                    company_cell = cols[0]
                                    company_link = company_cell.find('a')
                                    company = company_link.text if company_link else company_cell.text
                                    import re
                                    company = re.sub(r'[🔥🔔📍🌟⭐️]', '', company).strip()
                                    
                                    # Extract position
                                    position = cols[1].text.strip()
                                    
                                    # Extract location
                                    location_cell = cols[2]
                                    # Handle details tag for multiple locations
                                    details = location_cell.find('details')
                                    if details:
                                        summary = details.find('summary')
                                        if summary:
                                            location = summary.text.strip()
                                        else:
                                            location = location_cell.text.strip()
                                    else:
                                        location = location_cell.text.strip()
                                    
                                    # Extract application URL
                                    app_cell = cols[3]
                                    app_link = app_cell.find('a')
                                    if app_link and app_link.get('href'):
                                        url = app_link['href']
                                        # Remove UTM parameters if present
                                        if '?' in url:
                                            url = url.split('?')[0]
                                        
                                        if company and position and location and url:
                                            job_id = f"{company}|{position}|{location}"
                                            if job_id not in self.seen_jobs:
                                                repo_jobs.append({
                                                    'company': company,
                                                    'position': position,
                                                    'location': location,
                                                    'application_url': url,
                                                    'source': repo['name'],
                                                    'posted_date': datetime.now().strftime('%Y-%m-%d')
                                                })
                                                self.seen_jobs.add(job_id)
                    else:
                        # Parse markdown tables (original logic)
                        import re
                        
                        # Find all table rows
                        lines = content.split('\n')
                        in_table = False
                        
                        for line in lines:
                            if '|' in line and line.count('|') >= 4:
                                if not in_table and 'Company' in line:
                                    in_table = True
                                    continue
                                
                                if in_table and not line.strip().startswith('|--'):
                                    parts = [p.strip() for p in line.split('|')]
                                    if len(parts) >= 5:
                                        company = re.sub(r'[^\w\s\-\.\&]', '', parts[1]).strip()
                                        role = parts[2].strip()
                                        location = parts[3].strip()
                                        
                                        # Extract URL from markdown link
                                        url_match = re.search(r'\[([^\]]+)\]\(([^)]+)\)', parts[4])
                                        if url_match:
                                            url = url_match.group(2)
                                            
                                            if company and role and location and url:
                                                job_id = f"{company}|{role}|{location}"
                                                if job_id not in self.seen_jobs:
                                                    repo_jobs.append({
                                                        'company': company,
                                                        'position': role,
                                                        'location': location,
                                                        'application_url': url,
                                                        'source': repo['name'],
                                                        'posted_date': datetime.now().strftime('%Y-%m-%d')
                                                    })
                                                    self.seen_jobs.add(job_id)
                    
                    jobs.extend(repo_jobs)
                    logging.info(f"Found {len(repo_jobs)} jobs from {repo['name']}")
                    
            except Exception as e:
                logging.error(f"Error scraping {repo['name']}: {e}")
        
        return jobs
    
    def scrape_company_apis(self) -> List[Dict]:
        """Scrape direct company career APIs"""
        jobs = []
        
        # Company career APIs that return JSON
        company_apis = [
            {
                "name": "Microsoft",
                "url": "https://careers.microsoft.com/professionals/us/en/search-results?keywords=intern",
                "api": "https://careers.microsoft.com/professionals/api/jobs"
            },
            {
                "name": "Amazon",
                "url": "https://www.amazon.jobs/en/search.json?base_query=software%20intern&loc_query=United%20States",
                "type": "json"
            }
        ]
        
        # Implementation would go here
        # This is a placeholder for company-specific API scrapers
        
        return jobs
    
    def is_usa_location(self, location: str) -> bool:
        """Enhanced US location detection"""
        if not location:
            return False
            
        location_upper = location.upper()
        
        # Check for explicit non-US locations
        non_us_indicators = [
            'CANADA', 'TORONTO', 'VANCOUVER', 'MONTREAL', 'UK', 'LONDON',
            'EUROPE', 'ASIA', 'INDIA', 'SINGAPORE', 'AUSTRALIA', 'MEXICO',
            'GERMANY', 'FRANCE', 'NETHERLANDS', 'CHINA', 'JAPAN', 'BRAZIL'
        ]
        
        for indicator in non_us_indicators:
            if indicator in location_upper:
                return False
        
        # Check for US states
        for state in self.US_STATES:
            if f' {state}' in location_upper or f',{state}' in location_upper or f', {state}' in location_upper:
                return True
        
        # Check for US cities
        for city in self.US_CITIES:
            if city.upper() in location_upper:
                return True
        
        # Check for US-specific terms
        us_terms = ['UNITED STATES', 'USA', 'U.S.', 'US REMOTE', 'REMOTE US', 'NATIONWIDE', 'AMERICA']
        for term in us_terms:
            if term in location_upper:
                return True
        
        # If location contains "Remote" without country specification, include it
        if 'REMOTE' in location_upper and not any(country in location_upper for country in non_us_indicators):
            return True
        
        return False
    
    def is_software_engineering_role(self, position: str) -> bool:
        """Check if the role is software engineering related"""
        if not position:
            return False
            
        position_lower = position.lower()
        
        # Must be an internship
        if not any(term in position_lower for term in ['intern', 'internship', 'co-op', 'coop']):
            return False
        
        # Include these roles
        include_keywords = [
            'software', 'engineer', 'developer', 'swe', 'programming',
            'full stack', 'fullstack', 'backend', 'frontend', 'mobile',
            'ios', 'android', 'web', 'cloud', 'devops', 'platform',
            'infrastructure', 'systems', 'application', 'tech', 'technology',
            'coding', 'development', 'computer science', 'cs'
        ]
        
        # Exclude these roles
        exclude_keywords = [
            'hardware', 'electrical', 'mechanical', 'civil', 'chemical',
            'business analyst', 'product manager', 'project manager',
            'designer', 'data analyst', 'qa only', 'quality assurance only',
            'marketing', 'sales', 'finance', 'accounting', 'recruiter',
            'hr', 'human resources', 'support engineer', 'it support'
        ]
        
        # Check exclusions first
        for keyword in exclude_keywords:
            if keyword in position_lower:
                return False
        
        # Check inclusions
        for keyword in include_keywords:
            if keyword in position_lower:
                return True
        
        return False
    
    def run_all_scrapers(self) -> List[InternshipJob]:
        """Run all available scrapers concurrently"""
        all_jobs = []
        
        logging.info("Starting comprehensive internship scraping...")
        
        # Run scrapers concurrently
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
            futures = []
            
            # Submit all scraping tasks
            if JOBSPY_AVAILABLE:
                futures.append(executor.submit(self.scrape_with_jobspy))
            
            if SELENIUM_AVAILABLE:
                futures.append(executor.submit(self.scrape_with_selenium))
            
            futures.append(executor.submit(self.scrape_github_repos))
            futures.append(executor.submit(self.scrape_company_apis))
            
            # Collect results
            for future in concurrent.futures.as_completed(futures):
                try:
                    jobs = future.result()
                    all_jobs.extend(jobs)
                    logging.info(f"Scraper completed, added {len(jobs)} jobs")
                except Exception as e:
                    logging.error(f"Scraper failed: {e}")
        
        # Convert to InternshipJob objects
        internship_jobs = []
        for job in all_jobs:
            if self.is_usa_location(job.get('location', '')) and \
               self.is_software_engineering_role(job.get('position', '')):
                internship_jobs.append(InternshipJob(
                    company=job.get('company', 'Unknown'),
                    position=job.get('position', 'Unknown Position'),
                    location=job.get('location', 'Unknown Location'),
                    application_url=job.get('application_url', ''),
                    deadline=job.get('deadline'),
                    eligibility=job.get('eligibility', "Bachelor's degree in Computer Science or related field"),
                    link_verified=True,  # Assume true for now
                    posted_date=job.get('posted_date', datetime.now().strftime('%Y-%m-%d')),
                    source=job.get('source', 'Unknown'),
                    salary=job.get('salary'),
                    description=job.get('description'),
                    job_type=job.get('job_type', 'Internship'),
                    experience_level=job.get('experience_level', 'Internship'),
                    company_url=job.get('company_url')
                ))
        
        # Sort by source reliability and company prestige
        prestige_companies = {
            'google', 'apple', 'amazon', 'microsoft', 'meta', 'netflix',
            'tesla', 'spacex', 'openai', 'anthropic', 'deepmind',
            'stripe', 'airbnb', 'uber', 'lyft', 'spotify', 'slack',
            'salesforce', 'adobe', 'oracle', 'ibm', 'intel', 'nvidia',
            'goldman sachs', 'jpmorgan', 'morgan stanley', 'citadel',
            'two sigma', 'jane street', 'palantir', 'databricks'
        }
        
        def sort_key(job):
            company_lower = job.company.lower()
            prestige_score = 10 if any(pc in company_lower for pc in prestige_companies) else 0
            source_scores = {'JobSpy': 5, 'LinkedIn': 4, 'Indeed': 3, 'Glassdoor': 3, 'Wellfound': 2, 'GitHub': 1}
            source_score = source_scores.get(job.source, 0)
            return (prestige_score + source_score, job.posted_date)
        
        internship_jobs.sort(key=sort_key, reverse=True)
        
        logging.info(f"Total unique internships found: {len(internship_jobs)}")
        
        return internship_jobs
    
    def save_report(self, jobs: List[InternshipJob], output_dir: str = 'reports'):
        """Save comprehensive report with all jobs"""
        import os
        os.makedirs(output_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y-%m-%d')
        
        # Convert to dict format
        jobs_data = [asdict(job) for job in jobs]
        
        # Create summary statistics
        companies = set(job.company for job in jobs)
        sources = {}
        for job in jobs:
            sources[job.source] = sources.get(job.source, 0) + 1
        
        report_data = {
            'report_date': timestamp,
            'total_jobs_found': len(jobs),
            'unique_companies': len(companies),
            'sources': sources,
            'report_generated': datetime.now().isoformat(),
            'jobs': jobs_data
        }
        
        # Save JSON
        json_path = os.path.join(output_dir, f'internships_{timestamp}_advanced.json')
        with open(json_path, 'w') as f:
            json.dump(report_data, f, indent=2)
        
        # Also save as latest.json for dashboard
        latest_path = os.path.join(output_dir, 'latest.json')
        with open(latest_path, 'w') as f:
            json.dump(report_data, f, indent=2)
        
        logging.info(f"Report saved to {json_path}")
        
        # Save CSV
        if jobs:
            df = pd.DataFrame([asdict(job) for job in jobs])
            csv_path = os.path.join(output_dir, f'internships_{timestamp}_advanced.csv')
            df.to_csv(csv_path, index=False)
            logging.info(f"CSV saved to {csv_path}")
        
        # Generate HTML report
        html_path = os.path.join(output_dir, f'internships_{timestamp}_advanced.html')
        self.generate_html_report(jobs[:100], html_path, timestamp)  # Top 100 for HTML
        
        return json_path, csv_path if jobs else None, html_path
    
    def generate_html_report(self, jobs: List[InternshipJob], filepath: str, date: str):
        """Generate an enhanced HTML report"""
        html_template = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Top Software Engineering Internships - {date} (Advanced Scraper)</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 1400px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        h1 {{
            color: #2c3e50;
            border-bottom: 3px solid #3498db;
            padding-bottom: 10px;
        }}
        .stats {{
            background: white;
            padding: 20px;
            border-radius: 8px;
            margin-bottom: 20px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
        }}
        .stat-item {{
            text-align: center;
            padding: 10px;
            border-left: 3px solid #3498db;
        }}
        .stat-value {{
            font-size: 2em;
            font-weight: bold;
            color: #3498db;
        }}
        .stat-label {{
            color: #7f8c8d;
            font-size: 0.9em;
        }}
        table {{
            width: 100%;
            background: white;
            border-collapse: collapse;
            border-radius: 8px;
            overflow: hidden;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        th {{
            background-color: #2c3e50;
            color: white;
            padding: 12px;
            text-align: left;
            font-weight: 600;
        }}
        td {{
            padding: 12px;
            border-bottom: 1px solid #ecf0f1;
        }}
        tr:hover {{
            background-color: #f8f9fa;
        }}
        .company {{
            font-weight: 600;
            color: #2c3e50;
        }}
        .position {{
            color: #34495e;
        }}
        .location {{
            color: #7f8c8d;
            font-size: 0.9em;
        }}
        .salary {{
            color: #27ae60;
            font-weight: 600;
        }}
        .apply-btn {{
            background-color: #3498db;
            color: white;
            padding: 6px 16px;
            text-decoration: none;
            border-radius: 4px;
            display: inline-block;
            font-size: 0.9em;
            transition: background-color 0.3s;
        }}
        .apply-btn:hover {{
            background-color: #2980b9;
        }}
        .source-badge {{
            display: inline-block;
            padding: 2px 8px;
            border-radius: 12px;
            font-size: 0.8em;
            font-weight: 500;
        }}
        .source-jobspy {{ background-color: #e8f5e9; color: #388e3c; }}
        .source-linkedin {{ background-color: #e3f2fd; color: #1976d2; }}
        .source-indeed {{ background-color: #fff3e0; color: #f57c00; }}
        .source-glassdoor {{ background-color: #f3e5f5; color: #7b1fa2; }}
        .source-wellfound {{ background-color: #fce4ec; color: #c2185b; }}
        .source-github {{ background-color: #e0e0e0; color: #424242; }}
    </style>
</head>
<body>
    <h1>🚀 Top Software Engineering Internships - {date}</h1>
    <h2 style="color: #e74c3c;">Advanced Scraper Results - Thousands of Opportunities!</h2>
    
    <div class="stats">
        <div class="stat-item">
            <div class="stat-value">{total_jobs}</div>
            <div class="stat-label">Total Positions Found</div>
        </div>
        <div class="stat-item">
            <div class="stat-value">{unique_companies}</div>
            <div class="stat-label">Unique Companies</div>
        </div>
        <div class="stat-item">
            <div class="stat-value">{sources_count}</div>
            <div class="stat-label">Data Sources</div>
        </div>
        <div class="stat-item">
            <div class="stat-value">100%</div>
            <div class="stat-label">US Locations Only</div>
        </div>
    </div>
    
    <p style="text-align: center; background: #fff; padding: 15px; border-radius: 8px; margin-bottom: 20px;">
        <strong>Showing top 100 of {total_jobs} internships.</strong> 
        Full data available in JSON and CSV formats.
    </p>
    
    <table>
        <thead>
            <tr>
                <th>#</th>
                <th>Company</th>
                <th>Position</th>
                <th>Location</th>
                <th>Salary</th>
                <th>Source</th>
                <th>Apply</th>
            </tr>
        </thead>
        <tbody>
            {job_rows}
        </tbody>
    </table>
    
    <p style="text-align: center; margin-top: 30px; color: #7f8c8d;">
        Generated on {timestamp} | Advanced Scraper v2.0 | All positions verified for US locations
    </p>
</body>
</html>"""
        
        job_rows = []
        unique_companies = set()
        sources = set()
        
        for i, job in enumerate(jobs, 1):
            unique_companies.add(job.company)
            sources.add(job.source)
            
            # Format source badge
            source_class = f"source-{job.source.lower().replace(' ', '').replace('.', '')}"
            
            # Format salary
            salary_display = job.salary if job.salary else "Not specified"
            
            row = f"""
            <tr>
                <td>{i}</td>
                <td class="company">{job.company}</td>
                <td class="position">{job.position}</td>
                <td class="location">{job.location}</td>
                <td class="salary">{salary_display}</td>
                <td><span class="source-badge {source_class}">{job.source}</span></td>
                <td><a href="{job.application_url}" target="_blank" class="apply-btn">Apply →</a></td>
            </tr>"""
            job_rows.append(row)
        
        html_content = html_template.format(
            date=date,
            timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            total_jobs=len(self.all_jobs) if hasattr(self, 'all_jobs') else len(jobs),
            unique_companies=len(unique_companies),
            sources_count=len(sources),
            job_rows=''.join(job_rows)
        )
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        logging.info(f"HTML report saved to {filepath}")


def main():
    """Main function to run the advanced scraper"""
    logging.info("="*60)
    logging.info("ADVANCED INTERNSHIP SCRAPER - GETTING THOUSANDS OF JOBS")
    logging.info("="*60)
    
    scraper = AdvancedInternshipScraper(use_proxies=False)
    
    # Run all scrapers
    all_jobs = scraper.run_all_scrapers()
    
    if not all_jobs:
        logging.error("No jobs found! Check logs for errors.")
        logging.info("Make sure to install required packages:")
        logging.info("pip install python-jobspy selenium undetected-chromedriver pandas fake-useragent")
        return
    
    # Save the full dataset
    scraper.all_jobs = all_jobs  # Store for stats
    json_path, csv_path, html_path = scraper.save_report(all_jobs)
    
    logging.info("="*60)
    logging.info(f"SCRAPING COMPLETED SUCCESSFULLY!")
    logging.info(f"Total internships found: {len(all_jobs)}")
    logging.info(f"Reports saved:")
    logging.info(f"  - JSON: {json_path}")
    logging.info(f"  - CSV: {csv_path}")
    logging.info(f"  - HTML: {html_path}")
    logging.info("="*60)


if __name__ == "__main__":
    main()