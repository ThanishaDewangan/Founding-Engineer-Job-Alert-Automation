"""
Email Finder
Finds and verifies work emails for individuals
"""

import requests
import re
from typing import Optional

class EmailFinder:
    def __init__(self, config):
        """
        Initialize email finder with API credentials
        
        Options:
        1. Hunter.io - Best for domain-based email finding
        2. Apollo.io - May already have email from CEO search
        3. RocketReach
        4. Email pattern guessing + verification
        """
        self.hunter_api_key = config.get('hunter_api_key')
        self.verify_emails = config.get('verify_emails', True)
        
    def find_email(self, ceo_profile: dict, company_name: str) -> Optional[str]:
        """
        Find work email for a person
        
        Args:
            ceo_profile: Dictionary with name, linkedin_url, etc.
            company_name: Company name to determine domain
        
        Returns:
            Email address string or None
        """
        
        # Check if email already found (from Apollo.io)
        if ceo_profile.get('email'):
            email = ceo_profile['email']
            if self.verify_emails and self._verify_email(email):
                return email
            elif not self.verify_emails:
                return email
        
        # Extract domain from company
        domain = self._get_company_domain(company_name)
        
        if not domain:
            print(f"    Could not determine domain for {company_name}")
            return None
        
        # Try Hunter.io email finder
        email = self._find_email_hunter(
            ceo_profile['name'],
            domain
        )
        
        if email:
            return email
        
        # Fallback: Try common email patterns
        email = self._guess_email_pattern(
            ceo_profile['name'],
            domain
        )
        
        return email
    
    def _get_company_domain(self, company_name: str) -> Optional[str]:
        """
        Get company domain from company name
        Uses Hunter.io domain search or manual lookup
        """
        
        # Try Hunter.io domain search
        url = "https://api.hunter.io/v2/domain-search"
        params = {
            'company': company_name,
            'api_key': self.hunter_api_key,
            'limit': 1
        }
        
        try:
            response = requests.get(url, params=params)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('data', {}).get('domain'):
                    domain = data['data']['domain']
                    print(f"    Found domain: {domain}")
                    return domain
        except Exception as e:
            print(f"    Error getting domain from Hunter: {e}")
        
        # Fallback: Guess common patterns
        company_clean = company_name.lower().replace(' ', '').replace('.', '')
        common_tlds = ['com', 'in', 'io', 'ai']
        
        for tld in common_tlds:
            domain = f"{company_clean}.{tld}"
            # You could verify if domain exists here
            print(f"    Guessing domain: {domain}")
            return domain
        
        return None
    
    def _find_email_hunter(self, name: str, domain: str) -> Optional[str]:
        """Use Hunter.io Email Finder API"""
        
        # Parse first and last name
        name_parts = name.split()
        first_name = name_parts[0] if name_parts else ""
        last_name = name_parts[-1] if len(name_parts) > 1 else ""
        
        url = "https://api.hunter.io/v2/email-finder"
        params = {
            'domain': domain,
            'first_name': first_name,
            'last_name': last_name,
            'api_key': self.hunter_api_key
        }
        
        try:
            response = requests.get(url, params=params)
            
            if response.status_code == 200:
                data = response.json()
                email = data.get('data', {}).get('email')
                
                if email:
                    confidence = data.get('data', {}).get('score', 0)
                    print(f"    Hunter.io found: {email} (confidence: {confidence}%)")
                    
                    if confidence > 50:  # Only use if confidence > 50%
                        return email
            
            elif response.status_code == 400:
                print("    Hunter.io: Email not found in database")
            
        except Exception as e:
            print(f"    Error finding email with Hunter: {e}")
        
        return None
    
    def _guess_email_pattern(self, name: str, domain: str) -> Optional[str]:
        """
        Guess email based on common patterns and verify
        """
        
        name_parts = name.split()
        first_name = name_parts[0].lower() if name_parts else ""
        last_name = name_parts[-1].lower() if len(name_parts) > 1 else ""
        
        # Common email patterns (in order of frequency)
        patterns = [
            f"{first_name}@{domain}",                           # john@company.com
            f"{first_name}.{last_name}@{domain}",               # john.doe@company.com
            f"{first_name}{last_name}@{domain}",                # johndoe@company.com
            f"{first_name[0]}{last_name}@{domain}",             # jdoe@company.com
            f"{first_name}_{last_name}@{domain}",               # john_doe@company.com
            f"{last_name}@{domain}",                            # doe@company.com
            f"{first_name}.{last_name[0]}@{domain}",            # john.d@company.com
        ]
        
        print(f"    Trying email patterns for {name}@{domain}...")
        
        for email in patterns:
            if self.verify_emails:
                if self._verify_email(email):
                    print(f"    ✓ Verified pattern: {email}")
                    return email
            else:
                # Just return first pattern without verification
                print(f"    Using pattern (unverified): {email}")
                return email
        
        return None
    
    def _verify_email(self, email: str) -> bool:
        """
        Verify if email exists using Hunter.io email verifier
        """
        
        url = "https://api.hunter.io/v2/email-verifier"
        params = {
            'email': email,
            'api_key': self.hunter_api_key
        }
        
        try:
            response = requests.get(url, params=params)
            
            if response.status_code == 200:
                data = response.json()
                result = data.get('data', {}).get('result', 'undeliverable')
                
                # Results: deliverable, undeliverable, risky, unknown
                if result == 'deliverable':
                    return True
                elif result == 'risky':
                    # You might want to accept risky emails
                    return True
                    
        except Exception as e:
            print(f"    Error verifying email: {e}")
        
        return False

# Alternative email finding services:
"""
PRODUCTION RECOMMENDATIONS:

1. Hunter.io (Recommended for MVP)
   - Cost: $49-399/month (based on searches)
   - Pros: Best domain search, verification included
   - Free tier: 25 searches/month
   - Setup: Get API key from hunter.io

2. Apollo.io
   - Often includes emails in CEO search
   - 2-in-1 solution
   
3. RocketReach
   - Cost: $50-200/month
   - Good accuracy
   
4. Clearbit Enrichment
   - Premium, very accurate
   - Cost: Enterprise pricing

5. Email verification only:
   - ZeroBounce
   - NeverBounce
   - MillionVerifier

For MVP: Hunter.io free tier (25/month) + pattern guessing
For Scale: Apollo.io (includes CEO finding) + Hunter.io verification
"""
