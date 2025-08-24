# Installation Guide

## Quick Install

```bash
# Option 1: Use the setup script
python3 setup.py

# Option 2: Use the shell script
chmod +x install_dependencies.sh
./install_dependencies.sh

# Option 3: Use pip with requirements.txt
pip install --user -r requirements.txt
```

## Manual Installation

If the above methods fail, install core dependencies manually:

```bash
# Upgrade pip first
python3 -m pip install --upgrade pip --user

# Core dependencies (required)
pip install --user requests beautifulsoup4 lxml pandas

# Selenium for dynamic sites (recommended)
pip install --user selenium undetected-chromedriver

# JobSpy for maximum results (optional but recommended)
pip install --user jobspy
```

## Troubleshooting

### "No matching distribution found for jobspy"
JobSpy may not be available on all systems. The scraper will still work without it, just with fewer data sources.

### Permission errors
Use `--user` flag with pip to install in your user directory:
```bash
pip install --user <package>
```

### Old pip version
Upgrade pip first:
```bash
python3 -m pip install --upgrade pip --user
```

## Verify Installation

Test that the system works:
```bash
# Run the basic scraper
python3 basic_web_scraper.py

# Or run the production scraper
python3 run_production_scraper.py
```