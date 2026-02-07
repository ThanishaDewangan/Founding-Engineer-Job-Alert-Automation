# Founding Engineer Job Alert Automation - Complete Setup Guide

## What This Does

This automation:
1. **Monitors LinkedIn** for "Founding Engineer" jobs in Bangalore every 2 hours
2. **Finds the CEO** of each company that posted the job
3. **Discovers their work email** using multiple sources
4. **Sends a personalized email** with curated candidate profiles within 1 hour of posting

The email demonstrates your "taste" for finding great engineers by including 3 handpicked profiles relevant to their industry.

---

## Prerequisites

### Required Services & Costs

| Service | Purpose | Cost | Free Tier |
|---------|---------|------|-----------|
| **Apify** | LinkedIn job scraping | $49/month | 5 free runs |
| **Apollo.io** | CEO finding + emails | $49-149/month | 50 credits |
| **Hunter.io** | Email finding/verification | $49/month | 25 searches/month |
| **Gmail/SendGrid** | Sending emails | Free/$15/month | Gmail: 500/day |

**Total Monthly Cost:** 
- **MVP (Free tier):** $0 (limited to ~5-10 emails/month)
- **Production:** ~$150-200/month (unlimited scale)

---

## Quick Start (30 minutes)

### Step 1: Clone and Install

```bash
# Navigate to the automation folder
cd founding_engineer_automation

# Create Python virtual environment
python3 -m venv venv
source venv/bin/activate # On Windows: venv\Scripts\activate

# Install dependencies
pip install requests selenium webdriver-manager sqlite3
```

### Step 2: Get API Keys

#### A. Apify (LinkedIn Scraping)
1. Go to [apify.com](https://apify.com)
2. Sign up for free account
3. Go to Settings → Integrations → API Tokens
4. Copy your Personal API token
5. Paste in `config/config.json` under `apify_api_key`

**Test the scraper:**
```bash
# In Apify dashboard, go to Actors
# Search for "bebity/linkedin-jobs-scraper"
# Click "Try for free"
# Enter test search: "Founding Engineer" + "Bangalore"
# Verify it returns job results
```

#### B. Apollo.io (CEO Finding)
1. Go to [apollo.io](https://apollo.io)
2. Sign up for free account (or $49/month Basic)
3. Go to Settings → API
4. Generate API key
5. Paste in `config/config.json` under `apollo_api_key`

**Test Apollo:**
```python
import requests

headers = {
 'X-Api-Key': 'YOUR_KEY_HERE',
 'Content-Type': 'application/json'
}

data = {
 "q_organization_name": "Razorpay",
 "person_titles": ["CEO", "Founder"]
}

response = requests.post(
 "https://api.apollo.io/v1/mixed_people/search",
 json=data,
 headers=headers
)

print(response.json()) # Should show CEO details
```

#### C. Hunter.io (Email Finding)
1. Go to [hunter.io](https://hunter.io)
2. Sign up for free account
3. Go to Dashboard → API → API Key
4. Copy your API key
5. Paste in `config/config.json` under `hunter_api_key`

**Test Hunter:**
```python
import requests

params = {
 'domain': 'razorpay.com',
 'api_key': 'YOUR_KEY_HERE'
}

response = requests.get(
 "https://api.hunter.io/v2/domain-search",
 params=params
)

print(response.json()) # Should show company emails
```

#### D. Email Sending (Gmail)
1. Go to [Google Account Settings](https://myaccount.google.com)
2. Security → 2-Step Verification → Enable it
3. Security → App Passwords → Create new app password
4. Copy the 16-character password
5. Update `config/config.json`:
 ```json
 "email": {
 "from_email": "your-email@gmail.com",
 "password": "your-16-char-app-password"
 }
 ```

**Alternative: SendGrid (Better for production)**
```bash
# Sign up at sendgrid.com
# Get API key
# Install: pip install sendgrid

# Modify email_sender.py to use SendGrid API instead of SMTP
```

### Step 3: Configure the Automation

Edit `config/config.json`:

```json
{
 "linkedin": {
 "method": "apify",
 "apify_api_key": "apify_api_xxxxxxxxxxxxxxxx",
 "apollo_api_key": "xxxxxxxxxxxxxxxxxxxxxxxx",
 "ceo_finder_method": "apollo"
 },
 "email_finder": {
 "hunter_api_key": "xxxxxxxxxxxxxxxxxxxxxxxx",
 "verify_emails": true
 },
 "email": {
 "smtp_host": "smtp.gmail.com",
 "smtp_port": 587,
 "from_email": "amit@weekday.works",
 "from_name": "Amit from Weekday",
 "password": "your-app-password-here"
 },
 "automation": {
 "check_interval_hours": 2,
 "max_emails_per_day": 50
 }
}
```

### Step 4: Test Individual Components

```bash
# Test 1: LinkedIn Scraping
python3 -c "
from scripts.linkedin_scraper import LinkedInJobScraper
import json

with open('config/config.json') as f:
 config = json.load(f)

scraper = LinkedInJobScraper(config['linkedin'])
jobs = scraper.search_jobs({
 'keywords': 'Founding Engineer',
 'location': 'Bangalore',
 'posted_time': 'past-24h'
})

print(f'Found {len(jobs)} jobs')
for job in jobs[:3]:
 print(f\" - {job['title']} at {job['company_name']}\")
"

# Test 2: CEO Finding
python3 -c "
from scripts.ceo_finder import CEOFinder
import json

with open('config/config.json') as f:
 config = json.load(f)

finder = CEOFinder(config['linkedin'])
ceo = finder.find_ceo('Razorpay')

if ceo:
 print(f\"Found: {ceo['name']} - {ceo['title']}\")
 print(f\"LinkedIn: {ceo['linkedin_url']}\")
"

# Test 3: Email Finding
python3 -c "
from scripts.email_finder import EmailFinder
import json

with open('config/config.json') as f:
 config = json.load(f)

finder = EmailFinder(config['email_finder'])
email = finder.find_email(
 {'name': 'Harshil Mathur', 'linkedin_url': 'https://linkedin.com/in/harshilmathur'},
 'Razorpay'
)

print(f'Found email: {email}')
"
```

### Step 5: Run Test Email

Create `test_email.py`:

```python
from scripts.email_sender import EmailSender
import json

with open('config/config.json') as f:
 config = json.load(f)

sender = EmailSender(config['email'])

# Send test email to yourself
success = sender.send_email(
 to_email="YOUR_EMAIL@gmail.com", # Your email for testing
 ceo_name="Test User",
 company_name="Test Company",
 job_title="Founding Engineer",
 sector="general_tech"
)

print(f"Email sent: {success}")
```

Run: `python3 test_email.py`

**Check your inbox** - you should receive a beautifully formatted email with candidate profiles.

---

## Running the Automation

### One-Time Run (Testing)

```bash
python3 scripts/main_automation.py
```

This will:
1. Scrape LinkedIn for new jobs
2. Process each job (find CEO, email, send)
3. Stop after one cycle

### Continuous Running (Production)

```bash
# Run every 2 hours indefinitely
nohup python3 -c "
from scripts.main_automation import FoundingEngineerAutomation
automation = FoundingEngineerAutomation()
automation.run_continuous(interval_hours=2)
" > automation.log 2>&1 &

# Check logs
tail -f automation.log
```

### Using Cron (Alternative)

```bash
# Add to crontab (run every 2 hours)
crontab -e

# Add this line:
0 */2 * * * cd /path/to/founding_engineer_automation && /path/to/venv/bin/python scripts/main_automation.py >> automation.log 2>&1
```

### Using Supervisor (Production Recommended)

```bash
# Install supervisor
sudo apt-get install supervisor

# Create config
sudo nano /etc/supervisor/conf.d/founding_engineer.conf
```

Add:
```ini
[program:founding_engineer]
command=/path/to/venv/bin/python /path/to/scripts/main_automation.py
directory=/path/to/founding_engineer_automation
autostart=true
autorestart=true
stderr_logfile=/var/log/founding_engineer.err.log
stdout_logfile=/var/log/founding_engineer.out.log
```

```bash
# Start
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start founding_engineer

# Check status
sudo supervisorctl status
```

---

## Monitoring & Analytics

### View Statistics

```python
from scripts.job_database import JobDatabase

db = JobDatabase()
stats = db.get_stats()

print(f"Total jobs processed: {stats['total_jobs']}")
print(f"Emails sent: {stats['emails_sent']}")
print(f"Success rate: {stats['success_rate']:.1f}%")
print(f"\nBreakdown by status:")
for status, count in stats['by_status'].items():
 print(f" {status}: {count}")
```

### View Recent Jobs

```python
db = JobDatabase()
jobs = db.get_recent_jobs(limit=10)

for job in jobs:
 print(f"{job['company_name']} - {job['title']}")
 print(f" Status: {job['status']}")
 print(f" CEO: {job['ceo_name']} ({job['ceo_email']})")
 print()
```

### Dashboard (Optional)

Create `dashboard.py`:

```python
import streamlit as st
from scripts.job_database import JobDatabase

db = JobDatabase()
stats = db.get_stats()

st.title("Founding Engineer Automation Dashboard")

col1, col2, col3 = st.columns(3)
col1.metric("Total Jobs", stats['total_jobs'])
col2.metric("Emails Sent", stats['emails_sent'])
col3.metric("Success Rate", f"{stats['success_rate']:.1f}%")

st.subheader("Recent Jobs")
jobs = db.get_recent_jobs(20)
st.dataframe(jobs)
```

Run: `streamlit run dashboard.py`

---

## Validation Checklist

Before going live, verify:

- [ ] LinkedIn scraping returns relevant jobs
- [ ] CEO finder returns correct person (check 3-5 companies manually)
- [ ] Email finder returns valid emails (verify 3-5)
- [ ] Test email looks professional (send to yourself)
- [ ] Database is tracking jobs correctly
- [ ] No duplicate emails sent
- [ ] Rate limiting is working
- [ ] Error handling works (test with fake company name)

### Self-Test: "Would I Reply?"

Send a test email to yourself and honestly answer:
1. Is the subject line compelling?
2. Does the email feel personalized?
3. Are the candidate profiles impressive?
4. Is the value proposition clear?
5. Is the CTA (call-to-action) easy?
6. Would I want to engage?

**If you answered "no" to any, refine before launching.**

---

## Optimization Tips

### Improving Response Rates

1. **Timing**: Send emails within 1 hour of job posting (you're first)
2. **Personalization**: Reference their company/product in email
3. **Social Proof**: Add "We helped X, Y, Z companies"
4. **Proof of Work**: Show you understand their needs
5. **No-Risk Offer**: Success fee only

### Scaling Up

1. **Expand Locations**: Add Mumbai, Delhi NCR
2. **Job Titles**: Add "Staff Engineer", "Engineering Lead"
3. **More Sectors**: Create sector-specific candidate lists
4. **Follow-ups**: Auto-follow-up after 3 days if no reply
5. **A/B Testing**: Test different subject lines, templates

### Cost Optimization

1. **Start with free tiers** - validate before paying
2. **Apollo.io Basic ($49)** covers 1000 CEO searches/month
3. **Hunter.io Starter ($49)** covers 500 email searches/month
4. **Use Gmail** for first 500 emails/day (free)

---

## Troubleshooting

### Common Issues

**LinkedIn scraping fails:**
```
Error: Rate limited
Solution: Apify has rate limits. Wait or upgrade plan.
```

**CEO not found:**
```
Issue: Small/new startups not in Apollo
Solution: Add fallback to LinkedIn search or manual research
```

**Email bounces:**
```
Issue: Guessed email incorrect
Solution: Enable Hunter email verification (verify_emails: true)
```

**Emails going to spam:**
```
Issue: New domain, no auth
Solution: 
1. Set up SPF, DKIM, DMARC for your domain
2. Warm up domain (send 10-20/day for first week)
3. Use SendGrid/Postmark instead of Gmail
```

---

## Expected Results

### Week 1 (Testing Phase)
- 5-10 jobs found
- 3-5 emails sent successfully
- 1-2 responses (20-30% response rate is good for cold email)

### Month 1 (Optimized)
- 50-100 jobs found
- 30-40 emails sent (after filtering quality)
- 6-10 responses
- 1-2 actual meetings/calls

### Success Metrics
- **Response rate**: 15-25% (good for cold email)
- **Meeting rate**: 5-10% of emails
- **Conversion**: 1-2% to actual engagement

---

## Legal & Compliance

### Important Notes

1. **LinkedIn ToS**: Scraping violates ToS. Use Apify (they handle legal)
2. **CAN-SPAM**: Include unsubscribe link in emails
3. **GDPR**: If emailing EU companies, be compliant
4. **Personalization**: More personalized = less likely to be spam

### Add to Emails

```html
<p style="font-size: 11px; color: #888;">
If you'd prefer not to receive emails like this, please 
<a href="mailto:amit@weekday.works?subject=Unsubscribe">let me know</a>.
</p>
```

---

## Next Steps

1. **Run for 1 week** and track metrics
2. **Analyze responses** - what works/doesn't
3. **Refine templates** based on feedback
4. **Expand criteria** once validated
5. **Build relationships** with responders

---

## Pro Tips

1. **Manual Override**: Keep a list of "dream companies" to prioritize
2. **Warm Introductions**: If you know someone at the company, mention it
3. **Timing Matters**: Tuesday-Thursday 10am-2pm gets best response rates
4. **Follow-up**: Send gentle follow-up after 3-4 days
5. **Track Everything**: Every response, meeting, hire - learn from data

---

## Support

Questions? Issues? Reach out:
- Email: amit@weekday.works
- This automation is a starting point - iterate based on your learnings!

**Good luck! **
