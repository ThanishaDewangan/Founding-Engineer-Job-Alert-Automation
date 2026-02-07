"""
LinkedIn Job Scraper
Scrapes LinkedIn jobs using Apify (or alternative: Bright Data, ScrapingBee)
"""

import os
import requests
import time
from typing import List, Dict

class LinkedInJobScraper:
    def __init__(self, config):
        """
        Initialize scraper with API credentials
        
        Options:
        1. Apify - Has LinkedIn job scraper actor
        2. Bright Data - Has LinkedIn datasets
        3. ScrapingBee - General scraping with LinkedIn support
        4. Direct scraping with selenium (more fragile)
        """
        self.api_key = config.get('apify_api_key')
        self.method = config.get('method', 'apify')  # apify, brightdata, or selenium
        
    def search_jobs(self, params: Dict) -> List[Dict]:
        """
        Search for jobs on LinkedIn
        
        Args:
            params: Dictionary with 'keywords', 'location', 'posted_time'
        
        Returns:
            List of job dictionaries
        """
        if self.method == 'apify':
            return self._search_apify(params)
        elif self.method == 'selenium':
            return self._search_selenium(params)
        else:
            raise ValueError(f"Unknown scraping method: {self.method}")
    
    def _search_apify(self, params: Dict) -> List[Dict]:
        """Use Apify's LinkedIn Jobs Scraper"""
        
        # Apify Actor for LinkedIn Jobs
        actor_id = "bebity/linkedin-jobs-scraper"
        
        # Prepare input for the actor
        run_input = {
            "searches": [{
                "keywords": params['keywords'],
                "location": params['location'],
                "datePosted": params.get('posted_time', 'past-24h')
            }],
            "maxResults": 50
        }
        
        # Run the actor
        print(f"  Starting Apify actor run...")
        response = requests.post(
            f"https://api.apify.com/v2/acts/{actor_id}/runs",
            params={"token": self.api_key},
            json=run_input
        )
        
        if response.status_code != 201:
            print(f"  Error starting Apify run: {response.text}")
            return []
        
        run_id = response.json()['data']['id']
        print(f"  Run ID: {run_id}")
        
        # Wait for completion
        print("  Waiting for scraping to complete...")
        max_wait = 300  # 5 minutes
        waited = 0
        
        while waited < max_wait:
            status_response = requests.get(
                f"https://api.apify.com/v2/acts/{actor_id}/runs/{run_id}",
                params={"token": self.api_key}
            )
            
            status = status_response.json()['data']['status']
            
            if status == 'SUCCEEDED':
                print("  ✓ Scraping completed!")
                break
            elif status in ['FAILED', 'ABORTED', 'TIMED-OUT']:
                print(f"  ✗ Scraping {status}")
                return []
            
            time.sleep(10)
            waited += 10
        
        # Get results
        dataset_id = status_response.json()['data']['defaultDatasetId']
        results_response = requests.get(
            f"https://api.apify.com/v2/datasets/{dataset_id}/items",
            params={"token": self.api_key, "format": "json"}
        )
        
        if results_response.status_code != 200:
            print(f"  Error fetching results: {results_response.text}")
            return []
        
        jobs_data = results_response.json()
        
        # Normalize the data
        jobs = []
        for job in jobs_data:
            jobs.append({
                'job_id': job.get('id', job.get('jobId')),
                'title': job.get('title'),
                'company_name': job.get('companyName'),
                'location': job.get('location'),
                'description': job.get('description', ''),
                'job_url': job.get('link', job.get('url')),
                'posted_date': job.get('postedDate'),
                'company_url': job.get('companyUrl'),
                'scraped_at': time.time()
            })
        
        return jobs
    
    def _search_selenium(self, params: Dict) -> List[Dict]:
        """
        Fallback: Direct scraping with Selenium
        Note: Less reliable, requires LinkedIn session management
        """
        from selenium import webdriver
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        from selenium.webdriver.chrome.options import Options
        
        chrome_options = Options()
        chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        
        driver = webdriver.Chrome(options=chrome_options)
        
        try:
            # Build LinkedIn jobs search URL
            keywords = params['keywords'].replace(' ', '%20')
            location = params['location'].replace(' ', '%20')
            
            # Map posted_time to LinkedIn's filter
            time_filters = {
                'past-24h': 'r86400',
                'past-week': 'r604800',
                'past-month': 'r2592000'
            }
            time_filter = time_filters.get(params.get('posted_time', 'past-24h'), 'r86400')
            
            url = f"https://www.linkedin.com/jobs/search/?keywords={keywords}&location={location}&f_TPR={time_filter}"
            
            print(f"  Navigating to: {url}")
            driver.get(url)
            
            # Wait for job cards to load
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CLASS_NAME, "job-search-card"))
            )
            
            time.sleep(3)  # Additional wait for dynamic content
            
            # Extract job cards
            job_cards = driver.find_elements(By.CLASS_NAME, "job-search-card")
            
            jobs = []
            for card in job_cards[:20]:  # Limit to first 20
                try:
                    title = card.find_element(By.CLASS_NAME, "base-search-card__title").text
                    company = card.find_element(By.CLASS_NAME, "base-search-card__subtitle").text
                    location = card.find_element(By.CLASS_NAME, "job-search-card__location").text
                    job_link = card.find_element(By.CLASS_NAME, "base-card__full-link").get_attribute("href")
                    
                    # Extract job ID from URL
                    job_id = job_link.split('/')[-1].split('?')[0] if job_link else None
                    
                    jobs.append({
                        'job_id': job_id,
                        'title': title,
                        'company_name': company,
                        'location': location,
                        'job_url': job_link,
                        'scraped_at': time.time()
                    })
                except Exception as e:
                    print(f"  Error extracting job card: {e}")
                    continue
            
            return jobs
            
        finally:
            driver.quit()

# Alternative implementation notes for production:
"""
PRODUCTION RECOMMENDATIONS:

1. Apify (Recommended - Most Reliable)
   - Actor: "bebity/linkedin-jobs-scraper"
   - Cost: ~$50-100/month for moderate usage
   - Pros: Maintained, handles anti-bot, reliable
   - Setup: Just need API key

2. Bright Data
   - Has dedicated LinkedIn datasets
   - Cost: Usage-based, can be expensive
   - Pros: Very robust, legal compliance
   
3. PhantomBuster
   - Has LinkedIn Job Search phantom
   - Cost: $50-300/month
   - Pros: Easy to use, cloud-based

4. RapidAPI LinkedIn alternatives
   - Several providers offer LinkedIn job APIs
   - Variable quality and pricing

For MVP: Start with Apify (most reliable)
For Scale: Consider Bright Data or custom scraper with residential proxies
"""
