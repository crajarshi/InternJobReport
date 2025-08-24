#!/bin/bash
# Daily Internship Report Cron Script
# This runs the PRODUCTION scraper, not mock data

# Change to script directory
cd "/Users/rajarshichakraborty/Downloads/InternJobReport"

# Run the production scraper
/Applications/Xcode.app/Contents/Developer/usr/bin/python3 run_production_scraper.py >> logs/cron.log 2>&1

# Check if successful
if [ $? -eq 0 ]; then
    echo "[$(date)] Production scraper completed successfully" >> logs/cron.log
else
    echo "[$(date)] Production scraper failed" >> logs/cron.log
    echo "[$(date)] Note: This uses real data sources which may fail due to network issues" >> logs/cron.log
fi
