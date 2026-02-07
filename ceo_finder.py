"""
CEO Finder
Finds the CEO/Founder LinkedIn profile for a given company
"""

import requests
import time
from typing import Optional, Dict

class CEOFinder:
    def __init__(self, config):
        """
        Initialize CEO finder with API credentials
        
        Options:
        1. Apollo.io - Best for finding people at companies
        2. Hunter.io - Domain search
        3. LinkedIn Sales Navigator API (expensive)
        4. Scraped LinkedIn search
        """
        self.apollo_api_key = config.get('apollo_api_key')
        self.method = config.get('ceo_finder_method', 'apollo')
        
    def find_ceo(self, company_name: str) -> Optional[Dict]:
        """
        Find CEO/Founder of a company
        
        Args:
            company_name: Name of the company
        
        Returns:
            Dictionary with CEO info: name, linkedin_url, title
        """
        if self.method == 'apollo':
            return self._find_ceo_apollo(company_name)
        else:
            return self._find_ceo_linkedin_search(company_name)
    
    def _find_ceo_apollo(self, company_name: str) -> Optional[Dict]:
        """Use Apollo.io to find CEO"""
        
        # Apollo.io People Search API
        url = "https://api.apollo.io/v1/mixed_people/search"
        
        headers = {
            'Cache-Control': 'no-cache',
            'Content-Type': 'application/json',
            'X-Api-Key': self.apollo_api_key
        }
        
        # Search for CEO/Founder at the company
        data = {
            "q_organization_name": company_name,
            "person_titles": ["CEO", "Co-Founder", "Founder", "Chief Executive Officer", "Founder & CEO"],
            "page": 1,
            "per_page": 5
        }
        
        try:
            response = requests.post(url, json=data, headers=headers)
            
            if response.status_code != 200:
                print(f"    Apollo API error: {response.status_code}")
                return None
            
            result = response.json()
            
            if not result.get('people') or len(result['people']) == 0:
                print(f"    No CEO found for {company_name}")
                return None
            
            # Get the first result (most likely the CEO)
            ceo = result['people'][0]
            
            return {
                'name': ceo.get('name'),
                'title': ceo.get('title'),
                'linkedin_url': ceo.get('linkedin_url'),
                'email': ceo.get('email'),  # Apollo sometimes has emails
                'company': company_name
            }
            
        except Exception as e:
            print(f"    Error finding CEO with Apollo: {e}")
            return None
    
    def _find_ceo_linkedin_search(self, company_name: str) -> Optional[Dict]:
        """
        Fallback: Search LinkedIn directly
        Note: This requires scraping LinkedIn search results
        """
        from selenium import webdriver
        from selenium.webdriver.common.by import By
        from selenium.webdriver.chrome.options import Options
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        
        chrome_options = Options()
        chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        
        driver = webdriver.Chrome(options=chrome_options)
        
        try:
            # Build LinkedIn people search URL
            search_query = f"{company_name} CEO founder"
            encoded_query = search_query.replace(' ', '%20')
            
            url = f"https://www.linkedin.com/search/results/people/?keywords={encoded_query}"
            
            driver.get(url)
            time.sleep(3)
            
            # Extract first result
            try:
                first_result = WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.CLASS_NAME, "reusable-search__result-container"))
                )
                
                name_element = first_result.find_element(By.CLASS_NAME, "entity-result__title-text")
                name = name_element.text.split('\n')[0]
                
                title_element = first_result.find_element(By.CLASS_NAME, "entity-result__primary-subtitle")
                title = title_element.text
                
                profile_link = first_result.find_element(By.CLASS_NAME, "app-aware-link").get_attribute("href")
                
                return {
                    'name': name,
                    'title': title,
                    'linkedin_url': profile_link,
                    'company': company_name
                }
                
            except Exception as e:
                print(f"    Error extracting LinkedIn profile: {e}")
                return None
                
        finally:
            driver.quit()
    
    def _find_ceo_manual_linkedin_api(self, company_name: str) -> Optional[Dict]:
        """
        Alternative: Use LinkedIn API directly (requires partnership)
        This is shown for completeness but requires LinkedIn API access
        """
        # This requires official LinkedIn API partnership
        # Not available for most developers
        # Keeping as reference
        pass

# Alternative services for production:
"""
PRODUCTION RECOMMENDATIONS:

1. Apollo.io (Recommended)
   - Cost: $49-149/month
   - Pros: Best data quality, has emails too
   - Cons: Rate limits
   - Setup: Get API key from apollo.io

2. RocketReach
   - Similar to Apollo
   - Cost: $50-200/month
   - Good for email finding

3. Clearbit
   - Company + people data
   - Cost: Premium pricing
   - Very high quality

4. Lusha
   - Chrome extension + API
   - Good for LinkedIn scraping
   - Cost: $30-150/month

For MVP: Apollo.io is best balance of cost/quality
For Scale: Combine Apollo + Hunter.io for better coverage
"""
