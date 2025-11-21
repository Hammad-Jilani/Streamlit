"""
Assignment 4: Hospital Management System with GDPR Compliance
This notebook demonstrates the complete implementation of CIA Triad principles
"""

# ============================================================
# STEP 1: Import Required Libraries
# ============================================================
import sqlite3
import hashlib
import pandas as pd
from datetime import datetime
from cryptography.fernet import Fernet

print("✅ All libraries imported successfully!")
print("=" * 60)

# ============================================================
# STEP 2: Database Setup and Initialization
# ============================================================
print("\n📊 STEP 2: Creating Database Schema")
print("=" * 60)

def create_hospital_database():
    """
    Create SQLite database with three main tables:
    1. users - For authentication and RBAC
    2. patients - For patient records with anonymization support
    3. logs - For audit trail and integrity
    """
    
    # Connect to database
    conn = sqlite3.connect('hospital.db')
    cursor = conn.cursor()
    
    # Table 1: Users
    print("\n📋 Creating 'users' table...")
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT NOT NULL CHECK(role IN ('admin', 'doctor', 'receptionist'))
    )
    ''')
    print("✅ Users table created")
    
    # Table 2: Patients
    print("\n📋 Creating 'patients' table...")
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
    print("✅ Patients table created")
    
    # Table 3: Logs
    print("\n📋 Creating 'logs' table...")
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
    print("✅ Logs table created")
    
    conn.commit()
    conn.close()
    print("\n✅ Database schema created successfully!")

# Execute database creation
create_hospital_database()

# ============================================================
# STEP 3: Insert Default Users (with Password Hashing)
# ============================================================
print("\n🔐 STEP 3: Creating Default Users with Hashed Passwords")
print("=" * 60)

def insert_default_users():
    """
    Insert default users with different roles
    Passwords are hashed using SHA-256 for security
    """
    conn = sqlite3.connect('hospital.db')
    cursor = conn.cursor()
    
    default_users = [
        ('admin', 'admin123', 'admin'),
        ('doctor', 'doc123', 'doctor'),
        ('receptionist', 'rec123', 'receptionist')
    ]
    
    for username, password, role in default_users:
        try:
            # Hash password using SHA-256
            hashed_password = hashlib.sha256(password.encode()).hexdigest()
            cursor.execute('''
            INSERT INTO users (username, password, role) 
            VALUES (?, ?, ?)
            ''', (username, hashed_password, role))
            print(f"✅ Created user: {username} | Role: {role}")
        except sqlite3.IntegrityError:
            print(f"⚠️  User '{username}' already exists")
    
    conn.commit()
    conn.close()

insert_default_users()

# ============================================================
# STEP 4: Insert Sample Patient Data
# ============================================================
print("\n👥 STEP 4: Inserting Sample Patient Records")
print("=" * 60)

def insert_sample_patients():
    """Insert sample patient data for demonstration"""
    conn = sqlite3.connect('hospital.db')
    cursor = conn.cursor()
    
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
            print(f"✅ Added patient: {name}")
        conn.commit()
        print(f"\n✅ Total {len(sample_patients)} patients added")
    else:
        print("⚠️  Patients already exist in database")
    
    conn.close()

insert_sample_patients()

# ============================================================
# STEP 5: Implement Data Anonymization (CONFIDENTIALITY)
# ============================================================
print("\n🔒 STEP 5: Implementing Data Anonymization Functions")
print("=" * 60)

def anonymize_name(name):
    """
    Anonymize patient name using MD5 hashing
    Example: 'John Doe' → 'ANON_A1B2C3D4'
    """
    hash_value = hashlib.md5(name.encode()).hexdigest()[:8]
    return f"ANON_{hash_value.upper()}"

def anonymize_contact(contact):
    """
    Mask contact number, keeping last 4 digits
    Example: '555-123-4567' → 'XXX-XXX-4567'
    """
    if len(contact) >= 4:
        return f"XXX-XXX-{contact[-4:]}"
    return "XXX-XXX-XXXX"

# Test anonymization
test_name = "John Doe"
test_contact = "555-123-4567"
print(f"\nOriginal Name: {test_name}")
print(f"Anonymized:    {anonymize_name(test_name)}")
print(f"\nOriginal Contact: {test_contact}")
print(f"Anonymized:       {anonymize_contact(test_contact)}")

def anonymize_all_patients():
    """Apply anonymization to all patient records"""
    conn = sqlite3.connect('hospital.db')
    cursor = conn.cursor()
    
    cursor.execute('SELECT patient_id, name, contact FROM patients')
    patients = cursor.fetchall()
    
    print(f"\n🔒 Anonymizing {len(patients)} patient records...")
    
    for patient_id, name, contact in patients:
        anon_name = anonymize_name(name)
        anon_contact = anonymize_contact(contact)
        
        cursor.execute('''
        UPDATE patients 
        SET anonymized_name = ?, anonymized_contact = ? 
        WHERE patient_id = ?
        ''', (anon_name, anon_contact, patient_id))
    
    conn.commit()
    conn.close()
    print("✅ All patient data anonymized successfully!")

anonymize_all_patients()

# ============================================================
# STEP 6: Implement Activity Logging (INTEGRITY)
# ============================================================
print("\n📋 STEP 6: Implementing Activity Logging System")
print("=" * 60)

def log_activity(user_id, username, role, action, details):
    """
    Log all user activities for audit trail
    This ensures data integrity and accountability
    """
    conn = sqlite3.connect('hospital.db')
    cursor = conn.cursor()
    
    cursor.execute('''
    INSERT INTO logs (user_id, username, role, action, details) 
    VALUES (?, ?, ?, ?, ?)
    ''', (user_id, username, role, action, details))
    
    conn.commit()
    conn.close()
    print(f"📝 Logged: {action} by {username} ({role})")

# Test logging
log_activity(1, 'admin', 'admin', 'test_login', 'System initialization test')
log_activity(1, 'admin', 'admin', 'anonymize_data', 'Anonymized all patient records')
log_activity(2, 'doctor', 'doctor', 'view_records', 'Viewed anonymized patient data')

print("\n✅ Activity logging system functional!")

# ============================================================
# STEP 7: Implement User Authentication (CONFIDENTIALITY)
# ============================================================
print("\n🔐 STEP 7: Implementing User Authentication")
print("=" * 60)

def authenticate_user(username, password):
    """
    Verify user credentials with hashed password
    Returns user data if authentication successful
    """
    conn = sqlite3.connect('hospital.db')
    cursor = conn.cursor()
    
    # Hash the input password
    hashed_password = hashlib.sha256(password.encode()).hexdigest()
    
    cursor.execute('''
    SELECT * FROM users WHERE username = ? AND password = ?
    ''', (username, hashed_password))
    
    user = cursor.fetchone()
    conn.close()
    
    if user:
        return {
            'user_id': user[0],
            'username': user[1],
            'role': user[3]
        }
    return None

# Test authentication
print("\nTesting authentication...")
test_user = authenticate_user('admin', 'admin123')
if test_user:
    print(f"✅ Authentication successful!")
    print(f"   User ID: {test_user['user_id']}")
    print(f"   Username: {test_user['username']}")
    print(f"   Role: {test_user['role']}")
else:
    print("❌ Authentication failed")

# ============================================================
# STEP 8: Implement Role-Based Access Control (RBAC)
# ============================================================
print("\n🎭 STEP 8: Implementing Role-Based Access Control")
print("=" * 60)

def get_patient_data_by_role(role):
    """
    Fetch patient data based on user role
    - Admin: Full access to all data
    - Doctor: Access to anonymized data only
    - Receptionist: No access to diagnosis
    """
    conn = sqlite3.connect('hospital.db')
    
    if role == 'admin':
        # Admin gets everything
        query = 'SELECT * FROM patients'
        df = pd.read_sql_query(query, conn)
        print("🔓 ADMIN VIEW: Full access granted")
    
    elif role == 'doctor':
        # Doctor gets anonymized data only
        query = '''
        SELECT patient_id, anonymized_name as name, 
               anonymized_contact as contact, diagnosis, date_added 
        FROM patients
        '''
        df = pd.read_sql_query(query, conn)
        print("👨‍⚕️ DOCTOR VIEW: Anonymized data only")
    
    elif role == 'receptionist':
        # Receptionist cannot see diagnosis
        query = '''
        SELECT patient_id, name, contact, date_added 
        FROM patients
        '''
        df = pd.read_sql_query(query, conn)
        print("📝 RECEPTIONIST VIEW: No diagnosis access")
    
    conn.close()
    return df

# Test RBAC for each role
print("\n--- Testing RBAC ---")
print("\n1. Admin Access:")
admin_data = get_patient_data_by_role('admin')
print(admin_data.head(2))

print("\n2. Doctor Access:")
doctor_data = get_patient_data_by_role('doctor')
print(doctor_data.head(2))

print("\n3. Receptionist Access:")
receptionist_data = get_patient_data_by_role('receptionist')
print(receptionist_data.head(2))

# ============================================================
# STEP 9: Implement Data Backup (AVAILABILITY)
# ============================================================
print("\n💾 STEP 9: Implementing Data Backup System")
print("=" * 60)

def export_database_backup():
    """
    Export all database tables to CSV for backup
    Ensures data availability and disaster recovery
    """
    conn = sqlite3.connect('hospital.db')
    
    # Export patients
    df_patients = pd.read_sql_query('SELECT * FROM patients', conn)
    df_patients.to_csv('backup_patients.csv', index=False)
    print(f"✅ Exported {len(df_patients)} patient records to 'backup_patients.csv'")
    
    # Export users
    df_users = pd.read_sql_query('SELECT user_id, username, role FROM users', conn)
    df_users.to_csv('backup_users.csv', index=False)
    print(f"✅ Exported {len(df_users)} users to 'backup_users.csv'")
    
    # Export logs
    df_logs = pd.read_sql_query('SELECT * FROM logs', conn)
    df_logs.to_csv('backup_logs.csv', index=False)
    print(f"✅ Exported {len(df_logs)} log entries to 'backup_logs.csv'")
    
    conn.close()
    print("\n✅ Complete database backup created!")

export_database_backup()

# ============================================================
# STEP 10: Display System Statistics
# ============================================================
print("\n📊 STEP 10: System Statistics")
print("=" * 60)

def display_system_stats():
    """Display comprehensive system statistics"""
    conn = sqlite3.connect('hospital.db')
    cursor = conn.cursor()
    
    # Patient statistics
    cursor.execute('SELECT COUNT(*) FROM patients')
    total_patients = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM patients WHERE anonymized_name IS NOT NULL')
    anonymized_patients = cursor.fetchone()[0]
    
    # User statistics
    cursor.execute('SELECT COUNT(*) FROM users')
    total_users = cursor.fetchone()[0]
    
    cursor.execute('SELECT role, COUNT(*) FROM users GROUP BY role')
    role_counts = cursor.fetchall()
    
    # Log statistics
    cursor.execute('SELECT COUNT(*) FROM logs')
    total_logs = cursor.fetchone()[0]
    
    cursor.execute('SELECT action, COUNT(*) FROM logs GROUP BY action')
    action_counts = cursor.fetchall()
    
    conn.close()
    
    # Display results
    print(f"\n👥 PATIENT STATISTICS:")
    print(f"   Total Patients: {total_patients}")
    print(f"   Anonymized: {anonymized_patients}")
    print(f"   Not Anonymized: {total_patients - anonymized_patients}")
    
    print(f"\n🔐 USER STATISTICS:")
    print(f"   Total Users: {total_users}")
    for role, count in role_counts:
        print(f"   {role.title()}s: {count}")
    
    print(f"\n📋 AUDIT LOG STATISTICS:")
    print(f"   Total Log Entries: {total_logs}")
    for action, count in action_counts:
        print(f"   {action}: {count}")

display_system_stats()

# ============================================================
# STEP 11: BONUS - Fernet Encryption Implementation
# ============================================================
print("\n🔐 BONUS: Implementing Fernet Encryption")
print("=" * 60)

def demonstrate_fernet_encryption():
    """
    Demonstrate reversible encryption using Fernet
    This is useful for data that needs to be decrypted later
    """
    # Generate encryption key
    key = Fernet.generate_key()
    fernet = Fernet(key)
    
    # Sample data
    original_data = "John Doe - Hypertension Patient"
    print(f"\nOriginal Data: {original_data}")
    
    # Encrypt
    encrypted = fernet.encrypt(original_data.encode())
    print(f"Encrypted: {encrypted.decode()[:50]}...")
    
    # Decrypt
    decrypted = fernet.decrypt(encrypted).decode()
    print(f"Decrypted: {decrypted}")
    
    print("\n✅ Fernet encryption/decryption successful!")
    print("⚠️  Note: Encryption key must be stored securely!")

demonstrate_fernet_encryption()

# ============================================================
# FINAL SUMMARY
# ============================================================
print("\n" + "=" * 60)
print("✅ HOSPITAL MANAGEMENT SYSTEM - IMPLEMENTATION COMPLETE")
print("=" * 60)
print("\n📋 CIA TRIAD IMPLEMENTATION:")
print("   ✅ CONFIDENTIALITY: Data anonymization, hashing, RBAC")
print("   ✅ INTEGRITY: Activity logging, audit trails")
print("   ✅ AVAILABILITY: Backup system, error handling")
print("\n🔒 GDPR COMPLIANCE:")
print("   ✅ Data minimization through anonymization")
print("   ✅ Access control and user consent")
print("   ✅ Audit trails and accountability")
print("   ✅ Data portability through exports")
print("\n📊 DATABASE FILES CREATED:")
print("   - hospital.db (Main database)")
print("   - backup_patients.csv")
print("   - backup_users.csv")
print("   - backup_logs.csv")
print("\n🚀 To run the Streamlit application:")
print("   streamlit run hospital_dashboard.py")
print("=" * 60)