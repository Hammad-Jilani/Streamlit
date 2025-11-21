"""
Hospital Management System - Database Setup
Creates SQLite database with users, patients, and logs tables
"""

import sqlite3
import hashlib
from datetime import datetime

def create_database():
    """Initialize the hospital database with required tables"""
    
    # Connect to SQLite database (creates file if not exists)
    conn = sqlite3.connect('hospital.db')
    cursor = conn.cursor()
    
    print("Creating database tables...")
    
    # Table 1: Users (for authentication and RBAC)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT NOT NULL CHECK(role IN ('admin', 'doctor', 'receptionist'))
    )
    ''')
    
    # Table 2: Patients (with anonymization fields)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS patients (
        patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        contact TEXT NOT NULL,
        diagnosis TEXT NOT NULL,
        anonymized_name TEXT,
        anonymized_contact TEXT,
        date_added TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Table 3: Activity Logs (for integrity and audit trail)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS logs (
        log_id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        username TEXT,
        role TEXT,
        action TEXT NOT NULL,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        details TEXT,
        FOREIGN KEY (user_id) REFERENCES users(user_id)
    )
    ''')
    
    print("Tables created successfully!")
    
    # Insert default users (if not exists)
    default_users = [
        ('admin', 'admin123', 'admin'),
        ('doctor', 'doc123', 'doctor'),
        ('receptionist', 'rec123', 'receptionist')
    ]
    
    for username, password, role in default_users:
        try:
            # Hash password for security
            hashed_password = hashlib.sha256(password.encode()).hexdigest()
            cursor.execute('''
            INSERT INTO users (username, password, role) 
            VALUES (?, ?, ?)
            ''', (username, hashed_password, role))
            print(f"Created user: {username} ({role})")
        except sqlite3.IntegrityError:
            print(f"User {username} already exists, skipping...")
    
    # Insert sample patient data
    sample_patients = [
        ('John Doe', '555-123-4567', 'Hypertension'),
        ('Jane Smith', '555-987-6543', 'Diabetes Type 2'),
        ('Robert Johnson', '555-456-7890', 'Asthma'),
        ('Emily Davis', '555-321-0987', 'Migraine'),
        ('Michael Brown', '555-654-3210', 'Arthritis')
    ]
    
    cursor.execute('SELECT COUNT(*) FROM patients')
    if cursor.fetchone()[0] == 0:
        for name, contact, diagnosis in sample_patients:
            cursor.execute('''
            INSERT INTO patients (name, contact, diagnosis) 
            VALUES (?, ?, ?)
            ''', (name, contact, diagnosis))
        print(f"Inserted {len(sample_patients)} sample patients")
    else:
        print("Patients already exist, skipping sample data insertion")
    
    # Commit changes and close connection
    conn.commit()
    conn.close()
    
    print("\n✅ Database setup completed successfully!")
    print("\n📋 Default Login Credentials:")
    print("   Admin:        username: admin       | password: admin123")
    print("   Doctor:       username: doctor      | password: doc123")
    print("   Receptionist: username: receptionist| password: rec123")
    print("\n🗄️  Database file: hospital.db")

if __name__ == "__main__":
    create_database()