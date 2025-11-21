"""
System Verification Script
Run this to verify database setup and system functionality
"""

import sqlite3
import os

def verify_system():
    """Comprehensive system verification"""
    
    print("=" * 70)
    print("🔍 HOSPITAL MANAGEMENT SYSTEM - VERIFICATION CHECK")
    print("=" * 70)
    
    # Check 1: Database file exists
    print("\n1️⃣  Checking database file...")
    if os.path.exists('hospital.db'):
        print("   ✅ Database file found: hospital.db")
        file_size = os.path.getsize('hospital.db') / 1024  # KB
        print(f"   📊 File size: {file_size:.2f} KB")
    else:
        print("   ❌ Database file not found!")
        print("   💡 Run: python database_setup.py")
        return
    
    # Connect to database
    try:
        conn = sqlite3.connect('hospital.db')
        cursor = conn.cursor()
        print("   ✅ Database connection successful")
    except Exception as e:
        print(f"   ❌ Database connection failed: {e}")
        return
    
    # Check 2: Verify tables
    print("\n2️⃣  Checking database tables...")
    cursor.execute("""
        SELECT name FROM sqlite_master 
        WHERE type='table' 
        ORDER BY name
    """)
    tables = cursor.fetchall()
    
    expected_tables = ['users', 'patients', 'logs']
    found_tables = [table[0] for table in tables]
    
    for table in expected_tables:
        if table in found_tables:
            print(f"   ✅ Table '{table}' exists")
        else:
            print(f"   ❌ Table '{table}' missing!")
    
    # Check 3: Verify users
    print("\n3️⃣  Checking user accounts...")
    cursor.execute("SELECT username, role FROM users")
    users = cursor.fetchall()
    
    if users:
        print(f"   ✅ Found {len(users)} users:")
        for username, role in users:
            print(f"      • {username} ({role})")
    else:
        print("   ⚠️  No users found in database")
    
    # Check 4: Verify patients
    print("\n4️⃣  Checking patient records...")
    cursor.execute("SELECT COUNT(*) FROM patients")
    patient_count = cursor.fetchone()[0]
    print(f"   ✅ Total patients: {patient_count}")
    
    cursor.execute("SELECT COUNT(*) FROM patients WHERE anonymized_name IS NOT NULL")
    anonymized_count = cursor.fetchone()[0]
    print(f"   🔒 Anonymized records: {anonymized_count}")
    
    # Check 5: Verify logs
    print("\n5️⃣  Checking activity logs...")
    cursor.execute("SELECT COUNT(*) FROM logs")
    log_count = cursor.fetchone()[0]
    print(f"   ✅ Total log entries: {log_count}")
    
    if log_count > 0:
        cursor.execute("""
            SELECT action, COUNT(*) 
            FROM logs 
            GROUP BY action
        """)
        actions = cursor.fetchall()
        print("   📋 Actions logged:")
        for action, count in actions:
            print(f"      • {action}: {count}")
    
    # Check 6: Sample data
    print("\n6️⃣  Sample patient data:")
    cursor.execute("SELECT patient_id, name, diagnosis FROM patients LIMIT 3")
    samples = cursor.fetchall()
    for pid, name, diagnosis in samples:
        print(f"   • ID {pid}: {name} - {diagnosis}")
    
    conn.close()
    
    # Check 7: Python dependencies
    print("\n7️⃣  Checking Python dependencies...")
    dependencies = ['streamlit', 'pandas', 'cryptography']
    
    for dep in dependencies:
        try:
            __import__(dep)
            print(f"   ✅ {dep} installed")
        except ImportError:
            print(f"   ❌ {dep} not installed")
            print(f"      💡 Run: pip install {dep}")
    
    # Final summary
    print("\n" + "=" * 70)
    print("✅ SYSTEM VERIFICATION COMPLETE")
    print("=" * 70)
    print("\n🚀 To start the application:")
    print("   streamlit run hospital_dashboard.py")
    print("\n📖 For Jupyter notebook:")
    print("   python Assignment4.py")
    print("=" * 70)

if __name__ == "__main__":
    verify_system()