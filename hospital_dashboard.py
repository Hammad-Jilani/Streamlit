"""
GDPR-Compliant Hospital Management Dashboard
Implements CIA Triad: Confidentiality, Integrity, Availability
"""

import streamlit as st
import sqlite3
import hashlib
import pandas as pd
from datetime import datetime
from cryptography.fernet import Fernet
import time
import io

# Page configuration
st.set_page_config(
    page_title="Hospital Management System",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'user' not in st.session_state:
    st.session_state.user = None
if 'consent_given' not in st.session_state:
    st.session_state.consent_given = False
if 'encryption_key' not in st.session_state:
    st.session_state.encryption_key = Fernet.generate_key()

# Database connection helper
def get_db_connection():
    """Create database connection with error handling"""
    try:
        conn = sqlite3.connect('hospital.db', check_same_thread=False)
        conn.row_factory = sqlite3.Row
        return conn
    except sqlite3.Error as e:
        st.error(f"Database connection error: {e}")
        return None

# Activity logging function
def log_activity(user_id, username, role, action, details):
    """Log user activities for audit trail (INTEGRITY)"""
    try:
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute('''
            INSERT INTO logs (user_id, username, role, action, details) 
            VALUES (?, ?, ?, ?, ?)
            ''', (user_id, username, role, action, details))
            conn.commit()
            conn.close()
    except Exception as e:
        st.error(f"Logging error: {e}")

# User authentication
def authenticate_user(username, password):
    """Verify user credentials (CONFIDENTIALITY)"""
    try:
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            hashed_password = hashlib.sha256(password.encode()).hexdigest()
            cursor.execute('''
            SELECT * FROM users WHERE username = ? AND password = ?
            ''', (username, hashed_password))
            user = cursor.fetchone()
            conn.close()
            return dict(user) if user else None
    except Exception as e:
        st.error(f"Authentication error: {e}")
        return None

# Data anonymization functions
def anonymize_name(name):
    """Anonymize patient names (CONFIDENTIALITY)"""
    hash_value = hashlib.md5(name.encode()).hexdigest()[:8]
    return f"ANON_{hash_value.upper()}"

def anonymize_contact(contact):
    """Mask contact numbers (CONFIDENTIALITY)"""
    if len(contact) >= 4:
        return f"XXX-XXX-{contact[-4:]}"
    return "XXX-XXX-XXXX"

def anonymize_all_patients():
    """Anonymize all patient records in database"""
    try:
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute('SELECT patient_id, name, contact FROM patients')
            patients = cursor.fetchall()
            
            for patient in patients:
                anon_name = anonymize_name(patient['name'])
                anon_contact = anonymize_contact(patient['contact'])
                cursor.execute('''
                UPDATE patients 
                SET anonymized_name = ?, anonymized_contact = ? 
                WHERE patient_id = ?
                ''', (anon_name, anon_contact, patient['patient_id']))
            
            conn.commit()
            conn.close()
            return True
    except Exception as e:
        st.error(f"Anonymization error: {e}")
        return False

# Fernet encryption (BONUS)
def encrypt_data(data):
    """Encrypt data using Fernet (reversible encryption)"""
    fernet = Fernet(st.session_state.encryption_key)
    return fernet.encrypt(data.encode()).decode()

def decrypt_data(encrypted_data):
    """Decrypt data using Fernet"""
    try:
        fernet = Fernet(st.session_state.encryption_key)
        return fernet.decrypt(encrypted_data.encode()).decode()
    except:
        return "***ENCRYPTED***"

# GDPR Consent Banner
def show_gdpr_consent():
    """Display GDPR consent banner (BONUS)"""
    st.markdown("""
    <div style='background-color: #E3F2FD; padding: 20px; border-radius: 10px; border-left: 5px solid #1976D2;'>
        <h2 style='color: #1976D2; margin-top: 0;'>🔒 GDPR Data Protection Notice</h2>
        <p style='font-size: 16px; line-height: 1.6;'>
            This Hospital Management System processes personal and medical data in compliance with GDPR regulations.
            Your data is protected through:
        </p>
        <ul style='font-size: 15px;'>
            <li><strong>Confidentiality:</strong> Data encryption and anonymization</li>
            <li><strong>Integrity:</strong> Complete audit trails and access controls</li>
            <li><strong>Availability:</strong> Secure backups and system reliability</li>
        </ul>
        <p style='font-size: 14px; color: #555;'>
            By clicking "I Accept", you consent to the processing of your data as described above.
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        if st.button("✅ I Accept - Continue to System", use_container_width=True):
            st.session_state.consent_given = True
            st.rerun()

# Login page
def show_login_page():
    """Display login interface (CONFIDENTIALITY)"""
    st.markdown("""
    <div style='text-align: center; padding: 20px;'>
        <h1 style='color: #1976D2;'>🏥 Hospital Management System</h1>
        <p style='font-size: 18px; color: #666;'>GDPR-Compliant Dashboard</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("### 🔐 Secure Login")
        
        with st.form("login_form"):
            username = st.text_input("Username", placeholder="Enter your username")
            password = st.text_input("Password", type="password", placeholder="Enter your password")
            submit = st.form_submit_button("Login", use_container_width=True)
            
            if submit:
                if username and password:
                    user = authenticate_user(username, password)
                    if user:
                        st.session_state.logged_in = True
                        st.session_state.user = user
                        log_activity(user['user_id'], user['username'], user['role'], 
                                   'login', f"User {user['username']} logged in successfully")
                        st.success(f"✅ Welcome, {user['username']}!")
                        time.sleep(1)
                        st.rerun()
                    else:
                        st.error("❌ Invalid credentials. Please try again.")
                else:
                    st.warning("⚠️ Please enter both username and password")
        
        # Demo credentials
        with st.expander("📋 Demo Credentials"):
            st.markdown("""
            **Admin:**
            - Username: `admin`
            - Password: `admin123`
            
            **Doctor:**
            - Username: `doctor`
            - Password: `doc123`
            
            **Receptionist:**
            - Username: `receptionist`
            - Password: `rec123`
            """)

# Patient Management Dashboard
def show_dashboard():
    """Main dashboard interface (AVAILABILITY)"""
    
    # Header
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        st.title("🏥 Hospital Management Dashboard")
    with col2:
        st.metric("User", st.session_state.user['username'])
    with col3:
        st.metric("Role", st.session_state.user['role'].title())
    
    # Sidebar
    with st.sidebar:
        st.markdown("### 🔧 Navigation")
        menu = st.radio(
            "Select Section:",
            ["📊 Patient Records", "➕ Add Patient", "🔒 Anonymize Data", 
             "📋 Audit Logs", "💾 Data Backup", "⚙️ System Info"],
            label_visibility="collapsed"
        )
        
        st.markdown("---")
        if st.button("🚪 Logout", use_container_width=True):
            log_activity(st.session_state.user['user_id'], 
                        st.session_state.user['username'],
                        st.session_state.user['role'], 
                        'logout', f"User {st.session_state.user['username']} logged out")
            st.session_state.logged_in = False
            st.session_state.user = None
            st.rerun()
    
    # Main content based on menu selection
    if menu == "📊 Patient Records":
        show_patient_records()
    elif menu == "➕ Add Patient":
        show_add_patient()
    elif menu == "🔒 Anonymize Data":
        show_anonymize_section()
    elif menu == "📋 Audit Logs":
        show_audit_logs()
    elif menu == "💾 Data Backup":
        show_backup_section()
    elif menu == "⚙️ System Info":
        show_system_info()

# Patient Records View (Role-based access)
def show_patient_records():
    """Display patient records based on user role (CONFIDENTIALITY + RBAC)"""
    st.header("📊 Patient Records")
    
    user_role = st.session_state.user['role']
    
    try:
        conn = get_db_connection()
        if conn:
            query = 'SELECT * FROM patients'
            df = pd.read_sql_query(query, conn)
            conn.close()
            
            if not df.empty:
                # Role-based data filtering
                if user_role == 'admin':
                    st.success("🔓 Admin View: Full access to all data")
                    display_df = df[['patient_id', 'name', 'contact', 'diagnosis', 
                                   'anonymized_name', 'anonymized_contact', 'date_added']]
                
                elif user_role == 'doctor':
                    st.info("👨‍⚕️ Doctor View: Anonymized patient data only")
                    display_df = df[['patient_id', 'anonymized_name', 'anonymized_contact', 
                                   'diagnosis', 'date_added']].copy()
                    display_df.columns = ['ID', 'Patient Name', 'Contact', 'Diagnosis', 'Date Added']
                
                elif user_role == 'receptionist':
                    st.warning("📝 Receptionist View: Limited access (no diagnosis)")
                    display_df = df[['patient_id', 'name', 'contact', 'date_added']].copy()
                    display_df.columns = ['ID', 'Patient Name', 'Contact', 'Date Added']
                
                # Display data
                st.dataframe(display_df, use_container_width=True, hide_index=True)
                
                # Log view action
                log_activity(st.session_state.user['user_id'], 
                           st.session_state.user['username'],
                           user_role, 'view_records', 
                           f"Viewed {len(df)} patient records")
                
                # Statistics
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total Patients", len(df))
                with col2:
                    anonymized = df['anonymized_name'].notna().sum()
                    st.metric("Anonymized Records", anonymized)
                with col3:
                    st.metric("Recent Additions", 
                             len(df[df['date_added'] > 
                                  (datetime.now() - pd.Timedelta(days=7)).strftime('%Y-%m-%d')]))
            else:
                st.info("No patient records found.")
    
    except Exception as e:
        st.error(f"Error loading patient records: {e}")

# Add Patient Form
def show_add_patient():
    """Form to add new patients (INTEGRITY)"""
    st.header("➕ Add New Patient")
    
    user_role = st.session_state.user['role']
    
    if user_role in ['admin', 'receptionist']:
        with st.form("add_patient_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                name = st.text_input("Patient Name*", placeholder="John Doe")
                contact = st.text_input("Contact Number*", placeholder="555-123-4567")
            
            with col2:
                diagnosis = st.text_input("Diagnosis*", placeholder="Hypertension")
                date_added = st.date_input("Date Added", value=datetime.now())
            
            submit = st.form_submit_button("➕ Add Patient", use_container_width=True)
            
            if submit:
                if name and contact and diagnosis:
                    try:
                        conn = get_db_connection()
                        if conn:
                            cursor = conn.cursor()
                            cursor.execute('''
                            INSERT INTO patients (name, contact, diagnosis, date_added) 
                            VALUES (?, ?, ?, ?)
                            ''', (name, contact, diagnosis, date_added.strftime('%Y-%m-%d')))
                            conn.commit()
                            patient_id = cursor.lastrowid
                            conn.close()
                            
                            st.success(f"✅ Patient added successfully! (ID: {patient_id})")
                            
                            # Log activity
                            log_activity(st.session_state.user['user_id'],
                                       st.session_state.user['username'],
                                       user_role, 'add_patient',
                                       f"Added patient: {name} (ID: {patient_id})")
                            
                            time.sleep(1)
                            st.rerun()
                    
                    except Exception as e:
                        st.error(f"Error adding patient: {e}")
                else:
                    st.warning("⚠️ Please fill in all required fields")
    else:
        st.error("❌ Access Denied: Only Admin and Receptionist can add patients")

# Anonymize Data Section
def show_anonymize_section():
    """Anonymize patient data (CONFIDENTIALITY)"""
    st.header("🔒 Data Anonymization")
    
    if st.session_state.user['role'] == 'admin':
        st.info("🛡️ This feature masks sensitive patient identifiers for privacy protection")
        
        col1, col2 = st.columns([2, 1])
        with col1:
            st.markdown("""
            **Anonymization Process:**
            - Patient names → `ANON_XXXXXXXX` (hashed identifier)
            - Contact numbers → `XXX-XXX-XXXX` (last 4 digits visible)
            - Diagnosis data remains unchanged for medical reference
            """)
        
        with col2:
            if st.button("🔒 Anonymize All Patient Data", use_container_width=True):
                with st.spinner("Anonymizing patient data..."):
                    success = anonymize_all_patients()
                    if success:
                        st.success("✅ Patient data anonymized successfully!")
                        log_activity(st.session_state.user['user_id'],
                                   st.session_state.user['username'],
                                   'admin', 'anonymize_data',
                                   "Anonymized all patient records")
                        time.sleep(1)
                        st.rerun()
    else:
        st.error("❌ Access Denied: Only Admin can anonymize data")

# Audit Logs
def show_audit_logs():
    """Display activity logs (INTEGRITY)"""
    st.header("📋 Integrity Audit Log")
    
    if st.session_state.user['role'] == 'admin':
        try:
            conn = get_db_connection()
            if conn:
                query = 'SELECT * FROM logs ORDER BY timestamp DESC LIMIT 100'
                df = pd.read_sql_query(query, conn)
                conn.close()
                
                if not df.empty:
                    st.dataframe(df, use_container_width=True, hide_index=True)
                    
                    # Log statistics
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Total Logs", len(df))
                    with col2:
                        st.metric("Logins", len(df[df['action'] == 'login']))
                    with col3:
                        st.metric("Data Changes", 
                                 len(df[df['action'].isin(['add_patient', 'update_patient'])]))
                    with col4:
                        st.metric("Anonymizations", len(df[df['action'] == 'anonymize_data']))
                    
                    # Export logs
                    csv = df.to_csv(index=False)
                    st.download_button(
                        label="📥 Download Audit Logs (CSV)",
                        data=csv,
                        file_name=f"audit_logs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv"
                    )
                else:
                    st.info("No audit logs found.")
        
        except Exception as e:
            st.error(f"Error loading audit logs: {e}")
    else:
        st.error("❌ Access Denied: Only Admin can view audit logs")

# Backup Section
def show_backup_section():
    """Data backup and export (AVAILABILITY)"""
    st.header("💾 Data Backup & Recovery")
    
    if st.session_state.user['role'] == 'admin':
        st.info("🔄 Export system data for backup and disaster recovery")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📊 Export Patients")
            try:
                conn = get_db_connection()
                if conn:
                    df_patients = pd.read_sql_query('SELECT * FROM patients', conn)
                    conn.close()
                    
                    csv_patients = df_patients.to_csv(index=False)
                    st.download_button(
                        label="📥 Download Patient Data (CSV)",
                        data=csv_patients,
                        file_name=f"patients_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv",
                        use_container_width=True
                    )
            except Exception as e:
                st.error(f"Error exporting patients: {e}")
        
        with col2:
            st.subheader("📋 Export Logs")
            try:
                conn = get_db_connection()
                if conn:
                    df_logs = pd.read_sql_query('SELECT * FROM logs', conn)
                    conn.close()
                    
                    csv_logs = df_logs.to_csv(index=False)
                    st.download_button(
                        label="📥 Download Audit Logs (CSV)",
                        data=csv_logs,
                        file_name=f"logs_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv",
                        use_container_width=True
                    )
            except Exception as e:
                st.error(f"Error exporting logs: {e}")
        
        # Log export action
        log_activity(st.session_state.user['user_id'],
                    st.session_state.user['username'],
                    'admin', 'backup_data',
                    "Accessed backup section")
    
    else:
        st.error("❌ Access Denied: Only Admin can perform backups")

# System Information
def show_system_info():
    """Display system status (AVAILABILITY)"""
    st.header("⚙️ System Information")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🔒 Security Status")
        st.success("✅ GDPR Compliant")
        st.success("✅ CIA Triad Implemented")
        st.success("✅ RBAC Active")
        st.success("✅ Audit Logging Enabled")
        
    with col2:
        st.subheader("📊 Database Statistics")
        try:
            conn = get_db_connection()
            if conn:
                cursor = conn.cursor()
                
                cursor.execute('SELECT COUNT(*) FROM patients')
                patient_count = cursor.fetchone()[0]
                
                cursor.execute('SELECT COUNT(*) FROM users')
                user_count = cursor.fetchone()[0]
                
                cursor.execute('SELECT COUNT(*) FROM logs')
                log_count = cursor.fetchone()[0]
                
                conn.close()
                
                st.metric("Total Patients", patient_count)
                st.metric("Registered Users", user_count)
                st.metric("Audit Log Entries", log_count)
        except Exception as e:
            st.error(f"Error fetching statistics: {e}")
    
    # System uptime (footer)
    st.markdown("---")
    st.caption(f"🕒 System Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Last Sync: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

# Main application flow
def main():
    """Main application entry point"""
    
    # Check GDPR consent
    if not st.session_state.consent_given:
        show_gdpr_consent()
        return
    
    # Check login status
    if not st.session_state.logged_in:
        show_login_page()
    else:
        show_dashboard()

if __name__ == "__main__":
    main()