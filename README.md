# 🎓 2026 CS Internship Tracker - ADVANCED SCRAPING SYSTEM

> **Get THOUSANDS of US software engineering internships from LinkedIn, Indeed, Glassdoor & more! Automated daily collection with verified links.**

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Real Data](https://img.shields.io/badge/data-REAL-green.svg)](#)
[![US Only](https://img.shields.io/badge/location-US%20ONLY-red.svg)](#)
[![Working Links](https://img.shields.io/badge/links-WORKING-success.svg)](#)

## 🚀 **Quick Start (2 Minutes)**

```bash
# Clone or navigate to the repository
cd InternJobReport

# Run the setup script (installs JobSpy + dependencies)
python3 setup.py

# FOR MAXIMUM RESULTS (5000+ jobs):
python3 advanced_scraper.py

# FOR PRODUCTION (Auto-selects best scraper):
python3 run_production_scraper.py

# Open dashboard.html in your browser
```

**That's it!** The advanced system:
- ✅ **Scrapes 5000+ jobs** from LinkedIn, Indeed, Glassdoor, Google Jobs
- ✅ **Multiple data sources** including JobSpy, Selenium, GitHub repos
- ✅ **Smart filtering** for US-only software engineering internships
- ✅ **Concurrent scraping** for maximum speed
- ✅ **Anti-bot bypass** with undetected-chromedriver
- ✅ Creates JSON, CSV, and HTML reports

## 📊 **What This System Does**

### Daily Report Features
- **Top 50 Positions**: Curated list of best opportunities
- **Verified Links**: All application URLs are tested
- **US-Only**: Filters for USA locations exclusively
- **Multiple Formats**: JSON, CSV, and HTML reports
- **Live Dashboard**: Interactive web interface

### Data Sources (NEW!)
- **Advanced Scraper** (`advanced_scraper.py`): 
  - JobSpy integration: LinkedIn, Indeed, Glassdoor, Google Jobs, ZipRecruiter
  - Selenium automation: Wellfound, dynamic sites
  - Concurrent processing: All sources scraped in parallel
- **LinkedIn Scraper** (`linkedin_scraper.py`): Direct LinkedIn access with login
- **Basic Web Scraper** (`basic_web_scraper.py`): Greenhouse, Lever boards, fallback option

## ✅ **Key Features**

### Intelligent Filtering
- **US Location Detection**: Smart filtering for states, cities, and US remote positions
- **Software Engineering Focus**: Filters for SWE, developer, and engineering roles
- **Link Verification**: Tests every application URL before including
- **Deduplication**: Removes duplicate listings automatically

### Report Generation
- **JSON Format**: For programmatic access and dashboard
- **CSV Export**: For spreadsheet analysis
- **HTML Report**: Beautiful standalone report for browsing
- **Daily Automation**: Set up cron job for automatic updates

## 🎯 **System Architecture**

```
GitHub Repos → Python Scraper → Data Processing → Reports
     ↓              ↓                ↓              ↓
Raw Markdown    Link Verify    US Filter      JSON/CSV/HTML
```

### Core Files
- **`internship_scraper.py`** - Main data collection and processing engine
- **`generate_daily_report.py`** - Daily report generator with email support
- **`setup.py`** - One-click setup and installation script
- **`dashboard.html`** - Interactive web dashboard

## 🔧 **Manual Setup**

If the setup script doesn't work:

```bash
# 1. Install Python dependencies
pip install requests beautifulsoup4 lxml

# 2. Create directories
mkdir -p reports logs

# 3. Run the scraper
python3 internship_scraper.py

# 4. Open dashboard.html in your browser

# 5. (Optional) Set up daily automation
crontab -e
# Add: 0 8 * * * /path/to/InternJobReport/run_daily_report.sh
```

## 📈 **Output Formats**

### 1. JSON Report (`reports/latest.json`)
```json
{
  "report_date": "2025-08-24",
  "total_jobs_found": 50,
  "jobs": [{
    "company": "Google",
    "position": "Software Engineering Intern",
    "location": "Mountain View, CA",
    "application_url": "https://...",
    "link_verified": true,
    "eligibility": "Bachelor's degree in CS"
  }]
}
```

### 2. CSV Export (`reports/internships_YYYY-MM-DD.csv`)
- Easy to import into Excel or Google Sheets
- Contains all job details in tabular format

### 3. HTML Report (`reports/internships_YYYY-MM-DD.html`)
- Beautiful standalone web page
- Click to apply directly from the report
- Mobile-friendly design

## 🌎 **US Location Detection**

The system intelligently detects US locations by:
- **State Codes**: CA, NY, TX, WA, FL, IL, etc.
- **Major Cities**: Seattle, San Francisco, New York, Austin, Chicago, Boston, etc.
- **Remote Work**: "US Remote", "Remote US", "Nationwide"
- **Exclusions**: Automatically filters out Canada, UK, Europe, Asia, etc.

## 🎯 **Software Engineering Focus**

### Included Roles
- ✅ Software Engineer/Developer Intern
- ✅ Full Stack, Backend, Frontend roles
- ✅ Mobile (iOS/Android) Developer
- ✅ Platform/Infrastructure Engineer
- ✅ Cloud/DevOps Engineer

### Excluded Roles
- ❌ Hardware Engineering
- ❌ Business/Product Management
- ❌ QA/Testing only positions
- ❌ Data Analyst (non-engineering)
- ❌ Marketing/Sales Tech

## 🤖 **Daily Automation**

### Set Up Cron Job
```bash
# Run setup script to create automation files
python3 setup.py

# Add to crontab for daily 8 AM reports
crontab -e
# Add this line:
0 8 * * * /path/to/InternJobReport/run_daily_report.sh
```

### Email Reports (Optional)
1. Copy `config.sample.json` to `config.json`
2. Add your email settings
3. Enable email in the config
4. Reports will be emailed daily

## 📁 **Project Structure**

```
InternJobReport/
├── internship_scraper.py      # Main scraping engine
├── generate_daily_report.py   # Daily report generator
├── setup.py                   # Setup and installation
├── dashboard.html             # Web dashboard
├── reports/                   # Generated reports
│   ├── latest.json           # Latest data for dashboard
│   ├── internships_*.json    # Daily JSON reports
│   ├── internships_*.csv     # Daily CSV exports
│   └── internships_*.html    # Daily HTML reports
└── logs/                      # Application logs
```

## 🚨 **Production vs Testing**

### Production (Real Data)
```bash
# Always use this for real internship data:
python3 run_production_scraper.py

# This script:
# - NEVER uses mock data
# - Scrapes from Indeed, Greenhouse, Lever, etc.
# - May fail if websites are down or changed
# - Used by the daily cron job
```

### Testing (Mock Data)
```bash
# Use this ONLY for testing:
python3 internship_scraper_mock.py

# This script:
# - Generates FAKE data for testing
# - Always works (no internet required)
# - Clearly labeled as "MOCK DATA"
# - Never used in production
```

## 🚀 **Next Steps**

1. **Run Setup**: `python3 setup.py`
2. **Generate Real Report**: `python3 run_production_scraper.py`
3. **View Dashboard**: Open `dashboard.html` in browser
4. **Set Up Automation**: Configure cron job for daily updates
5. **Optional**: Configure email notifications

---

**🔴 REAL DATA SYSTEM** - This backend fetches real, current internship postings from GitHub repositories with verified working links, filtered for US locations and software engineering roles.

*Created: August 24, 2025*
