"""
Email Sender
Sends personalized emails to CEOs with curated candidate lists
"""

import smtplib
import json
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, List
import random

class EmailSender:
    def __init__(self, config):
        """
        Initialize email sender with SMTP configuration
        """
        self.smtp_host = config.get('smtp_host', 'smtp.gmail.com')
        self.smtp_port = config.get('smtp_port', 587)
        self.from_email = config['from_email']
        self.from_name = config.get('from_name', 'Amit from Weekday')
        self.password = config['password']
        
        # Load candidate lists for proof of work
        with open('curated_candidates.json', 'r') as f:
            self.candidates = json.load(f)
    
    def send_email(self, to_email: str, ceo_name: str, company_name: str, 
                   job_title: str, sector: str = 'general_tech') -> bool:
        """
        Send personalized email to CEO
        
        Args:
            to_email: CEO's email
            ceo_name: CEO's name
            company_name: Company name
            job_title: Job title they posted
            sector: Industry sector for personalization
        
        Returns:
            True if sent successfully
        """
        
        # Select appropriate template based on sector
        template = self._select_template(sector)
        
        # Get relevant candidates for this sector
        relevant_candidates = self._get_relevant_candidates(sector, count=3)
        
        # Generate email
        subject = self._generate_subject(company_name, job_title)
        body_html = self._generate_body(
            template,
            ceo_name,
            company_name,
            job_title,
            relevant_candidates
        )
        
        # Send email
        return self._send_smtp(to_email, subject, body_html)
    
    def _select_template(self, sector: str) -> str:
        """Select email template based on company sector"""
        
        templates = {
            'fintech': 'template_fintech',
            'b2b_saas': 'template_b2b_saas',
            'ai_ml': 'template_ai_ml',
            'ecommerce': 'template_ecommerce',
            'healthtech': 'template_healthtech',
            'general_tech': 'template_general'
        }
        
        return templates.get(sector, 'template_general')
    
    def _get_relevant_candidates(self, sector: str, count: int = 3) -> List[Dict]:
        """
        Get relevant candidates for the sector
        Prioritizes candidates with matching experience
        """
        
        sector_candidates = [
            c for c in self.candidates['candidates']
            if sector in c.get('relevant_sectors', ['general_tech'])
        ]
        
        # If not enough sector-specific, add general ones
        if len(sector_candidates) < count:
            general_candidates = [
                c for c in self.candidates['candidates']
                if 'general_tech' in c.get('relevant_sectors', [])
            ]
            sector_candidates.extend(general_candidates)
        
        # Select top candidates
        return sector_candidates[:count]
    
    def _generate_subject(self, company_name: str, job_title: str) -> str:
        """Generate compelling subject line"""
        
        # A/B test different subject lines
        subjects = [
            f"3 stellar engineers for your {job_title} role at {company_name}",
            f"Noticed your {job_title} posting - here's what great looks like",
            f"Quick question about your founding engineer search",
            f"Re: {job_title} at {company_name} (proof of work inside)"
        ]
        
        return random.choice(subjects)
    
    def _generate_body(self, template: str, ceo_name: str, company_name: str,
                      job_title: str, candidates: List[Dict]) -> str:
        """Generate personalized email body"""
        
        # Extract first name
        first_name = ceo_name.split()[0] if ceo_name else "there"
        
        # Build candidates section
        candidates_html = self._format_candidates(candidates)
        
        # Templates with different approaches based on sector
        templates_dict = {
            'template_general': f"""
<html>
<body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif; line-height: 1.6; color: #333;">
    <p>Hi {first_name},</p>
    
    <p>Saw you just posted for a {job_title} at {company_name}.</p>
    
    <p>I'm Amit, founder of Weekday. We've helped 200+ startups find their early engineering team. Rather than send a long pitch, I wanted to show you what we mean by "quality":</p>
    
    {candidates_html}
    
    <p><strong>These aren't random profiles.</strong> Each person is:</p>
    <ul>
        <li>Currently employed at a high-growth startup</li>
        <li>Has founding engineer or early employee experience</li>
        <li>Open to new opportunities (we've verified)</li>
        <li>Based in Bangalore or willing to relocate</li>
    </ul>
    
    <p><strong>How we work:</strong></p>
    <ul>
        <li>Success fee model: ₹0 unless you hire</li>
        <li>15% of first year salary only if you hire</li>
        <li>We handle outreach, screening, and coordination</li>
        <li>Average time to first interview: 3 days</li>
    </ul>
    
    <p>Want me to send over 2-3 more profiles this week? Or happy to hop on a quick call to understand exactly what you're looking for.</p>
    
    <p>Best,<br>
    Amit<br>
    Founder, Weekday<br>
    <a href="https://www.weekday.works">weekday.works</a> | amit@weekday.works</p>
    
    <p style="font-size: 12px; color: #888; margin-top: 30px;">
    P.S. - This is a one-time email. If you're not interested, just let me know and I won't follow up.
    </p>
</body>
</html>
""",
            
            'template_fintech': f"""
<html>
<body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif; line-height: 1.6; color: #333;">
    <p>Hi {first_name},</p>
    
    <p>Just noticed {company_name} is hiring a {job_title}. Given you're in fintech, you probably know how hard it is to find engineers who understand both the tech <em>and</em> the regulatory complexity.</p>
    
    <p>I run Weekday, and we've placed founding engineers at Razorpay, Jupiter, and 15+ other fintech startups. Here's a taste of the caliber we work with:</p>
    
    {candidates_html}
    
    <p><strong>Why fintech founders work with us:</strong></p>
    <ul>
        <li>We pre-screen for compliance/security awareness</li>
        <li>Our network includes engineers from Stripe, Razorpay, Cred</li>
        <li>Success fee only (₹0 upfront, 15% of first year salary if you hire)</li>
    </ul>
    
    <p>Want to see 3-4 more profiles this week? I can focus on engineers with payment systems or lending experience if that's relevant.</p>
    
    <p>Best,<br>
    Amit<br>
    Founder, Weekday<br>
    amit@weekday.works | <a href="https://www.weekday.works">weekday.works</a></p>
</body>
</html>
""",
            
            'template_ai_ml': f"""
<html>
<body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif; line-height: 1.6; color: #333;">
    <p>Hi {first_name},</p>
    
    <p>Congrats on the {job_title} role at {company_name}. Finding engineers who can actually build with LLMs (not just call APIs) is brutal right now.</p>
    
    <p>Quick intro: I'm Amit, founder of Weekday. We've helped AI startups like Gather, Yellow.ai, and others find their early technical team.</p>
    
    <p><strong>Here's proof we understand what "good" looks like:</strong></p>
    
    {candidates_html}
    
    <p>These aren't bootcamp grads who took a Coursera course. They're people who've:</p>
    <ul>
        <li>Shipped ML models to production</li>
        <li>Built systems that scale beyond demos</li>
        <li>Understand the full stack (not just notebooks)</li>
    </ul>
    
    <p><strong>Our model:</strong> Success fee - you only pay (15% of first year salary) if you hire someone through us.</p>
    
    <p>Want to see more profiles? I can focus on LLM engineering, ML infra, or research engineering depending on what you need.</p>
    
    <p>Best,<br>
    Amit<br>
    <a href="https://www.weekday.works">weekday.works</a></p>
</body>
</html>
""",

            'template_b2b_saas': f"""
<html>
<body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif; line-height: 1.6; color: #333;">
    <p>Hi {first_name},</p>
    
    <p>Saw the {job_title} posting at {company_name}. Finding engineers who can move fast AND build enterprise-grade software is tough.</p>
    
    <p>I'm Amit from Weekday. We've helped 50+ B2B startups (Freshworks, Chargebee, Postman alumni) find their early engineers.</p>
    
    <p><strong>Here are 3 engineers who fit what most B2B founders are looking for:</strong></p>
    
    {candidates_html}
    
    <p>What makes these engineers different:</p>
    <ul>
        <li>They've built 0→1 products that paying customers use</li>
        <li>They understand enterprise requirements (SSO, audit logs, etc.)</li>
        <li>They can own entire features, not just tickets</li>
    </ul>
    
    <p><strong>How it works:</strong> Pure success fee. ₹0 unless you hire. 15% of first year salary if you do.</p>
    
    <p>Interested in seeing more? I can send 3-4 profiles this week.</p>
    
    <p>Best,<br>
    Amit<br>
    Founder, Weekday | amit@weekday.works</p>
</body>
</html>
"""
        }
        
        return templates_dict.get(template, templates_dict['template_general'])
    
    def _format_candidates(self, candidates: List[Dict]) -> str:
        """Format candidate list as HTML"""
        
        html_parts = ['<div style="margin: 20px 0; padding: 15px; background: #f8f9fa; border-left: 3px solid #0066cc;">']
        
        for idx, candidate in enumerate(candidates, 1):
            html_parts.append(f"""
    <div style="margin-bottom: 15px;">
        <strong>{idx}. {candidate['name']}</strong> - {candidate['current_role']} at {candidate['current_company']}<br>
        <span style="color: #666; font-size: 14px;">
            {candidate['highlight']}
        </span><br>
        <a href="{candidate['linkedin']}" style="color: #0066cc; font-size: 14px;">LinkedIn Profile</a>
    </div>
""")
        
        html_parts.append('</div>')
        
        return '\n'.join(html_parts)
    
    def _send_smtp(self, to_email: str, subject: str, body_html: str) -> bool:
        """Send email via SMTP"""
        
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = f"{self.from_name} <{self.from_email}>"
            msg['To'] = to_email
            
            # Attach HTML body
            html_part = MIMEText(body_html, 'html')
            msg.attach(html_part)
            
            # Send via SMTP
            server = smtplib.SMTP(self.smtp_host, self.smtp_port)
            server.starttls()
            server.login(self.from_email, self.password)
            server.send_message(msg)
            server.quit()
            
            print(f"    ✓ Email sent to {to_email}")
            return True
            
        except Exception as e:
            print(f"    ✗ Failed to send email: {e}")
            return False

# Alternative email sending services:
"""
PRODUCTION RECOMMENDATIONS:

1. SendGrid (Recommended)
   - Cost: Free tier (100 emails/day), then $15-20/month
   - Pros: Best deliverability, analytics, templates
   - Setup: Get API key, verify domain
   
2. Mailgun
   - Similar to SendGrid
   - Good for transactional emails
   
3. Amazon SES
   - Very cheap ($0.10 per 1000 emails)
   - Requires more setup
   
4. Postmark
   - Premium deliverability
   - Higher cost but worth it for cold emails

For MVP: Gmail SMTP (with app password) - limit 500/day
For Scale: SendGrid or Postmark - better deliverability, tracking

IMPORTANT: For cold emails, ensure:
- Domain authentication (SPF, DKIM, DMARC)
- Warm up sending domain gradually
- Include unsubscribe link
- Follow CAN-SPAM / GDPR compliance
"""
