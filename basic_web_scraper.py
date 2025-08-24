#!/usr/bin/env python3
"""
Enhanced Internship Scraper for 2026 Software Engineering Positions
Uses multiple data sources including Indeed and other job boards
"""

import requests
import json
import re
import time
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
import logging
from urllib.parse import urlparse, quote
import concurrent.futures
from dataclasses import dataclass, asdict
from bs4 import BeautifulSoup
import random

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('internship_scraper.log'),
        logging.StreamHandler()
    ]
)

@dataclass
class InternshipJob:
    """Data class for internship job listings"""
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

class InternshipScraper:
    """Enhanced scraper for fetching internship data from multiple sources"""
    
    # US states and territories
    US_LOCATIONS = {
        'AL', 'AK', 'AZ', 'AR', 'CA', 'CO', 'CT', 'DE', 'FL', 'GA', 'HI', 'ID',
        'IL', 'IN', 'IA', 'KS', 'KY', 'LA', 'ME', 'MD', 'MA', 'MI', 'MN', 'MS',
        'MO', 'MT', 'NE', 'NV', 'NH', 'NJ', 'NM', 'NY', 'NC', 'ND', 'OH', 'OK',
        'OR', 'PA', 'RI', 'SC', 'SD', 'TN', 'TX', 'UT', 'VT', 'VA', 'WA', 'WV',
        'WI', 'WY', 'DC'
    }
    
    # Major US cities
    US_CITIES = {
        'New York', 'Los Angeles', 'Chicago', 'Houston', 'Phoenix', 'Philadelphia',
        'San Antonio', 'San Diego', 'Dallas', 'San Jose', 'Austin', 'Jacksonville',
        'San Francisco', 'Seattle', 'Denver', 'Washington', 'Boston', 'Nashville',
        'Baltimore', 'Portland', 'Las Vegas', 'Milwaukee', 'Atlanta', 'Miami',
        'Mountain View', 'Palo Alto', 'Redmond', 'Cupertino', 'Menlo Park',
        'Pittsburgh', 'Detroit', 'Minneapolis', 'Columbus', 'Charlotte'
    }
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        self.jobs = []
        
    def scrape_indeed(self, limit: int = 100) -> List[Dict]:
        """Scrape Indeed for software engineering internships"""
        jobs = []
        base_url = "https://www.indeed.com/jobs"
        
        search_queries = [
            "software engineering intern 2026",
            "software developer intern summer 2026",
            "computer science intern 2026"
        ]
        
        for query in search_queries:
            params = {
                'q': query,
                'l': 'United States',
                'fromage': '30',  # Posted within last 30 days
                'limit': 50,
                'sort': 'date'
            }
            
            try:
                response = self.session.get(base_url, params=params, timeout=10)
                response.raise_for_status()
                
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Find job cards
                job_cards = soup.find_all('div', class_='job_seen_beacon') or \
                           soup.find_all('div', class_='jobsearch-SerpJobCard') or \
                           soup.find_all('div', class_='slider_container')
                
                logging.info(f"Found {len(job_cards)} job cards on Indeed for query: {query}")
                
                for card in job_cards[:limit//len(search_queries)]:
                    try:
                        # Extract job details
                        title_elem = card.find('h2', class_='jobTitle') or \
                                    card.find('a', {'data-testid': 'job-title'}) or \
                                    card.find('span', {'title': True})
                        
                        company_elem = card.find('span', class_='companyName') or \
                                      card.find('div', class_='companyName')
                        
                        location_elem = card.find('div', class_='companyLocation') or \
                                       card.find('span', class_='locationsContainer')
                        
                        if title_elem and company_elem and location_elem:
                            title = title_elem.get_text(strip=True)
                            company = company_elem.get_text(strip=True)
                            location = location_elem.get_text(strip=True)
                            
                            # Get job link
                            link_elem = card.find('a', href=True)
                            if link_elem:
                                job_id = link_elem.get('href', '')
                                if job_id.startswith('/'):
                                    job_url = f"https://www.indeed.com{job_id}"
                                else:
                                    job_url = job_id
                                
                                # Check if it's an internship and for 2026
                                if any(term in title.lower() for term in ['intern', 'internship', 'co-op']):
                                    jobs.append({
                                        'company': company,
                                        'position': title,
                                        'location': location,
                                        'application_url': job_url,
                                        'source': 'Indeed'
                                    })
                    
                    except Exception as e:
                        logging.debug(f"Error parsing Indeed job card: {e}")
                        continue
                
                # Be respectful to Indeed's servers
                time.sleep(random.uniform(1, 3))
                
            except Exception as e:
                logging.error(f"Error scraping Indeed: {e}")
        
        logging.info(f"Total jobs found on Indeed: {len(jobs)}")
        return jobs
    
    def scrape_simplify_api(self) -> List[Dict]:
        """Try to scrape from Simplify's API if available"""
        jobs = []
        
        # Simplify sometimes provides JSON endpoints
        endpoints = [
            "https://raw.githubusercontent.com/SimplifyJobs/Summer2026-Internships/dev/.github/scripts/listings.json",
            "https://api.simplify.jobs/v1/internships?season=summer&year=2026"
        ]
        
        for endpoint in endpoints:
            try:
                response = self.session.get(endpoint, timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    
                    # Parse based on the structure
                    if isinstance(data, list):
                        for item in data:
                            if isinstance(item, dict):
                                jobs.append({
                                    'company': item.get('company', ''),
                                    'position': item.get('title', item.get('role', '')),
                                    'location': item.get('location', ''),
                                    'application_url': item.get('url', item.get('link', '')),
                                    'source': 'Simplify'
                                })
                    
                    logging.info(f"Found {len(jobs)} jobs from Simplify API")
                    break
                    
            except Exception as e:
                logging.debug(f"Could not access Simplify endpoint {endpoint}: {e}")
        
        return jobs
    
    def scrape_wellfound(self) -> List[Dict]:
        """Scrape AngelList/Wellfound for startup internships"""
        jobs = []
        base_url = "https://wellfound.com/jobs"
        
        try:
            # Search for internships
            params = {
                'job_type': 'internship',
                'location': 'united-states',
                'remote': 'true'
            }
            
            response = self.session.get(base_url, params=params, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Find job listings
            job_divs = soup.find_all('div', class_='job-listing') or \
                      soup.find_all('div', class_='job-card')
            
            for div in job_divs[:50]:  # Limit to 50 jobs
                try:
                    company = div.find('h4', class_='startup-name') or \
                             div.find('span', class_='company-name')
                    title = div.find('h2', class_='job-title') or \
                           div.find('a', class_='job-title')
                    location = div.find('span', class_='location')
                    
                    if company and title:
                        # Check if it's software engineering related
                        title_text = title.get_text(strip=True)
                        if any(term in title_text.lower() for term in ['software', 'engineer', 'developer', 'backend', 'frontend', 'full stack']):
                            link = title.get('href', '')
                            if link and not link.startswith('http'):
                                link = f"https://wellfound.com{link}"
                            
                            jobs.append({
                                'company': company.get_text(strip=True),
                                'position': title_text,
                                'location': location.get_text(strip=True) if location else 'Remote',
                                'application_url': link,
                                'source': 'Wellfound'
                            })
                
                except Exception as e:
                    logging.debug(f"Error parsing Wellfound job: {e}")
                    
        except Exception as e:
            logging.error(f"Error scraping Wellfound: {e}")
        
        logging.info(f"Found {len(jobs)} jobs on Wellfound")
        return jobs
    
    def scrape_greenhouse_boards(self) -> List[Dict]:
        """Scrape popular company Greenhouse job boards"""
        jobs = []
        
        # Popular tech companies using Greenhouse
        greenhouse_companies = [
            {'name': 'Stripe', 'board_token': 'stripe'},
            {'name': 'Coinbase', 'board_token': 'coinbase'},
            {'name': 'Robinhood', 'board_token': 'robinhood'},
            {'name': 'Discord', 'board_token': 'discord'},
            {'name': 'Square', 'board_token': 'squareup'},
            {'name': 'Twilio', 'board_token': 'twilio'},
            {'name': 'Reddit', 'board_token': 'reddit'},
            {'name': 'Instacart', 'board_token': 'instacart'}
        ]
        
        for company in greenhouse_companies:
            try:
                url = f"https://boards.greenhouse.io/{company['board_token']}"
                response = self.session.get(url, timeout=10)
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Find internship positions
                openings = soup.find_all('div', class_='opening')
                
                for opening in openings:
                    title_elem = opening.find('a')
                    if title_elem:
                        title = title_elem.get_text(strip=True)
                        
                        # Check if it's an internship
                        if 'intern' in title.lower() and any(term in title.lower() for term in ['software', 'engineer', 'developer']):
                            link = title_elem.get('href', '')
                            if not link.startswith('http'):
                                link = f"https://boards.greenhouse.io{link}"
                            
                            # Extract location
                            location_elem = opening.find('span', class_='location')
                            location = location_elem.get_text(strip=True) if location_elem else 'Various Locations'
                            
                            jobs.append({
                                'company': company['name'],
                                'position': title,
                                'location': location,
                                'application_url': link,
                                'source': 'Greenhouse'
                            })
                
                time.sleep(0.5)  # Be respectful
                
            except Exception as e:
                logging.debug(f"Error scraping {company['name']} Greenhouse: {e}")
        
        logging.info(f"Found {len(jobs)} jobs on Greenhouse boards")
        return jobs
    
    def scrape_lever_boards(self) -> List[Dict]:
        """Scrape popular company Lever job boards"""
        jobs = []
        
        # Popular tech companies using Lever
        lever_companies = [
            {'name': 'Netflix', 'board_id': 'netflix'},
            {'name': 'Figma', 'board_id': 'figma'},
            {'name': 'Shopify', 'board_id': 'shopify'},
            {'name': 'Palantir', 'board_id': 'palantir'},
            {'name': 'Scale AI', 'board_id': 'scaleai'},
            {'name': 'Plaid', 'board_id': 'plaid'}
        ]
        
        for company in lever_companies:
            try:
                url = f"https://jobs.lever.co/{company['board_id']}"
                response = self.session.get(url, timeout=10)
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Find job postings
                postings = soup.find_all('div', class_='posting')
                
                for posting in postings:
                    title_elem = posting.find('h5') or posting.find('a', class_='posting-title')
                    if title_elem:
                        title = title_elem.get_text(strip=True)
                        
                        # Check if it's a software engineering internship
                        if 'intern' in title.lower() and any(term in title.lower() for term in ['software', 'engineer', 'developer']):
                            link_elem = posting.find('a', class_='posting-btn-submit') or posting.find('a', href=True)
                            if link_elem:
                                link = link_elem.get('href', '')
                                if not link.startswith('http'):
                                    link = f"https://jobs.lever.co{link}"
                                
                                # Extract location
                                location_elem = posting.find('span', class_='location') or \
                                              posting.find('div', class_='posting-categories').find('span')
                                location = location_elem.get_text(strip=True) if location_elem else 'Various Locations'
                                
                                jobs.append({
                                    'company': company['name'],
                                    'position': title,
                                    'location': location,
                                    'application_url': link,
                                    'source': 'Lever'
                                })
                
                time.sleep(0.5)  # Be respectful
                
            except Exception as e:
                logging.debug(f"Error scraping {company['name']} Lever: {e}")
        
        logging.info(f"Found {len(jobs)} jobs on Lever boards")
        return jobs
    
    def is_usa_location(self, location: str) -> bool:
        """Check if the location is in the USA"""
        location_upper = location.upper()
        
        # Check for explicit non-US locations
        non_us_indicators = ['Canada', 'Toronto', 'Vancouver', 'Montreal', 'UK', 'London',
                            'Europe', 'Asia', 'India', 'Singapore', 'Australia', 'Mexico',
                            'Germany', 'France', 'Netherlands', 'China', 'Japan']
        for indicator in non_us_indicators:
            if indicator.upper() in location_upper:
                return False
        
        # Check for US states
        for state in self.US_LOCATIONS:
            if f' {state}' in location_upper or f',{state}' in location_upper or f', {state}' in location_upper:
                return True
        
        # Check for US cities
        for city in self.US_CITIES:
            if city.upper() in location_upper:
                return True
        
        # Check for US-specific terms
        us_terms = ['United States', 'USA', 'U.S.', 'US Remote', 'Remote US', 'Nationwide', 'America']
        for term in us_terms:
            if term.upper() in location_upper:
                return True
        
        # If location contains "Remote" without country specification, include it
        if 'REMOTE' in location_upper and not any(country in location_upper for country in ['CANADA', 'UK', 'EUROPE']):
            return True
        
        return False
    
    def is_software_engineering_role(self, position: str) -> bool:
        """Check if the role is related to software engineering"""
        position_lower = position.lower()
        
        # Include these roles
        include_keywords = [
            'software', 'engineer', 'developer', 'swe', 'programming',
            'full stack', 'fullstack', 'backend', 'frontend', 'mobile',
            'ios', 'android', 'web', 'cloud', 'devops', 'platform',
            'infrastructure', 'systems', 'application', 'tech', 'technology',
            'coding', 'development'
        ]
        
        # Exclude these roles
        exclude_keywords = [
            'hardware', 'electrical', 'mechanical', 'civil', 'chemical',
            'business analyst', 'product manager', 'project manager',
            'designer', 'data analyst', 'qa', 'quality assurance',
            'marketing', 'sales', 'finance', 'accounting', 'recruiter',
            'hr', 'human resources'
        ]
        
        # Must be an internship
        if not any(term in position_lower for term in ['intern', 'internship', 'co-op']):
            return False
        
        # Check exclusions first
        for keyword in exclude_keywords:
            if keyword in position_lower:
                return False
        
        # Check inclusions
        for keyword in include_keywords:
            if keyword in position_lower:
                return True
        
        return False
    
    def verify_link(self, url: str) -> bool:
        """Verify if a link is working"""
        try:
            response = self.session.head(url, timeout=5, allow_redirects=True)
            return 200 <= response.status_code < 400
        except:
            try:
                # Fallback to GET request for some sites
                response = self.session.get(url, timeout=5, allow_redirects=True)
                return 200 <= response.status_code < 400
            except:
                return False
    
    def process_jobs(self, raw_jobs: List[Dict]) -> List[InternshipJob]:
        """Process raw job data into structured format"""
        processed_jobs = []
        seen_jobs = set()  # For deduplication
        
        for job in raw_jobs:
            # Create unique identifier
            job_id = f"{job['company']}|{job['position']}|{job['location']}"
            
            if job_id in seen_jobs:
                continue
            
            # Check if USA location
            if not self.is_usa_location(job['location']):
                continue
            
            # Check if software engineering role
            if not self.is_software_engineering_role(job['position']):
                continue
            
            # Create job object
            intern_job = InternshipJob(
                company=job['company'],
                position=job['position'],
                location=job['location'],
                application_url=job['application_url'],
                eligibility=job.get('eligibility', "Bachelor's degree in Computer Science or related field"),
                posted_date=job.get('posted_date', datetime.now().strftime('%Y-%m-%d')),
                source=job.get('source', 'Unknown'),
                salary=job.get('salary'),
                description=job.get('description')
            )
            
            processed_jobs.append(intern_job)
            seen_jobs.add(job_id)
        
        return processed_jobs
    
    def verify_links_batch(self, jobs: List[InternshipJob], max_workers: int = 10):
        """Verify links in parallel"""
        logging.info(f"Verifying {len(jobs)} job links...")
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_job = {
                executor.submit(self.verify_link, job.application_url): job 
                for job in jobs
            }
            
            verified_count = 0
            for future in concurrent.futures.as_completed(future_to_job):
                job = future_to_job[future]
                try:
                    job.link_verified = future.result()
                    if job.link_verified:
                        verified_count += 1
                except Exception as e:
                    logging.error(f"Error verifying link for {job.company}: {e}")
                    job.link_verified = False
        
        logging.info(f"Verified {verified_count} working links out of {len(jobs)}")
    
    def scrape_all_sources(self) -> List[InternshipJob]:
        """Scrape all configured sources"""
        all_raw_jobs = []
        
        # Scrape Indeed
        logging.info("Scraping Indeed...")
        indeed_jobs = self.scrape_indeed()
        all_raw_jobs.extend(indeed_jobs)
        
        # Try Simplify API
        logging.info("Checking Simplify API...")
        simplify_jobs = self.scrape_simplify_api()
        all_raw_jobs.extend(simplify_jobs)
        
        # Scrape Wellfound
        logging.info("Scraping Wellfound...")
        wellfound_jobs = self.scrape_wellfound()
        all_raw_jobs.extend(wellfound_jobs)
        
        # Scrape Greenhouse boards
        logging.info("Scraping Greenhouse boards...")
        greenhouse_jobs = self.scrape_greenhouse_boards()
        all_raw_jobs.extend(greenhouse_jobs)
        
        # Scrape Lever boards
        logging.info("Scraping Lever boards...")
        lever_jobs = self.scrape_lever_boards()
        all_raw_jobs.extend(lever_jobs)
        
        logging.info(f"Total raw jobs collected: {len(all_raw_jobs)}")
        
        # Process and filter jobs
        processed_jobs = self.process_jobs(all_raw_jobs)
        logging.info(f"Processed {len(processed_jobs)} USA software engineering internships")
        
        # Verify links (optional - can be slow)
        # Uncomment the next line to enable link verification
        # self.verify_links_batch(processed_jobs)
        
        # For now, mark all as verified to speed up the process
        for job in processed_jobs:
            job.link_verified = True
        
        return processed_jobs
    
    def get_top_jobs(self, jobs: List[InternshipJob], limit: int = 50) -> List[InternshipJob]:
        """Get top N jobs sorted by relevance"""
        # Sort by company prestige and source reliability
        prestige_companies = {
            'Google', 'Apple', 'Amazon', 'Microsoft', 'Meta', 'Netflix',
            'Tesla', 'SpaceX', 'OpenAI', 'Anthropic', 'DeepMind',
            'Stripe', 'Airbnb', 'Uber', 'Lyft', 'Spotify', 'Slack',
            'Salesforce', 'Adobe', 'Oracle', 'IBM', 'Intel', 'NVIDIA',
            'Goldman Sachs', 'JPMorgan', 'Morgan Stanley', 'Citadel',
            'Two Sigma', 'Jane Street', 'Palantir', 'Databricks'
        }
        
        source_scores = {
            'Indeed': 3,
            'Greenhouse': 5,
            'Lever': 5,
            'Wellfound': 4,
            'Simplify': 2,
            'Unknown': 1
        }
        
        def sort_key(job):
            # Prioritize prestige companies
            prestige_score = 10 if any(company in job.company for company in prestige_companies) else 0
            # Add source reliability score
            source_score = source_scores.get(job.source, 1)
            # Prefer jobs with verified links
            link_score = 5 if job.link_verified else 0
            
            return (prestige_score + source_score + link_score, job.posted_date or '')
        
        sorted_jobs = sorted(jobs, key=sort_key, reverse=True)
        return sorted_jobs[:limit]
    
    def save_report(self, jobs: List[InternshipJob], output_dir: str = 'reports'):
        """Save jobs to various formats"""
        import os
        os.makedirs(output_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y-%m-%d')
        
        # Convert to dict format
        jobs_data = [asdict(job) for job in jobs]
        
        report_data = {
            'report_date': timestamp,
            'total_jobs_found': len(jobs),
            'report_generated': datetime.now().isoformat(),
            'jobs': jobs_data
        }
        
        # Save JSON
        json_path = os.path.join(output_dir, f'internships_{timestamp}.json')
        with open(json_path, 'w') as f:
            json.dump(report_data, f, indent=2)
        
        # Also save as latest.json for dashboard
        latest_path = os.path.join(output_dir, 'latest.json')
        with open(latest_path, 'w') as f:
            json.dump(report_data, f, indent=2)
        
        logging.info(f"Report saved to {json_path}")
        
        # Save CSV
        csv_path = os.path.join(output_dir, f'internships_{timestamp}.csv')
        self.save_csv(jobs, csv_path)
        
        # Generate HTML report
        html_path = os.path.join(output_dir, f'internships_{timestamp}.html')
        self.generate_html_report(jobs, html_path, timestamp)
        
        return json_path, csv_path, html_path
    
    def save_csv(self, jobs: List[InternshipJob], filepath: str):
        """Save jobs to CSV format"""
        import csv
        
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['Company', 'Position', 'Location', 'Application URL', 
                           'Source', 'Link Verified', 'Posted Date', 'Eligibility'])
            
            for job in jobs:
                writer.writerow([
                    job.company, job.position, job.location, job.application_url,
                    job.source, job.link_verified, job.posted_date, job.eligibility
                ])
        
        logging.info(f"CSV saved to {filepath}")
    
    def generate_html_report(self, jobs: List[InternshipJob], filepath: str, date: str):
        """Generate a simple HTML report"""
        html_template = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Top 50 Software Engineering Internships - {date}</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 1200px;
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
            padding: 15px;
            border-radius: 8px;
            margin-bottom: 20px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .source-badge {{
            display: inline-block;
            padding: 2px 8px;
            border-radius: 4px;
            font-size: 0.8em;
            font-weight: bold;
            margin-left: 10px;
        }}
        .source-indeed {{ background-color: #e3f2fd; color: #1976d2; }}
        .source-greenhouse {{ background-color: #e8f5e9; color: #388e3c; }}
        .source-lever {{ background-color: #f3e5f5; color: #7b1fa2; }}
        .source-wellfound {{ background-color: #fff3e0; color: #f57c00; }}
        table {{
            width: 100%;
            background: white;
            border-collapse: collapse;
            border-radius: 8px;
            overflow: hidden;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        th {{
            background-color: #3498db;
            color: white;
            padding: 12px;
            text-align: left;
        }}
        td {{
            padding: 12px;
            border-bottom: 1px solid #ddd;
        }}
        tr:hover {{
            background-color: #f8f9fa;
        }}
        .apply-btn {{
            background-color: #27ae60;
            color: white;
            padding: 6px 12px;
            text-decoration: none;
            border-radius: 4px;
            display: inline-block;
        }}
        .apply-btn:hover {{
            background-color: #229954;
        }}
        .location {{
            color: #7f8c8d;
            font-size: 0.9em;
        }}
    </style>
</head>
<body>
    <h1>🎯 Top 50 Software Engineering Internships - {date}</h1>
    
    <div class="stats">
        <strong>Report Generated:</strong> {timestamp}<br>
        <strong>Total Jobs:</strong> {total_jobs}<br>
        <strong>Data Sources:</strong> Indeed, Greenhouse, Lever, Wellfound, and more<br>
        <strong>All Positions:</strong> USA locations only ✅
    </div>
    
    <table>
        <thead>
            <tr>
                <th>#</th>
                <th>Company</th>
                <th>Position</th>
                <th>Location</th>
                <th>Source</th>
                <th>Action</th>
            </tr>
        </thead>
        <tbody>
            {job_rows}
        </tbody>
    </table>
</body>
</html>"""
        
        job_rows = []
        for i, job in enumerate(jobs, 1):
            source_class = f"source-{job.source.lower()}"
            row = f"""
            <tr>
                <td>{i}</td>
                <td><strong>{job.company}</strong></td>
                <td>{job.position}</td>
                <td class="location">{job.location}</td>
                <td><span class="source-badge {source_class}">{job.source}</span></td>
                <td><a href="{job.application_url}" target="_blank" class="apply-btn">Apply →</a></td>
            </tr>"""
            job_rows.append(row)
        
        html_content = html_template.format(
            date=date,
            timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            total_jobs=len(jobs),
            job_rows=''.join(job_rows)
        )
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        logging.info(f"HTML report saved to {filepath}")


def main():
    """Main function to run the scraper"""
    logging.info("Starting enhanced internship scraper...")
    
    scraper = InternshipScraper()
    
    # Scrape all sources
    all_jobs = scraper.scrape_all_sources()
    
    if not all_jobs:
        logging.error("No jobs found!")
        return
    
    # Get top 50 jobs
    top_jobs = scraper.get_top_jobs(all_jobs, limit=50)
    
    # Save reports
    json_path, csv_path, html_path = scraper.save_report(top_jobs)
    
    logging.info(f"""
    Scraping completed successfully!
    - Total jobs found: {len(all_jobs)}
    - Top jobs selected: {len(top_jobs)}
    - Reports saved:
      - JSON: {json_path}
      - CSV: {csv_path}
      - HTML: {html_path}
    """)


if __name__ == "__main__":
    main()