# Advanced Scraping Guide - Get Thousands of Jobs

## Overview

The advanced scraping system can fetch thousands of internship positions from multiple sources:
- **JobSpy**: LinkedIn, Indeed, Glassdoor, Google Jobs, ZipRecruiter
- **Selenium**: JavaScript-heavy sites like Wellfound
- **Direct APIs**: Company career pages
- **GitHub**: Community-maintained internship lists

## Setup

### 1. Install Dependencies
```bash
# Basic setup
python3 setup.py

# If setup.py fails, install manually:
pip install python-jobspy selenium undetected-chromedriver pandas fake-useragent python-dotenv beautifulsoup4 lxml
```

### 2. Configure Credentials (Optional)
```bash
# Copy example config
cp .env.example .env

# Edit .env with your credentials
# LinkedIn credentials enable more results
```

### 3. Install Chrome/Chromium
The Selenium scrapers require Chrome browser installed on your system.

## Usage

### Run Advanced Scraper (Recommended)
```bash
# This uses JobSpy and all available sources
python3 advanced_scraper.py
```

### Run Production Scraper
```bash
# This automatically tries the best scraper available
python3 run_production_scraper.py
```

### Run LinkedIn Scraper (Requires Login)
```bash
# Set credentials in .env first
python3 linkedin_scraper.py
```

## Expected Results

### With JobSpy Installed
- **5,000-10,000+ jobs** per run
- Sources: LinkedIn, Indeed, Glassdoor, Google Jobs, ZipRecruiter
- Multiple search queries and locations
- Automatic deduplication

### Without JobSpy (Fallback)
- **100-500 jobs** per run
- Sources: GitHub repos, company pages
- Limited but still useful

## Data Sources Breakdown

### 1. JobSpy (Primary)
- **LinkedIn**: Best source, but rate limited (~1000 jobs max)
- **Indeed**: No rate limiting, excellent source
- **Glassdoor**: Good for salary data
- **Google Jobs**: Aggregates from multiple sources
- **ZipRecruiter**: Additional listings

### 2. Selenium Scrapers
- **Wellfound/AngelList**: Startup internships
- **Company career pages**: Direct from source
- Uses undetected-chromedriver to bypass anti-bot

### 3. GitHub Repositories
- SimplifyJobs/Summer2026-Internships
- speedyapply/2026-SWE-College-Jobs
- Community maintained, structured data

## Filtering Logic

All scrapers filter for:
- ✅ **USA locations only**
- ✅ **Software engineering roles**
- ✅ **Internship positions**
- ✅ **Posted within 30 days**

## Output Files

```
reports/
├── internships_YYYY-MM-DD_advanced.json  # Full dataset
├── internships_YYYY-MM-DD_advanced.csv   # Spreadsheet format
├── internships_YYYY-MM-DD_advanced.html  # Top 100 for browsing
└── latest.json                           # For dashboard
```

## Troubleshooting

### "No module named 'jobspy'"
```bash
pip install python-jobspy
```

### "403 Forbidden" errors
This is normal - some sites block scrapers. The system has fallbacks.

### "No jobs found"
1. Check internet connection
2. Try different search queries
3. Some sites may be temporarily down

### LinkedIn login issues
1. Use a dedicated account (not your main)
2. Complete any security challenges manually first
3. Consider using cookies from a manual login

## Performance Tips

### 1. Use Multiple Search Queries
The scraper searches for various terms:
- "software engineer intern 2026"
- "backend engineer intern"
- "frontend engineer intern"
- etc.

### 2. Search Multiple Locations
Searches major tech hubs:
- San Francisco, New York, Seattle
- Austin, Boston, Los Angeles
- "United States" (nationwide)

### 3. Run Periodically
- Companies post new positions daily
- Run the scraper every few days
- Set up cron job for automation

## Rate Limiting & Ethics

### Built-in Protections
- Random delays between requests
- User-agent rotation
- Respects robots.txt
- Automatic retry with backoff

### Best Practices
1. Don't run too frequently (max 2-3 times/day)
2. Use the data responsibly
3. Consider using proxies for heavy usage
4. Respect website terms of service

## Advanced Configuration

### Using Proxies
```python
# In advanced_scraper.py
scraper = AdvancedInternshipScraper(use_proxies=True)
```

### Custom Search Queries
Edit `search_queries` list in `advanced_scraper.py`:
```python
search_queries = [
    "machine learning intern",
    "data engineer intern",
    "devops intern"
]
```

### Adjust Job Limits
```python
# In scrape_with_jobspy()
results_wanted=200  # Increase for more results
```

## FAQ

**Q: Is this legal?**
A: Web scraping public data is generally legal, but check each site's terms of service.

**Q: Why does LinkedIn require login?**
A: LinkedIn restricts job data to logged-in users and has strong anti-bot measures.

**Q: Can I get more than 10,000 jobs?**
A: Yes, by running multiple searches and expanding search terms/locations.

**Q: How accurate is the data?**
A: Very accurate - we verify links and filter extensively. Some postings may expire.

**Q: Can I customize the filters?**
A: Yes, edit the `is_usa_location()` and `is_software_engineering_role()` methods.

## Support

Check logs for detailed error information:
- `advanced_scraper.log`
- `internship_scraper.log`

For issues, ensure all dependencies are installed and check your internet connection.