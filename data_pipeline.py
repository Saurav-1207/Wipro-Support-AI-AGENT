# data_pipeline.py - WIPRO VERSION
import pandas as pd
import sqlite3
from datetime import datetime
import random
import os

class DataPipeline:
    def __init__(self, db_name='wipro_support_tickets.db'):
        self.db_name = db_name
        self.create_database_and_table()
    
    def create_database_and_table(self):
        """Create Wipro database and support_tickets table if they don't exist"""
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            
            # Create the support_tickets table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS support_tickets (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ticket_id TEXT UNIQUE NOT NULL,
                    title TEXT NOT NULL,
                    description TEXT,
                    category TEXT,
                    priority TEXT,
                    status TEXT,
                    created_date TEXT,
                    customer_id TEXT
                )
            """)
            
            conn.commit()
            conn.close()
            print("✅ Wipro support_tickets table ready")
            
        except Exception as e:
            print(f"❌ Error creating Wipro database: {e}")
    
    def generate_mock_data(self, num_tickets=150, start_id=None):
        """Generate Wipro-specific mock support ticket data"""
        
        # Get next available ID if not specified
        if start_id is None:
            try:
                conn = sqlite3.connect(self.db_name)
                cursor = conn.cursor()
                cursor.execute("SELECT MAX(CAST(SUBSTR(ticket_id, 5) AS INTEGER)) FROM support_tickets WHERE ticket_id LIKE 'WIP-%'")
                result = cursor.fetchone()
                start_id = (result[0] + 1) if result[0] else 5000  # Start Wipro tickets from 5000
                conn.close()
            except:
                start_id = 5000
        
        # Wipro-specific data
        categories = [
            'IT Access & Security', 
            'Finance & Billing', 
            'Network & Infrastructure', 
            'Hardware & Assets', 
            'HR & Administration', 
            'Software & Applications'
        ]
        
        priorities = ['Low', 'Medium', 'High', 'Critical']
        statuses = ['Open', 'In Progress', 'Resolved', 'Closed']
        
        # Wipro-realistic ticket titles
        wipro_titles = [
            "VPN connection issues for client project",
            "Laptop performance slow during video calls",
            "Unable to access Wipro employee portal",
            "Timesheet submission error in TCS system",
            "Request for Microsoft Office license renewal",
            "WiFi connectivity issues in Wipro office",
            "Password reset for Wipro domain account",
            "Hardware replacement request for faulty mouse",
            "Invoice query for Q3 billing cycle",
            "Leave application not reflecting in HR system",
            "Wipro email configuration on new device",
            "Access request for client development environment",
            "Software installation request for project tools",
            "Printer connectivity issues in Wipro office",
            "VPN authentication failures from home",
            "Wipro learning portal login problems",
            "Employee onboarding system access request",
            "Project management tool access permission",
            "Desktop replacement for hardware upgrade",
            "Timesheet approval workflow not working"
        ]
        
        mock_data = []
        for i in range(num_tickets):
            ticket = {
                'ticket_id': f'WIP-{start_id + i}',
                'title': wipro_titles[i % len(wipro_titles)],
                'description': f'Wipro employee support request: {wipro_titles[i % len(wipro_titles)]} - Ticket #{start_id + i}',
                'category': random.choice(categories),
                'priority': random.choice(priorities),
                'status': random.choice(statuses),
                'created_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'customer_id': f'WIP-EMP-{random.randint(100000, 999999)}'
            }
            mock_data.append(ticket)
        
        df = pd.DataFrame(mock_data)
        df.to_csv('wipro_mock_tickets.csv', index=False)
        print(f"✅ Generated {num_tickets} Wipro mock tickets")
        return df
    
    def ingest_csv(self, csv_file):
        """Ingest CSV data into Wipro database"""
        try:
            # Read CSV file
            df = pd.read_csv(csv_file)
            
            # Connect to database
            conn = sqlite3.connect(self.db_name)
            
            # Insert data into database
            df.to_sql('support_tickets', conn, if_exists='append', index=False)
            
            conn.close()
            print(f"✅ Ingested {len(df)} Wipro tickets from {csv_file}")
            
        except Exception as e:
            print(f"❌ Error ingesting Wipro CSV: {e}")
    
    def get_ticket_stats(self):
        """Get Wipro ticket statistics"""
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            
            # Get total count
            cursor.execute("SELECT COUNT(*) FROM support_tickets")
            total = cursor.fetchone()[0]
            
            # Get by status
            cursor.execute("SELECT status, COUNT(*) FROM support_tickets GROUP BY status")
            status_stats = dict(cursor.fetchall())
            
            # Get by category
            cursor.execute("SELECT category, COUNT(*) FROM support_tickets GROUP BY category")
            category_stats = dict(cursor.fetchall())
            
            conn.close()
            
            return {
                'total_tickets': total,
                'by_status': status_stats,
                'by_category': category_stats
            }
            
        except Exception as e:
            print(f"❌ Error getting Wipro stats: {e}")
            return {'total_tickets': 0, 'by_status': {}, 'by_category': {}}

# Test the pipeline
if __name__ == "__main__":
    print("🏢 Setting up Wipro Support Ticket Pipeline...")
    
    pipeline = DataPipeline()
    
    # Generate sample data
    pipeline.generate_mock_data(100)
    
    # Ingest the data
    pipeline.ingest_csv('wipro_mock_tickets.csv')
    
    # Show stats
    stats = pipeline.get_ticket_stats()
    print(f"📊 Wipro Database Stats: {stats}")
    
    print("🎉 Wipro pipeline setup complete!")
