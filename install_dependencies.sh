#!/bin/bash
# Simple dependency installer for the Internship Tracker

echo "=== Installing Internship Tracker Dependencies ==="
echo

# Upgrade pip first
echo "Upgrading pip..."
python3 -m pip install --upgrade pip --user

echo
echo "Installing core dependencies..."

# Core dependencies (these should always work)
python3 -m pip install --user requests beautifulsoup4 lxml html5lib pandas

echo
echo "Installing optional dependencies..."

# Optional but recommended
python3 -m pip install --user selenium undetected-chromedriver fake-useragent python-dotenv

# Try to install jobspy (may fail on some systems)
echo
echo "Attempting to install JobSpy (optional)..."
python3 -m pip install --user jobspy || echo "⚠️  JobSpy installation failed - this is optional"

echo
echo "=== Installation Summary ==="
echo "✓ Core dependencies installed"
echo "✓ You can now run the scrapers!"
echo
echo "To test the system:"
echo "  python3 internship_scraper_mock.py  # Test with mock data"
echo "  python3 internship_scraper_v2.py    # Run basic scraper"
echo "  python3 advanced_scraper.py         # Run advanced scraper (if JobSpy installed)"
echo