#!/usr/bin/env python3
"""
Production Scraper Runner
This script ONLY runs real data scrapers, never mock data
"""

import sys
import logging
import os

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def main():
    """Run the production scraper"""
    logging.info("=== PRODUCTION SCRAPER ===")
    logging.info("Running real data collection from job sites...")
    
    try:
        # Try advanced scraper first (with JobSpy)
        logging.info("Attempting to use advanced scraper with JobSpy...")
        from advanced_scraper import main as advanced_main
        advanced_main()
        logging.info("Successfully completed scraping with advanced scraper")
        
    except Exception as e:
        logging.error(f"Advanced scraper failed: {e}")
        
        try:
            # Fallback to basic web scraper
            logging.info("Falling back to basic web scraper...")
            from basic_web_scraper import main as basic_scraper_main
            basic_scraper_main()
            logging.info("Successfully completed scraping with basic web scraper")
            
        except Exception as e2:
            logging.error(f"Basic web scraper also failed: {e2}")
            logging.error("="*50)
            logging.error("PRODUCTION SCRAPING FAILED")
            logging.error("Both scrapers encountered errors.")
            logging.error("This could be due to:")
            logging.error("- Network issues")
            logging.error("- Website changes")
            logging.error("- Rate limiting")
            logging.error("="*50)
            sys.exit(1)
    
    # Check if we got any data
    latest_file = 'reports/latest.json'
    if os.path.exists(latest_file):
        import json
        with open(latest_file, 'r') as f:
            data = json.load(f)
            job_count = len(data.get('jobs', []))
            
        if job_count == 0:
            logging.warning("No jobs found in the latest report!")
            logging.warning("The scrapers ran but returned no data.")
        else:
            logging.info(f"SUCCESS: Found {job_count} jobs!")
            logging.info(f"Reports saved in 'reports/' directory")
            logging.info("Open dashboard.html to view the results")
    else:
        logging.error("No report was generated!")

if __name__ == "__main__":
    main()