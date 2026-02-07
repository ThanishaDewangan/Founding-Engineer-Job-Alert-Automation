"""
Founding Engineer Job Alert Automation
Main orchestration script that monitors LinkedIn jobs and sends personalized emails to CEOs
"""

import os
import time
import json
from datetime import datetime
from linkedin_scraper import LinkedInJobScraper
from ceo_finder import CEOFinder
from email_finder import EmailFinder
from email_sender import EmailSender
from job_database import JobDatabase

class FoundingEngineerAutomation:
    def __init__(self, config_path='config.json'):
        """Initialize the automation with configuration"""
        with open(config_path, 'r') as f:
            self.config = json.load(f)
        
        self.db = JobDatabase()
        self.scraper = LinkedInJobScraper(self.config['linkedin'])
        self.ceo_finder = CEOFinder(self.config['linkedin'])
        self.email_finder = EmailFinder(self.config['email_finder'])
        self.email_sender = EmailSender(self.config['email'])
        
        self.search_params = {
            'keywords': 'Founding Engineer',
            'location': 'Bangalore',
            'posted_time': 'past-24h'  # Check jobs from last 24 hours
        }
    
    def run_automation_cycle(self):
        """Run one complete automation cycle"""
        print(f"\n{'='*60}")
        print(f"Starting automation cycle at {datetime.now()}")
        print(f"{'='*60}\n")
        
        # Step 1: Scrape new jobs
        print("Step 1: Scraping LinkedIn for new jobs...")
        jobs = self.scraper.search_jobs(self.search_params)
        print(f"Found {len(jobs)} jobs matching criteria")
        
        new_jobs = self.db.filter_new_jobs(jobs)
        print(f"New jobs (not previously processed): {len(new_jobs)}")
        
        if not new_jobs:
            print("No new jobs to process. Waiting for next cycle.")
            return
        
        # Step 2: Process each new job
        for idx, job in enumerate(new_jobs, 1):
            print(f"\n--- Processing Job {idx}/{len(new_jobs)} ---")
            print(f"Company: {job['company_name']}")
            print(f"Title: {job['title']}")
            print(f"LinkedIn Job URL: {job['job_url']}")
            
            try:
                # Step 3: Find CEO LinkedIn profile
                print("  → Finding CEO LinkedIn profile...")
                ceo_profile = self.ceo_finder.find_ceo(job['company_name'])
                
                if not ceo_profile:
                    print("  ✗ Could not find CEO profile. Skipping.")
                    self.db.mark_job_processed(job['job_id'], status='no_ceo_found')
                    continue
                
                print(f"  ✓ Found CEO: {ceo_profile['name']}")
                print(f"    LinkedIn: {ceo_profile['linkedin_url']}")
                
                # Step 4: Find CEO's email
                print("  → Finding CEO's work email...")
                email = self.email_finder.find_email(ceo_profile, job['company_name'])
                
                if not email:
                    print("  ✗ Could not find email. Skipping.")
                    self.db.mark_job_processed(job['job_id'], status='no_email_found')
                    continue
                
                print(f"  ✓ Found email: {email}")
                
                # Step 5: Determine company sector for personalization
                sector = self._detect_sector(job['company_name'], job.get('description', ''))
                print(f"  → Detected sector: {sector}")
                
                # Step 6: Send personalized email
                print("  → Sending personalized email...")
                email_sent = self.email_sender.send_email(
                    to_email=email,
                    ceo_name=ceo_profile['name'],
                    company_name=job['company_name'],
                    job_title=job['title'],
                    sector=sector
                )
                
                if email_sent:
                    print("  ✓ Email sent successfully!")
                    self.db.mark_job_processed(
                        job['job_id'], 
                        status='email_sent',
                        ceo_email=email,
                        ceo_name=ceo_profile['name']
                    )
                else:
                    print("  ✗ Failed to send email.")
                    self.db.mark_job_processed(job['job_id'], status='email_failed')
                
                # Rate limiting - be respectful
                time.sleep(5)
                
            except Exception as e:
                print(f"  ✗ Error processing job: {str(e)}")
                self.db.mark_job_processed(job['job_id'], status='error', error=str(e))
                continue
        
        print(f"\n{'='*60}")
        print(f"Automation cycle completed at {datetime.now()}")
        print(f"{'='*60}\n")
    
    def _detect_sector(self, company_name, description):
        """Detect company sector for email personalization"""
        description_lower = description.lower()
        company_lower = company_name.lower()
        
        # Simple keyword-based detection
        if any(word in description_lower or word in company_lower for word in ['fintech', 'banking', 'payment', 'finance']):
            return 'fintech'
        elif any(word in description_lower or word in company_lower for word in ['saas', 'b2b', 'enterprise', 'software']):
            return 'b2b_saas'
        elif any(word in description_lower or word in company_lower for word in ['ai', 'ml', 'machine learning', 'artificial intelligence']):
            return 'ai_ml'
        elif any(word in description_lower or word in company_lower for word in ['ecommerce', 'marketplace', 'd2c', 'retail']):
            return 'ecommerce'
        elif any(word in description_lower or word in company_lower for word in ['health', 'medical', 'healthcare']):
            return 'healthtech'
        else:
            return 'general_tech'
    
    def run_continuous(self, interval_hours=2):
        """Run automation continuously with specified interval"""
        print("Starting continuous automation...")
        print(f"Will check for new jobs every {interval_hours} hours")
        print("Press Ctrl+C to stop\n")
        
        while True:
            try:
                self.run_automation_cycle()
                print(f"\nSleeping for {interval_hours} hours...")
                time.sleep(interval_hours * 3600)
            except KeyboardInterrupt:
                print("\n\nStopping automation. Goodbye!")
                break
            except Exception as e:
                print(f"\n\nUnexpected error: {str(e)}")
                print("Waiting 30 minutes before retry...")
                time.sleep(1800)

if __name__ == "__main__":
    automation = FoundingEngineerAutomation()
    
    # Run once for testing
    # automation.run_automation_cycle()
    
    # Run continuously (every 2 hours)
    automation.run_continuous(interval_hours=2)
