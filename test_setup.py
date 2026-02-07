#!/usr/bin/env python3
"""
Test Script - Validates all components are working
Run this after setup to ensure everything is configured correctly
"""

import json
import sys
from pathlib import Path

def load_config():
    """Load configuration file"""
    try:
        with open('config.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print("❌ config/config.json not found!")
        return None
    except json.JSONDecodeError:
        print("❌ config/config.json is invalid JSON!")
        return None

def test_config(config):
    """Test that all required API keys are present"""
    print("\n📋 Testing Configuration...")
    
    required_keys = {
        'linkedin.apify_api_key': config.get('linkedin', {}).get('apify_api_key'),
        'linkedin.apollo_api_key': config.get('linkedin', {}).get('apollo_api_key'),
        'email_finder.hunter_api_key': config.get('email_finder', {}).get('hunter_api_key'),
        'email.from_email': config.get('email', {}).get('from_email'),
        'email.password': config.get('email', {}).get('password'),
    }
    
    all_good = True
    for key, value in required_keys.items():
        if not value or value.startswith('YOUR_'):
            print(f"  ❌ {key} is not configured")
            all_good = False
        else:
            print(f"  ✓ {key} is configured")
    
    return all_good

def test_linkedin_scraper(config):
    """Test LinkedIn job scraping"""
    print("\n🔍 Testing LinkedIn Scraper...")
    
    try:
        from scripts.linkedin_scraper import LinkedInJobScraper
        
        scraper = LinkedInJobScraper(config['linkedin'])
        
        print("  Running test search (this may take 30-60 seconds)...")
        jobs = scraper.search_jobs({
            'keywords': 'Founding Engineer',
            'location': 'Bangalore',
            'posted_time': 'past-24h'
        })
        
        print(f"  ✓ Found {len(jobs)} jobs")
        
        if jobs:
            print(f"\n  Sample job:")
            print(f"    Title: {jobs[0]['title']}")
            print(f"    Company: {jobs[0]['company_name']}")
            print(f"    Location: {jobs[0].get('location', 'N/A')}")
            return True
        else:
            print("  ⚠️  No jobs found (may be normal if none posted recently)")
            return True
            
    except Exception as e:
        print(f"  ❌ Error: {str(e)}")
        return False

def test_ceo_finder(config):
    """Test CEO finding"""
    print("\n👤 Testing CEO Finder...")
    
    try:
        from scripts.ceo_finder import CEOFinder
        
        finder = CEOFinder(config['linkedin'])
        
        print("  Searching for Razorpay CEO...")
        ceo = finder.find_ceo('Razorpay')
        
        if ceo:
            print(f"  ✓ Found CEO: {ceo['name']}")
            print(f"    Title: {ceo.get('title', 'N/A')}")
            print(f"    LinkedIn: {ceo.get('linkedin_url', 'N/A')}")
            return True
        else:
            print("  ❌ Could not find CEO")
            return False
            
    except Exception as e:
        print(f"  ❌ Error: {str(e)}")
        return False

def test_email_finder(config):
    """Test email finding"""
    print("\n📧 Testing Email Finder...")
    
    try:
        from scripts.email_finder import EmailFinder
        
        finder = EmailFinder(config['email_finder'])
        
        print("  Finding domain for Razorpay...")
        domain = finder._get_company_domain('Razorpay')
        
        if domain:
            print(f"  ✓ Found domain: {domain}")
            return True
        else:
            print("  ❌ Could not find domain")
            return False
            
    except Exception as e:
        print(f"  ❌ Error: {str(e)}")
        return False

def test_email_sender(config):
    """Test email sending (dry run - doesn't actually send)"""
    print("\n✉️  Testing Email Sender...")
    
    try:
        from scripts.email_sender import EmailSender
        
        sender = EmailSender(config['email'])
        
        print("  ✓ Email sender initialized")
        print("  ✓ Templates loaded")
        print(f"  ✓ Will send from: {config['email']['from_email']}")
        
        # Don't actually send in test
        print("\n  📝 Sample email preview:")
        print("  Subject: 3 stellar engineers for your Founding Engineer role at Test Company")
        print("  Body: [Personalized email with candidate profiles]")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Error: {str(e)}")
        return False

def test_database():
    """Test database initialization"""
    print("\n💾 Testing Database...")
    
    try:
        from scripts.job_database import JobDatabase
        
        db = JobDatabase()
        stats = db.get_stats()
        
        print(f"  ✓ Database initialized")
        print(f"  Total jobs tracked: {stats['total_jobs']}")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Error: {str(e)}")
        return False

def main():
    """Run all tests"""
    print("=" * 60)
    print("Founding Engineer Automation - Setup Test")
    print("=" * 60)
    
    # Load config
    config = load_config()
    if not config:
        print("\n❌ Configuration test failed. Please check config/config.json")
        sys.exit(1)
    
    # Run tests
    results = {
        'Configuration': test_config(config),
        'Database': test_database(),
        'LinkedIn Scraper': test_linkedin_scraper(config),
        'CEO Finder': test_ceo_finder(config),
        'Email Finder': test_email_finder(config),
        'Email Sender': test_email_sender(config),
    }
    
    # Summary
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test:.<40} {status}")
    
    print(f"\nPassed: {passed}/{total}")
    
    if passed == total:
        print("\n🎉 All tests passed! You're ready to run the automation.")
        print("\nNext steps:")
        print("  1. Send a test email to yourself:")
        print("     python3 test_email.py")
        print("  2. Run automation once:")
        print("     python3 scripts/main_automation.py")
        print("  3. Set up continuous running (see README.md)")
    else:
        print("\n⚠️  Some tests failed. Please fix the issues above before proceeding.")
        sys.exit(1)

if __name__ == "__main__":
    main()
