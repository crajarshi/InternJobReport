#!/usr/bin/env python3
"""
Setup script for the Internship Tracker
Creates necessary directories and installs dependencies
"""

import os
import sys
import subprocess
import platform

def create_directories():
    """Create necessary directories"""
    directories = ['reports', 'logs']
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✓ Created directory: {directory}")

def install_dependencies():
    """Install Python dependencies"""
    dependencies = [
        'requests',
        'beautifulsoup4',
        'lxml',
        'html5lib',
        'jobspy',  # Correct package name
        'selenium',
        'undetected-chromedriver',
        'pandas',
        'fake-useragent',
        'python-dotenv'
    ]
    
    print("\nInstalling Python dependencies...")
    
    # First, try to upgrade pip
    try:
        print("Upgrading pip...")
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', '--upgrade', 'pip'])
        print("✓ Pip upgraded successfully")
    except:
        print("⚠ Could not upgrade pip, continuing with current version")
    
    # Install dependencies
    failed_deps = []
    for dep in dependencies:
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', '--user', dep])
            print(f"✓ Installed: {dep}")
        except subprocess.CalledProcessError as e:
            print(f"✗ Failed to install {dep}: {e}")
            failed_deps.append(dep)
    
    # Special handling for jobspy
    if 'jobspy' in failed_deps:
        print("\n⚠ JobSpy installation failed. This is optional but recommended.")
        print("The system will still work with other scrapers.")
        print("To install JobSpy manually later, try:")
        print("pip install --user jobspy")
        failed_deps.remove('jobspy')
    
    return len(failed_deps) == 0

def create_cron_script():
    """Create a script for cron job"""
    script_content = f"""#!/bin/bash
# Daily Internship Report Cron Script
# This runs the PRODUCTION scraper, not mock data

# Change to script directory
cd "{os.path.dirname(os.path.abspath(__file__))}"

# Run the production scraper
{sys.executable} run_production_scraper.py >> logs/cron.log 2>&1

# Check if successful
if [ $? -eq 0 ]; then
    echo "[$(date)] Production scraper completed successfully" >> logs/cron.log
else
    echo "[$(date)] Production scraper failed" >> logs/cron.log
    echo "[$(date)] Note: This uses real data sources which may fail due to network issues" >> logs/cron.log
fi
"""
    
    script_path = 'run_daily_report.sh'
    with open(script_path, 'w') as f:
        f.write(script_content)
    
    # Make executable
    os.chmod(script_path, 0o755)
    print(f"✓ Created cron script: {script_path}")
    
    return script_path

def setup_cron_job():
    """Setup cron job for daily execution"""
    cron_script_path = os.path.abspath('run_daily_report.sh')
    
    print("\nTo set up daily automation, add this line to your crontab:")
    print("(Run 'crontab -e' to edit your crontab)")
    print("\n# Run internship report daily at 8 AM")
    print(f"0 8 * * * {cron_script_path}")
    print("\nAlternatively, for testing (every hour):")
    print(f"0 * * * * {cron_script_path}")

def run_initial_test():
    """Run an initial test of the scraper"""
    print("\nWould you like to test the system? (y/n): ", end='')
    response = input().strip().lower()
    
    if response == 'y':
        print("\nRunning production scraper to test the system...")
        try:
            subprocess.check_call([sys.executable, 'run_production_scraper.py'])
            print("\n✓ Scraping completed successfully!")
            print("Check the 'reports' directory for generated files.")
        except subprocess.CalledProcessError as e:
            print(f"\n✗ Scraper failed: {e}")
            print("\nThis might be due to:")
            print("- Missing dependencies (run setup.py again)")
            print("- Network issues")
            print("- Website changes")

def main():
    """Main setup function"""
    print("=== Internship Tracker Setup ===\n")
    
    # Create directories
    create_directories()
    
    # Install dependencies
    if not install_dependencies():
        print("\n✗ Setup failed due to dependency installation issues")
        sys.exit(1)
    
    # Create cron script
    create_cron_script()
    
    # Show cron setup instructions
    setup_cron_job()
    
    # Create sample config
    print("\nCreating sample configuration file...")
    subprocess.call([sys.executable, 'generate_daily_report.py', '--create-config'])
    
    print("\n=== Setup Complete! ===")
    print("\nNext steps:")
    print("1. Run 'python3 advanced_scraper.py' for maximum results (5000+ jobs)")
    print("2. Run 'python3 run_production_scraper.py' for automatic best scraper")
    print("3. Set up the cron job for daily automation (see instructions above)")
    print("4. Configure LinkedIn credentials in .env for more results (optional)")
    
    # Offer to run test
    run_initial_test()

if __name__ == "__main__":
    main()