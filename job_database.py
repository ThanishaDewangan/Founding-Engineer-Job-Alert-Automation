"""
Job Database
Tracks processed jobs to avoid duplicate emails
"""

import sqlite3
import json
from datetime import datetime
from typing import List, Dict

class JobDatabase:
    def __init__(self, db_path='jobs.db'):
        """Initialize database connection"""
        self.db_path = db_path
        self._init_database()
    
    def _init_database(self):
        """Create tables if they don't exist"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS jobs (
                job_id TEXT PRIMARY KEY,
                company_name TEXT,
                title TEXT,
                location TEXT,
                job_url TEXT,
                scraped_at TIMESTAMP,
                processed_at TIMESTAMP,
                status TEXT,
                ceo_name TEXT,
                ceo_email TEXT,
                error_message TEXT
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS email_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                job_id TEXT,
                recipient_email TEXT,
                sent_at TIMESTAMP,
                subject TEXT,
                status TEXT,
                FOREIGN KEY (job_id) REFERENCES jobs (job_id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def filter_new_jobs(self, jobs: List[Dict]) -> List[Dict]:
        """Filter out jobs that have already been processed"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        new_jobs = []
        
        for job in jobs:
            job_id = job['job_id']
            
            cursor.execute('SELECT job_id FROM jobs WHERE job_id = ?', (job_id,))
            
            if cursor.fetchone() is None:
                # Job not in database, it's new
                new_jobs.append(job)
                
                # Insert placeholder record
                cursor.execute('''
                    INSERT INTO jobs (job_id, company_name, title, location, job_url, scraped_at, status)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    job_id,
                    job['company_name'],
                    job['title'],
                    job.get('location', ''),
                    job.get('job_url', ''),
                    datetime.fromtimestamp(job.get('scraped_at', datetime.now().timestamp())),
                    'pending'
                ))
        
        conn.commit()
        conn.close()
        
        return new_jobs
    
    def mark_job_processed(self, job_id: str, status: str, ceo_name: str = None,
                          ceo_email: str = None, error: str = None):
        """Mark a job as processed with status"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE jobs
            SET processed_at = ?,
                status = ?,
                ceo_name = ?,
                ceo_email = ?,
                error_message = ?
            WHERE job_id = ?
        ''', (datetime.now(), status, ceo_name, ceo_email, error, job_id))
        
        conn.commit()
        conn.close()
    
    def log_email_sent(self, job_id: str, recipient: str, subject: str, status: str = 'sent'):
        """Log that an email was sent"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO email_log (job_id, recipient_email, sent_at, subject, status)
            VALUES (?, ?, ?, ?, ?)
        ''', (job_id, recipient, datetime.now(), subject, status))
        
        conn.commit()
        conn.close()
    
    def get_stats(self) -> Dict:
        """Get processing statistics"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        stats = {}
        
        # Total jobs processed
        cursor.execute('SELECT COUNT(*) FROM jobs')
        stats['total_jobs'] = cursor.fetchone()[0]
        
        # Jobs by status
        cursor.execute('SELECT status, COUNT(*) FROM jobs GROUP BY status')
        stats['by_status'] = dict(cursor.fetchall())
        
        # Emails sent
        cursor.execute('SELECT COUNT(*) FROM email_log WHERE status = "sent"')
        stats['emails_sent'] = cursor.fetchone()[0]
        
        # Success rate
        if stats['total_jobs'] > 0:
            stats['success_rate'] = stats['by_status'].get('email_sent', 0) / stats['total_jobs'] * 100
        else:
            stats['success_rate'] = 0
        
        conn.close()
        
        return stats
    
    def get_recent_jobs(self, limit: int = 10) -> List[Dict]:
        """Get recently processed jobs"""
        
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM jobs
            ORDER BY scraped_at DESC
            LIMIT ?
        ''', (limit,))
        
        jobs = [dict(row) for row in cursor.fetchall()]
        
        conn.close()
        
        return jobs
