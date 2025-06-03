import streamlit as st
import os
import pandas as pd
import numpy as np
import datetime
from PIL import Image
from utils.data_loader import load_sample_data, get_weather_data
from utils.data_processor import preprocess_data
from utils.ml_models import train_prediction_model, predict_yield
from utils.visualization import plot_prediction_results, plot_geographic_data

# Import all page modules
import pages.marketplace
import pages.financial_tools
import pages.advanced_analytics
import pages.blockchain_traceability
import pages.documentation

# Try to import drone_analysis page, which might depend on TensorFlow
try:
    import pages.drone_analysis
except (ImportError, ModuleNotFoundError, AttributeError, TypeError) as e:
    # Log the error but continue - the app will handle this in the navigation
    print(f"Warning: Could not import drone_analysis module: {str(e)}")

# Set page config
st.set_page_config(
    page_title="ASCASPAI - Agricultural Intelligence Platform",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="collapsed",
    menu_items={
        'Get Help': None,
        'Report a bug': None,
        'About': None
    }
)

# Hide default streamlit sidebar navigation and footer
with open('.streamlit/hide_pages.css') as f:
    hide_streamlit_style = f'<style>{f.read()}</style>'
    st.markdown(hide_streamlit_style, unsafe_allow_html=True)

# Additional logic to control sidebar visibility
if 'authenticated' in st.session_state and st.session_state.authenticated:
    # Show sidebar only when authenticated
    st.markdown("""
    <style>
    [data-testid="stSidebar"] {visibility: visible !important;}
    </style>
    """, unsafe_allow_html=True)

# Define session state variables if they don't exist
if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False
if 'user_role' not in st.session_state:
    st.session_state.user_role = None
if 'user_data' not in st.session_state:
    st.session_state.user_data = None
if 'prediction_results' not in st.session_state:
    st.session_state.prediction_results = None
if 'admin_option' not in st.session_state:
    st.session_state.admin_option = "User Management"
if 'show_add_user' not in st.session_state:
    st.session_state.show_add_user = False
if 'show_pre_login_docs' not in st.session_state:
    st.session_state.show_pre_login_docs = False

# Login function
def login(username, password, role):
    # In a real app, this would verify against a database
    # For MVP purposes, we'll use simple validation
    # Special case for Super Admin
    if username == "admin" and password == "admin" and role == "Super Admin":
        st.session_state.authenticated = True
        st.session_state.user_role = "Super Admin"
        st.session_state.user_data = {
            "username": username,
            "role": "Super Admin",
            "id": f"user_{username}_superadmin",
            "permissions": ["all"]
        }
        return True
    # Regular user authentication
    elif username and password:
        st.session_state.authenticated = True
        st.session_state.user_role = role
        st.session_state.user_data = {
            "username": username,
            "role": role,
            "id": f"user_{username}_{role}",
            "permissions": get_role_permissions(role)
        }
        return True
    return False

def get_role_permissions(role):
    """
    Return permissions based on user role from the ASCASPAI stakeholder model
    """
    base_permissions = ["view_dashboard", "view_profile", "access_weather_data", "access_knowledge_sharing"]
    
    if role == "Land Owner/Farmer":
        return base_permissions + ["crop_prediction", "land_management", "view_stakeholders", "view_reports", "access_supply_chain"]
    elif role == "Land Registry Official":
        return base_permissions + ["view_all_land", "register_land", "land_management", "view_stakeholders"]
    elif role == "Environmental Authority":
        return base_permissions + ["view_all_land", "categorize_land", "view_analytics", "view_reports"]
    elif role == "Agriculture Department":
        return base_permissions + ["view_all_land", "crop_prediction", "view_analytics", "land_management", "view_reports", "access_supply_chain"]
    elif role == "Materials Manufacturer":
        return base_permissions + ["view_marketplace", "manage_products", "view_stakeholders", "view_reports", "access_supply_chain"]
    elif role == "Transport Supplier":
        return base_permissions + ["view_logistics", "manage_shipments", "view_stakeholders", "view_reports", "access_supply_chain"]
    elif role == "Economic Center Manager":
        return base_permissions + ["view_marketplace", "view_analytics", "view_stakeholders", "view_reports", "access_supply_chain"]
    elif role == "Bank/Financial Institution":
        return base_permissions + ["view_financial_data", "manage_loans", "view_stakeholders", "view_reports"]
    elif role == "Storage Facility Provider":
        return base_permissions + ["view_logistics", "storage_management", "view_stakeholders", "view_reports", "access_supply_chain"]
    elif role == "Value Addition Facility":
        return base_permissions + ["view_marketplace", "manage_processing", "view_stakeholders", "view_reports", "access_supply_chain"]
    elif role == "Exporter":
        return base_permissions + ["view_marketplace", "manage_export", "view_stakeholders", "view_reports", "access_supply_chain"]
    elif role == "Super Admin":
        return ["all"]
    else:
        return base_permissions

# Check if user has permission
def has_permission(permission):
    if not st.session_state.authenticated:
        return False
    
    if "all" in st.session_state.user_data.get("permissions", []):
        return True
    
    return permission in st.session_state.user_data.get("permissions", [])

# Sidebar navigation
def sidebar_nav():
    # Only show sidebar when authenticated
    if not st.session_state.authenticated:
        return None
        
    with st.sidebar:
        st.image("assets/logo.jpeg", width=200)
        st.title("ASCASPAI")
        st.subheader("Agricultural Intelligence Platform")
        
        st.success(f"Logged in as: {st.session_state.user_data['username']} ({st.session_state.user_role})")
        
        # Regular navigation options
        nav_options = ["Home", "Crop Yield Prediction", "Data Analysis", "Drone Imagery Analysis", "Land Management", 
                      "Knowledge Sharing", "Weather Integration", "Supply Chain Optimization", "Blockchain Traceability", 
                      "Marketplace", "Financial Tools", "Advanced Analytics", 
                      "Stakeholder Management", "Reports", "Documentation", "Settings"]
        
        # Special Admin Panel for Super Admin
        if st.session_state.user_role == "Super Admin":
            st.markdown("---")
            st.subheader("🔐 Admin Panel")
            admin_option = st.radio(
                "Admin Options",
                ["User Management", "System Settings", "Activity Logs", "Database Management"],
                key="admin_options"
            )
            # Store the selected admin option in session state
            st.session_state.admin_option = admin_option
            st.markdown("---")
        
        nav_option = st.radio(
            "Navigation",
            nav_options,
            key="Navigation"
        )
        
        if st.button("Logout"):
            st.session_state.authenticated = False
            st.session_state.user_role = None
            st.session_state.user_data = None
            st.rerun()
            
        return nav_option

# Admin page renderers
def render_admin_user_management():
    st.title("User Management")
    st.write("Manage all users in the system.")
    
    # Sample users for the MVP representing each stakeholder role
    users = [
        {"id": "1", "username": "farmer1", "role": "Land Owner/Farmer", "status": "Active", "last_login": "2025-04-28"},
        {"id": "2", "username": "registry1", "role": "Land Registry Official", "status": "Active", "last_login": "2025-04-27"},
        {"id": "3", "username": "envauth1", "role": "Environmental Authority", "status": "Active", "last_login": "2025-04-26"},
        {"id": "4", "username": "agdept1", "role": "Agriculture Department", "status": "Active", "last_login": "2025-04-25"},
        {"id": "5", "username": "manufact1", "role": "Materials Manufacturer", "status": "Active", "last_login": "2025-04-24"},
        {"id": "6", "username": "transport1", "role": "Transport Supplier", "status": "Active", "last_login": "2025-04-23"},
        {"id": "7", "username": "ecmanager1", "role": "Economic Center Manager", "status": "Active", "last_login": "2025-04-22"},
        {"id": "8", "username": "bank1", "role": "Bank/Financial Institution", "status": "Active", "last_login": "2025-04-21"},
        {"id": "9", "username": "storage1", "role": "Storage Facility Provider", "status": "Active", "last_login": "2025-04-20"},
        {"id": "10", "username": "valueadd1", "role": "Value Addition Facility", "status": "Active", "last_login": "2025-04-19"},
        {"id": "11", "username": "export1", "role": "Exporter", "status": "Active", "last_login": "2025-04-18"},
        {"id": "12", "username": "admin", "role": "Super Admin", "status": "Active", "last_login": "2025-04-29"}
    ]
    
    # User management tools
    st.subheader("User List")
    
    # Filter options
    col1, col2, col3 = st.columns(3)
    with col1:
        role_filter = st.selectbox("Filter by Role", ["All", 
                                                     "Land Owner/Farmer", 
                                                     "Land Registry Official", 
                                                     "Environmental Authority", 
                                                     "Agriculture Department", 
                                                     "Materials Manufacturer",
                                                     "Transport Supplier", 
                                                     "Economic Center Manager", 
                                                     "Bank/Financial Institution", 
                                                     "Storage Facility Provider",
                                                     "Value Addition Facility", 
                                                     "Exporter", 
                                                     "Super Admin"])
    with col2:
        status_filter = st.selectbox("Filter by Status", ["All", "Active", "Inactive"])
    with col3:
        search = st.text_input("Search by Username")
    
    # Apply filters
    filtered_users = users
    if role_filter != "All":
        filtered_users = [u for u in filtered_users if u["role"] == role_filter]
    if status_filter != "All":
        filtered_users = [u for u in filtered_users if u["status"] == status_filter]
    if search:
        filtered_users = [u for u in filtered_users if search.lower() in u["username"].lower()]
    
    # Display users
    st.dataframe(pd.DataFrame(filtered_users))
    
    # User actions
    st.subheader("User Actions")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("Add New User"):
            st.session_state.show_add_user = True
    with col2:
        if st.button("Edit Selected User"):
            st.info("Please select a user to edit.")
    with col3:
        if st.button("Deactivate Selected User"):
            st.warning("This will deactivate the selected user. Are you sure?")
    
    # Show add user form if requested
    if st.session_state.get("show_add_user", False):
        st.subheader("Add New User")
        with st.form("add_user_form"):
            new_username = st.text_input("Username")
            new_password = st.text_input("Password", type="password")
            new_role = st.selectbox("Role", [
                "Land Owner/Farmer", 
                "Land Registry Official", 
                "Environmental Authority", 
                "Agriculture Department", 
                "Materials Manufacturer",
                "Transport Supplier", 
                "Economic Center Manager", 
                "Bank/Financial Institution", 
                "Storage Facility Provider",
                "Value Addition Facility", 
                "Exporter", 
                "Super Admin"
            ])
            new_email = st.text_input("Email")
            
            submit_new_user = st.form_submit_button("Add User")
        
        if submit_new_user:
            if new_username and new_password:
                st.success(f"User {new_username} added successfully!")
                st.session_state.show_add_user = False
            else:
                st.error("Please fill in all required fields.")

def render_admin_system_settings():
    st.title("System Settings")
    st.write("Configure global system settings.")
    
    # System settings sections
    tab1, tab2, tab3 = st.tabs(["General Settings", "Security Settings", "Database Settings"])
    
    with tab1:
        st.subheader("General System Settings")
        
        st.selectbox("Default Language", ["English", "Hindi", "Bengali", "Tamil", "Telugu"])
        st.selectbox("Default Units", ["Metric", "Imperial"])
        st.number_input("Session Timeout (minutes)", min_value=5, max_value=120, value=30)
        
        st.checkbox("Enable Beta Features", value=False)
        st.checkbox("Enable Weather API Integration", value=True)
        st.checkbox("Enable Market Price Updates", value=True)
        
        if st.button("Save General Settings"):
            st.success("General settings saved successfully!")
    
    with tab2:
        st.subheader("Security Settings")
        
        st.number_input("Minimum Password Length", min_value=6, max_value=20, value=8)
        st.checkbox("Require Special Characters in Password", value=True)
        st.checkbox("Enable Two-Factor Authentication", value=False)
        st.number_input("Maximum Login Attempts", min_value=3, max_value=10, value=5)
        
        st.selectbox("Password Expiry Policy", ["30 Days", "60 Days", "90 Days", "Never"])
        
        if st.button("Save Security Settings"):
            st.success("Security settings saved successfully!")
    
    with tab3:
        st.subheader("Database Settings")
        
        st.text_input("Database Host")
        st.text_input("Database Name")
        st.text_input("Database User")
        st.text_input("Database Password", type="password")
        
        st.number_input("Connection Pool Size", min_value=5, max_value=100, value=20)
        st.checkbox("Enable Database Logging", value=True)
        
        if st.button("Test Connection"):
            with st.spinner("Testing database connection..."):
                st.success("Database connection successful!")
                
        if st.button("Save Database Settings"):
            st.success("Database settings saved successfully!")

def render_admin_activity_logs():
    st.title("Activity Logs")
    st.write("View and analyze system activity logs.")
    
    # Log filter options
    col1, col2, col3 = st.columns(3)
    with col1:
        log_type = st.selectbox("Log Type", ["All", "User Access", "System Events", "Data Changes", "Errors"])
    with col2:
        date_range = st.selectbox("Date Range", ["Today", "Last 7 Days", "Last 30 Days", "Custom Range"])
    with col3:
        severity = st.selectbox("Severity", ["All", "Info", "Warning", "Error", "Critical"])
    
    # Custom date range if selected
    if date_range == "Custom Range":
        start_date = st.date_input("Start Date")
        end_date = st.date_input("End Date")
    
    # Sample log data for MVP
    logs = [
        {"timestamp": "2025-04-29 11:45:23", "type": "User Access", "user": "admin", "severity": "Info", "message": "Admin logged in successfully"},
        {"timestamp": "2025-04-29 10:32:17", "type": "Data Changes", "user": "jsmith", "severity": "Info", "message": "Updated crop prediction settings"},
        {"timestamp": "2025-04-29 09:15:05", "type": "System Events", "user": "system", "severity": "Info", "message": "Daily backup completed successfully"},
        {"timestamp": "2025-04-28 23:45:12", "type": "Errors", "user": "system", "severity": "Error", "message": "Database connection timed out"},
        {"timestamp": "2025-04-28 22:30:45", "type": "System Events", "user": "system", "severity": "Warning", "message": "High CPU usage detected"},
        {"timestamp": "2025-04-28 15:22:33", "type": "User Access", "user": "mgarcia", "severity": "Info", "message": "User logged out"},
        {"timestamp": "2025-04-28 14:05:17", "type": "User Access", "user": "mgarcia", "severity": "Info", "message": "User logged in"}
    ]
    
    # Apply filters
    filtered_logs = logs
    if log_type != "All":
        filtered_logs = [log for log in filtered_logs if log["type"] == log_type]
    if severity != "All":
        filtered_logs = [log for log in filtered_logs if log["severity"] == severity]
    
    # Display logs
    st.subheader("System Logs")
    st.dataframe(pd.DataFrame(filtered_logs))
    
    # Log actions
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Export Logs"):
            st.success("Logs exported successfully!")
    with col2:
        if st.button("Clear Logs"):
            st.warning("This will permanently delete all logs. Are you sure?")
            if st.button("Yes, Clear All Logs"):
                st.success("All logs cleared successfully!")
    
    # Log statistics
    st.subheader("Log Statistics")
    
    # Sample data for visualization
    log_stats = pd.DataFrame({
        'Date': pd.date_range(start='2025-04-23', periods=7, freq='D').strftime('%Y-%m-%d'),
        'Info': [45, 52, 38, 41, 47, 53, 59],
        'Warning': [5, 3, 7, 2, 4, 1, 6],
        'Error': [1, 0, 2, 1, 0, 1, 2],
        'Critical': [0, 0, 0, 0, 1, 0, 0]
    })
    
    import plotly.express as px
    
    # Create stacked bar chart
    fig = px.bar(log_stats, x='Date', y=['Info', 'Warning', 'Error', 'Critical'],
                title='System Log Events by Day', barmode='stack')
    st.plotly_chart(fig, use_container_width=True)
    
    # Display statistics summary
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Logs", len(logs))
    with col2:
        st.metric("Errors Today", sum(1 for log in logs if log["severity"] in ["Error", "Critical"] and "2025-04-29" in log["timestamp"]))
    with col3:
        st.metric("Active Users", 3)
    with col4:
        st.metric("System Health", "Good")

def render_admin_database_management():
    st.title("Database Management")
    st.write("Manage and maintain the database.")
    
    # Database management tabs
    tab1, tab2, tab3 = st.tabs(["Database Status", "Backup & Restore", "Query Tool"])
    
    with tab1:
        st.subheader("Database Status")
        
        # Sample database metrics for MVP
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Database Size", "2.3 GB")
            st.metric("Connection Pool", "8/20")
        with col2:
            st.metric("Active Queries", "3")
            st.metric("Uptime", "15 days")
        with col3:
            st.metric("Average Query Time", "45ms")
            st.metric("Slow Queries", "2")
        
        # Database tables
        st.subheader("Database Tables")
        
        tables = [
            {"name": "users", "rows": 125, "size": "256KB", "last_update": "2025-04-28"},
            {"name": "crops", "rows": 45, "size": "128KB", "last_update": "2025-04-25"},
            {"name": "land_records", "rows": 89, "size": "512KB", "last_update": "2025-04-29"},
            {"name": "predictions", "rows": 1256, "size": "1.5MB", "last_update": "2025-04-29"},
            {"name": "weather_data", "rows": 3650, "size": "4.2MB", "last_update": "2025-04-29"},
            {"name": "stakeholders", "rows": 76, "size": "320KB", "last_update": "2025-04-27"}
        ]
        
        st.dataframe(pd.DataFrame(tables))
        
        # Database maintenance
        st.subheader("Maintenance")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Optimize Database"):
                with st.spinner("Optimizing database..."):
                    st.success("Database optimization completed successfully!")
        with col2:
            if st.button("Repair Tables"):
                with st.spinner("Repairing tables..."):
                    st.success("Table repair completed successfully!")
    
    with tab2:
        st.subheader("Backup & Restore")
        
        # Backup section
        st.write("Create a backup of the database")
        
        col1, col2 = st.columns(2)
        with col1:
            backup_type = st.selectbox("Backup Type", ["Full Backup", "Differential Backup", "Transaction Log Backup"])
        with col2:
            compression = st.selectbox("Compression Level", ["None", "Low", "Medium", "High"])
        
        backup_location = st.text_input("Backup Location", "/backup/")
        
        if st.button("Create Backup Now"):
            with st.spinner("Creating backup..."):
                st.success("Backup created successfully!")
        
        # Scheduled backups
        st.subheader("Scheduled Backups")
        
        st.checkbox("Enable Scheduled Backups", value=True)
        st.selectbox("Backup Frequency", ["Daily", "Weekly", "Monthly"])
        st.time_input("Backup Time", value=datetime.time(1, 0))
        
        if st.button("Save Backup Schedule"):
            st.success("Backup schedule saved successfully!")
        
        # Restore section
        st.subheader("Restore Database")
        
        st.file_uploader("Upload Backup File", type=["bak", "sql", "dump"])
        
        if st.button("Restore from Backup"):
            st.warning("Restoring will overwrite the current database. Are you sure?")
            if st.button("Yes, Restore Database"):
                with st.spinner("Restoring database..."):
                    st.success("Database restored successfully!")
    
    with tab3:
        st.subheader("SQL Query Tool")
        
        st.code("SELECT * FROM table_name WHERE condition;", language="sql")
        
        sql_query = st.text_area("Enter SQL Query", height=200)
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Execute Query"):
                if sql_query:
                    with st.spinner("Executing query..."):
                        st.success("Query executed successfully!")
                        st.dataframe(pd.DataFrame({
                            "id": [1, 2, 3],
                            "name": ["Sample 1", "Sample 2", "Sample 3"],
                            "value": [100, 250, 375]
                        }))
                else:
                    st.error("Please enter a SQL query to execute.")
        with col2:
            if st.button("Save Query"):
                if sql_query:
                    st.success("Query saved successfully!")
                else:
                    st.error("Please enter a SQL query to save.")
        
        # Query history
        st.subheader("Query History")
        
        query_history = [
            {"timestamp": "2025-04-29 10:45:23", "query": "SELECT * FROM users WHERE role = 'Farmer'", "execution_time": "32ms"},
            {"timestamp": "2025-04-28 15:30:12", "query": "UPDATE crops SET yield_factor = 1.2 WHERE crop_type = 'Rice'", "execution_time": "45ms"},
            {"timestamp": "2025-04-27 09:22:45", "query": "SELECT AVG(predicted_yield) FROM predictions GROUP BY crop_type", "execution_time": "78ms"}
        ]
        
        st.dataframe(pd.DataFrame(query_history))

# Main app layout
def main():
    # If not authenticated, show login screen
    if not st.session_state.authenticated:
        col_logo, col_text = st.columns([1, 2])
        with col_logo:
            st.image("assets/logo.jpeg", width=150)
        with col_text:
            st.title("Welcome to ASCASPAI")
            st.subheader("Agricultural Intelligence Platform")
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.write("""
            A comprehensive platform connecting all agriculture stakeholders, 
            providing access to verified information, predictions, and AI-powered 
            harvest insights.
            """)
            
            st.markdown("### Features")
            st.markdown("""
            - AI-powered crop yield prediction
            - Land management and analysis
            - Stakeholder connectivity
            - Weather integration
            - Market insights
            """)
        
        with col2:
            st.subheader("Login")
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            role = st.selectbox("Role", [
                "Land Owner/Farmer", 
                "Land Registry Official", 
                "Environmental Authority", 
                "Agriculture Department", 
                "Materials Manufacturer",
                "Transport Supplier", 
                "Economic Center Manager", 
                "Bank/Financial Institution", 
                "Storage Facility Provider",
                "Value Addition Facility", 
                "Exporter", 
                "Super Admin"
            ])
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("Login", use_container_width=True):
                    if login(username, password, role):
                        st.rerun()
                    else:
                        st.error("Invalid credentials")
            with col2:
                if st.button("View Documentation", use_container_width=True):
                    st.session_state.show_pre_login_docs = True
                    st.rerun()
            
        # Show documentation without login if requested
        if st.session_state.get("show_pre_login_docs", False):
            st.markdown("---")
            st.subheader("ASCASPAI Documentation")
            st.info("You can explore the documentation without logging in. Click 'Return to Login' when you're ready to access the system.")
            
            if st.button("Return to Login"):
                st.session_state.show_pre_login_docs = False
                st.rerun()
            
            # Show documentation viewer
            pages.documentation.app()
    
    else:
        # Check if a navigation target has been set by a dashboard button
        if "nav_target" in st.session_state:
            # Set the initial state for the radio button
            # This needs to happen before sidebar_nav() is called
            st.session_state["Navigation"] = st.session_state["nav_target"]
            # Clear the target after setting it to avoid loops
            target = st.session_state["nav_target"]
            del st.session_state["nav_target"]
            
        # Render the selected page based on navigation
        nav_option = sidebar_nav()
        
        # Check if using admin panel
        if st.session_state.user_role == "Super Admin" and "admin_option" in st.session_state:
            admin_option = st.session_state.admin_option
            if admin_option == "User Management":
                render_admin_user_management()
            elif admin_option == "System Settings":
                render_admin_system_settings()
            elif admin_option == "Activity Logs":
                render_admin_activity_logs()
            elif admin_option == "Database Management":
                render_admin_database_management()
        # Otherwise render regular navigation
        elif nav_option == "Home":
            render_home()
        elif nav_option == "Crop Yield Prediction":
            render_prediction_page()
        elif nav_option == "Data Analysis":
            render_data_analysis()
        elif nav_option == "Drone Imagery Analysis":
            try:
                pages.drone_analysis.app()
            except (AttributeError, NameError, ImportError):
                st.title("Drone Imagery Analysis")
                st.warning("Drone imagery analysis is currently unavailable due to missing dependencies. Please try again later or contact the administrator.")
                st.info("The drone imagery analysis feature requires TensorFlow and OpenCV libraries for advanced image processing capabilities.")
        elif nav_option == "Land Management":
            render_land_management()
        elif nav_option == "Knowledge Sharing":
            render_knowledge_sharing()
        elif nav_option == "Weather Integration":
            render_weather_integration()
        elif nav_option == "Supply Chain Optimization":
            render_supply_chain()
        elif nav_option == "Blockchain Traceability":
            pages.blockchain_traceability.app()
        elif nav_option == "Marketplace":
            pages.marketplace.app()
        elif nav_option == "Financial Tools":
            pages.financial_tools.app()
        elif nav_option == "Advanced Analytics":
            pages.advanced_analytics.app()
        elif nav_option == "Stakeholder Management":
            render_stakeholder_management()
        elif nav_option == "Reports":
            render_reports()
        elif nav_option == "Documentation":
            pages.documentation.app()
        elif nav_option == "Settings":
            render_settings()

# Page rendering functions
def render_home():
    st.title("ASCASPAI Dashboard")
    
    # Brief overview section
    st.markdown("### Platform Overview")
    st.write("""
    ASCASPAI is a comprehensive agricultural intelligence platform that connects stakeholders 
    across the agricultural value chain, providing access to verified information, predictions, 
    and AI-powered harvest insights.
    """)
    
    # Role-specific dashboard content
    user_role = st.session_state.user_role
    
    if user_role == "Land Owner/Farmer":
        render_farmer_dashboard()
    elif user_role == "Land Registry Official":
        render_land_registry_dashboard()
    elif user_role == "Environmental Authority":
        render_environmental_dashboard()
    elif user_role == "Agriculture Department":
        render_agriculture_dept_dashboard()
    elif user_role == "Materials Manufacturer":
        render_manufacturer_dashboard()
    elif user_role == "Transport Supplier":
        render_transport_dashboard()
    elif user_role == "Economic Center Manager":
        render_economic_center_dashboard()
    elif user_role == "Bank/Financial Institution":
        render_financial_dashboard()
    elif user_role == "Storage Facility Provider":
        render_storage_dashboard()
    elif user_role == "Value Addition Facility":
        render_value_addition_dashboard()
    elif user_role == "Exporter":
        render_exporter_dashboard()
    elif user_role == "Super Admin":
        render_admin_dashboard()
    else:
        render_default_dashboard()

# Role-specific dashboard renderers
def render_farmer_dashboard():
    """Dashboard for Land Owner/Farmer role"""
    st.subheader("Farmer Dashboard")
    st.write("Welcome to your personalized dashboard for land management and crop optimization.")
    
    # Key metrics and quick actions
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.info("### Crop Prediction")
        if st.button("Start New Prediction", key="farmer_pred"):
            # Instead of directly modifying the session state that has a widget,
            # we'll create a separate navigation target variable
            st.session_state["nav_target"] = "Crop Yield Prediction"
            st.rerun()
        if st.button("Advanced Analytics", key="farmer_analytics"):
            st.session_state["nav_target"] = "Advanced Analytics"
            st.rerun()
        if st.button("Knowledge Sharing", key="farmer_knowledge"):
            st.session_state["nav_target"] = "Knowledge Sharing"
            st.rerun()
    
    with col2:
        st.info("### Land Management")
        if st.button("Manage Your Land", key="farmer_land"):
            st.session_state["nav_target"] = "Land Management"
            st.rerun()
        if st.button("Financial Tools", key="farmer_financial"):
            st.session_state["nav_target"] = "Financial Tools"
            st.rerun()
    
    with col3:
        st.info("### Market & Supply Chain")
        if st.button("Digital Marketplace", key="farmer_market"):
            st.session_state["nav_target"] = "Marketplace"
            st.rerun()
        if st.button("Supply Chain", key="farmer_supply"):
            st.session_state["nav_target"] = "Supply Chain Optimization"
            st.rerun()
        if st.button("Blockchain Tracing", key="farmer_blockchain"):
            st.session_state["nav_target"] = "Blockchain Traceability"
            st.rerun()
    
    # Farmer-specific metrics
    st.markdown("### Your Farm Statistics")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Land Area", "15.7 hectares")
    with col2:
        st.metric("Active Crops", "3")
    with col3:
        st.metric("Avg Yield (Last Season)", "8.2 tons/ha")
    with col4:
        st.metric("Soil Health Index", "78/100")
    
    # Recent predictions or activities
    st.markdown("### Recent Activity")
    if st.session_state.prediction_results is not None:
        st.success("Recent prediction available!")
        st.dataframe(st.session_state.prediction_results)
    else:
        st.info("No recent predictions available. Create a new prediction to get started.")
    
    # Weather information specific to farmer's location
    st.markdown("### Weather Forecast for Your Farm")
    try:
        weather_data = get_weather_data("farmer_location")
        if weather_data:
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Temperature", f"{weather_data.get('temperature', 'N/A')}°C")
            with col2:
                st.metric("Humidity", f"{weather_data.get('humidity', 'N/A')}%")
            with col3:
                st.metric("Rainfall", f"{weather_data.get('rainfall', 'N/A')} mm")
                
            # Farmer-specific weather recommendations
            precipitation = weather_data.get('rainfall', 0)
            if precipitation > 10:
                st.warning("Heavy rain expected. Consider postponing any fertilizer application.")
            elif precipitation < 2 and weather_data.get('temperature', 20) > 30:
                st.warning("Hot and dry conditions expected. Increase irrigation if possible.")
        else:
            st.warning("Weather data currently unavailable.")
    except Exception as e:
        st.warning(f"Could not load weather data: {str(e)}")

def render_land_registry_dashboard():
    """Dashboard for Land Registry Official role"""
    st.subheader("Land Registry Dashboard")
    st.write("Welcome to the land registry management dashboard.")
    
    # Key metrics and quick actions
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.info("### Land Records")
        if st.button("View Land Records", key="registry_records"):
            st.session_state["nav_target"] = "Land Management"
            st.rerun()
    
    with col2:
        st.info("### Pending Applications")
        st.metric("Pending Approvals", "12")
        if st.button("Process Applications", key="registry_approve"):
            st.session_state["nav_target"] = "Land Management"
            st.rerun()
    
    with col3:
        st.info("### Land Reports")
        if st.button("Generate Reports", key="registry_reports"):
            st.session_state["nav_target"] = "Reports"
            st.rerun()
    
    # Land registry specific metrics
    st.markdown("### Registry Statistics")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Registered Parcels", "1,257")
    with col2:
        st.metric("Registrations This Month", "23")
    with col3:
        st.metric("Pending Transfers", "8")
    
    # Recent activities
    st.markdown("### Recent Registry Activity")
    
    # Sample data for registry activities
    registry_activities = [
        {"date": "2025-04-28", "activity": "Land Parcel Registration", "location": "Northern District", "status": "Completed"},
        {"date": "2025-04-27", "activity": "Ownership Transfer", "location": "Western Zone", "status": "Pending Approval"},
        {"date": "2025-04-25", "activity": "Boundary Dispute Resolution", "location": "Eastern District", "status": "In Progress"},
        {"date": "2025-04-24", "activity": "Land Use Change Request", "location": "Southern Zone", "status": "Approved"}
    ]
    
    st.dataframe(pd.DataFrame(registry_activities))

def render_environmental_dashboard():
    """Dashboard for Environmental Authority role"""
    st.subheader("Environmental Monitoring Dashboard")
    st.write("Welcome to the environmental monitoring and compliance dashboard.")
    
    # Key metrics and quick actions
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.info("### Land Analysis")
        if st.button("Analyze Land Use", key="env_analysis"):
            st.session_state["nav_target"] = "Data Analysis"
            st.rerun()
    
    with col2:
        st.info("### Compliance Monitoring")
        if st.button("Check Compliance", key="env_compliance"):
            st.session_state["nav_target"] = "Land Management"
            st.rerun()
    
    with col3:
        st.info("### Environmental Reports")
        if st.button("Generate Reports", key="env_reports"):
            st.session_state["nav_target"] = "Reports"
            st.rerun()
    
    # Environmental metrics
    st.markdown("### Environmental Indicators")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Protected Land Area", "24,583 hectares")
    with col2:
        st.metric("Water Quality Index", "82/100")
    with col3:
        st.metric("Air Quality Index", "Good")
    with col4:
        st.metric("Compliance Rate", "87%")
    
    # Environmental alerts
    st.markdown("### Environmental Alerts")
    
    # Sample environmental alerts
    env_alerts = [
        {"date": "2025-04-28", "type": "Water Quality", "location": "Northern Watershed", "severity": "Medium", "status": "Being Investigated"},
        {"date": "2025-04-26", "type": "Land Clearing", "location": "Protected Forest Zone B", "severity": "High", "status": "Enforcement Action"},
        {"date": "2025-04-25", "type": "Pesticide Use", "location": "Agricultural Zone 3", "severity": "Low", "status": "Advisory Issued"},
        {"date": "2025-04-22", "type": "Soil Erosion", "location": "Southern Highlands", "severity": "Medium", "status": "Monitoring"}
    ]
    
    st.dataframe(pd.DataFrame(env_alerts))

def render_agriculture_dept_dashboard():
    """Dashboard for Agriculture Department role"""
    st.subheader("Agriculture Department Dashboard")
    st.write("Welcome to the agricultural monitoring and advisory dashboard.")
    
    # Key metrics and quick actions
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.info("### Crop Analysis")
        if st.button("Analyze Crop Data", key="ag_analysis"):
            st.session_state["nav_target"] = "Data Analysis"
            st.rerun()
    
    with col2:
        st.info("### Land Monitoring")
        if st.button("Monitor Agricultural Land", key="ag_land"):
            st.session_state["nav_target"] = "Land Management"
            st.rerun()
    
    with col3:
        st.info("### Agricultural Reports")
        if st.button("Generate Reports", key="ag_reports"):
            st.session_state["nav_target"] = "Reports"
            st.rerun()
    
    # Agriculture department metrics
    st.markdown("### Regional Agricultural Statistics")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Farmland", "52,847 hectares")
    with col2:
        st.metric("Active Crops", "15 varieties")
    with col3:
        st.metric("Average Yield", "7.8 tons/ha")
    with col4:
        st.metric("Agricultural GDP Contribution", "24.5%")
    
    # Crop predictions
    st.markdown("### Regional Crop Yield Forecasts")
    
    # Sample crop forecasts
    crop_forecasts = [
        {"crop": "Rice", "region": "Northern Plains", "forecast_yield": "8.2 tons/ha", "change": "+3.2%"},
        {"crop": "Wheat", "region": "Eastern Highlands", "forecast_yield": "6.5 tons/ha", "change": "+1.8%"},
        {"crop": "Corn", "region": "Western Valleys", "forecast_yield": "7.9 tons/ha", "change": "+0.5%"},
        {"crop": "Cotton", "region": "Southern Drylands", "forecast_yield": "2.2 tons/ha", "change": "-1.2%"}
    ]
    
    st.dataframe(pd.DataFrame(crop_forecasts))
    
    # Weather anomaly map
    st.markdown("### Weather Anomalies")
    st.write("Map showing areas with significant weather deviations from historical patterns")
    
    # This would show a map in a real implementation
    st.info("Weather anomaly map would be displayed here")

def render_manufacturer_dashboard():
    """Dashboard for Materials Manufacturer role"""
    st.subheader("Materials Manufacturer Dashboard")
    st.write("Welcome to your manufacturing and supply chain management dashboard.")
    
    # Key metrics and quick actions
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.info("### Market Analysis")
        if st.button("View Market Trends", key="mfr_analysis"):
            st.session_state["nav_target"] = "Data Analysis"
            st.rerun()
    
    with col2:
        st.info("### Supply Chain")
        if st.button("Manage Supply Chain", key="mfr_supply"):
            st.session_state["nav_target"] = "Supply Chain Optimization"
            st.rerun()
    
    with col3:
        st.info("### Product Reports")
        if st.button("Product Performance", key="mfr_reports"):
            st.session_state["nav_target"] = "Reports"
            st.rerun()
    
    # Manufacturing metrics
    st.markdown("### Manufacturing Metrics")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Production Volume", "12,540 units")
    with col2:
        st.metric("Capacity Utilization", "78%")
    with col3:
        st.metric("Product Lines", "8")
    with col4:
        st.metric("Market Share", "23.5%")
    
    # Supply demand forecasts
    st.markdown("### Product Demand Forecast")
    
    # Sample product forecasts
    product_forecasts = [
        {"product": "Fertilizer Type A", "region": "Northern Zone", "demand_forecast": "1,250 tons", "change": "+5.2%"},
        {"product": "Pesticide B-12", "region": "Western Region", "demand_forecast": "850 kg", "change": "+2.3%"},
        {"product": "Crop Support Structures", "region": "Southern Zone", "demand_forecast": "3,200 units", "change": "+12.8%"},
        {"product": "Irrigation Equipment", "region": "Eastern Region", "demand_forecast": "545 units", "change": "-3.5%"}
    ]
    
    st.dataframe(pd.DataFrame(product_forecasts))

def render_transport_dashboard():
    """Dashboard for Transport Supplier role"""
    st.subheader("Transport Supplier Dashboard")
    st.write("Welcome to your logistics and transportation management dashboard.")
    
    # Key metrics and quick actions
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.info("### Route Planning")
        if st.button("Plan Routes", key="transport_routes"):
            st.session_state["nav_target"] = "Supply Chain Optimization"
            st.rerun()
    
    with col2:
        st.info("### Shipment Tracking")
        if st.button("Track Shipments", key="transport_track"):
            st.session_state["nav_target"] = "Supply Chain Optimization"
            st.rerun()
    
    with col3:
        st.info("### Transport Reports")
        if st.button("Performance Reports", key="transport_reports"):
            st.session_state["nav_target"] = "Reports"
            st.rerun()
    
    # Transport metrics
    st.markdown("### Transport Operations")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Active Shipments", "24")
    with col2:
        st.metric("Fleet Utilization", "82%")
    with col3:
        st.metric("Average Delivery Time", "3.2 days")
    with col4:
        st.metric("On-time Delivery Rate", "91%")
    
    # Current shipments
    st.markdown("### Current Shipments")
    
    # Sample shipment data
    shipments = [
        {"shipment_id": "SH-2345", "contents": "Rice", "origin": "Northern Zone", "destination": "Central Market", "status": "In Transit", "eta": "2025-04-30"},
        {"shipment_id": "SH-2344", "contents": "Fertilizer", "origin": "Eastern Port", "destination": "Western Distribution Center", "status": "Loading", "eta": "2025-05-02"},
        {"shipment_id": "SH-2343", "contents": "Wheat", "origin": "Southern Farms", "destination": "Northern Processing Center", "status": "Delivered", "eta": "2025-04-28"},
        {"shipment_id": "SH-2342", "contents": "Equipment", "origin": "Central Manufacturing", "destination": "Eastern Agricultural Zone", "status": "Pending", "eta": "2025-05-03"}
    ]
    
    st.dataframe(pd.DataFrame(shipments))
    
    # Route optimization map
    st.markdown("### Optimal Routes Map")
    st.write("Map showing optimized transportation routes based on real-time conditions")
    
    # This would show a map in a real implementation
    st.info("Route optimization map would be displayed here")

def render_economic_center_dashboard():
    """Dashboard for Economic Center Manager role"""
    st.subheader("Economic Center Dashboard")
    st.write("Welcome to the economic center management and market monitoring dashboard.")
    
    # Key metrics and quick actions
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.info("### Market Analysis")
        if st.button("Analyze Market Trends", key="econ_market"):
            st.session_state["nav_target"] = "Data Analysis"
            st.rerun()
        if st.button("Supply Chain Analysis", key="econ_supply"):
            st.session_state["nav_target"] = "Supply Chain Optimization"
            st.rerun()
    
    with col2:
        st.info("### Stakeholder Management")
        if st.button("Manage Stakeholders", key="econ_stakeholders"):
            st.session_state["nav_target"] = "Stakeholder Management"
            st.rerun()
    
    with col3:
        st.info("### Economic Reports")
        if st.button("Generate Reports", key="econ_reports"):
            st.session_state["nav_target"] = "Reports"
            st.rerun()
    
    # Economic center metrics
    st.markdown("### Market Metrics")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Daily Transactions", "458")
    with col2:
        st.metric("Total Trade Volume", "₹36.5 lakhs")
    with col3:
        st.metric("Active Traders", "78")
    with col4:
        st.metric("Price Stability Index", "86/100")
    
    # Market prices
    st.markdown("### Current Market Prices")
    
    # Sample market data
    market_prices = [
        {"crop": "Rice", "variety": "Basmati", "price": "₹42.50/kg", "change": "+₹0.80"},
        {"crop": "Wheat", "variety": "Common", "price": "₹27.25/kg", "change": "-₹0.35"},
        {"crop": "Corn", "variety": "Yellow", "price": "₹23.75/kg", "change": "+₹1.20"},
        {"crop": "Potatoes", "variety": "Red", "price": "₹18.50/kg", "change": "-₹0.75"}
    ]
    
    st.dataframe(pd.DataFrame(market_prices))
    
    # Price trends chart
    st.markdown("### Price Trends (Last 30 Days)")
    
    # This would show a chart in a real implementation
    st.info("Price trends chart would be displayed here")

def render_financial_dashboard():
    """Dashboard for Bank/Financial Institution role"""
    st.subheader("Financial Institution Dashboard")
    st.write("Welcome to the agricultural finance and risk assessment dashboard.")
    
    # Key metrics and quick actions
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.info("### Financial Services")
        if st.button("Financial Tools", key="fin_tools"):
            st.session_state["nav_target"] = "Financial Tools"
            st.rerun()
        if st.button("Loan Management", key="fin_loans"):
            st.session_state["nav_target"] = "Financial Tools"
            st.rerun()
    
    with col2:
        st.info("### Market & Analytics")
        if st.button("Market Analysis", key="fin_market"):
            st.session_state["nav_target"] = "Marketplace"
            st.rerun()
        if st.button("Advanced Analytics", key="fin_analytics"):
            st.session_state["nav_target"] = "Advanced Analytics"
            st.rerun()
    
    with col3:
        st.info("### Supply Chain & Risk")
        if st.button("Blockchain Verification", key="fin_blockchain"):
            st.session_state["nav_target"] = "Blockchain Traceability"
            st.rerun()
        if st.button("Risk Assessment", key="fin_risk"):
            st.session_state["nav_target"] = "Data Analysis"
            st.rerun()
    
    # Financial metrics
    st.markdown("### Financial Overview")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Active Agricultural Loans", "1,245")
    with col2:
        st.metric("Total Portfolio Value", "₹24.5 Cr")
    with col3:
        st.metric("Average Loan Size", "₹3.2 lakhs")
    with col4:
        st.metric("Default Rate", "3.8%")
    
    # Loan portfolio
    st.markdown("### Loan Portfolio by Crop Type")
    
    # Sample portfolio data
    loan_portfolio = [
        {"crop_type": "Rice", "portfolio_value": "₹8.2 Cr", "active_loans": "487", "risk_score": "Low"},
        {"crop_type": "Wheat", "portfolio_value": "₹6.5 Cr", "active_loans": "352", "risk_score": "Low"},
        {"crop_type": "Vegetables", "portfolio_value": "₹4.8 Cr", "active_loans": "236", "risk_score": "Medium"},
        {"crop_type": "Cotton", "portfolio_value": "₹3.2 Cr", "active_loans": "124", "risk_score": "High"}
    ]
    
    st.dataframe(pd.DataFrame(loan_portfolio))
    
    # Risk assessment map
    st.markdown("### Agricultural Risk Map")
    st.write("Map showing regions by crop failure risk based on weather and agricultural data")
    
    # This would show a map in a real implementation
    st.info("Risk assessment map would be displayed here")

def render_storage_dashboard():
    """Dashboard for Storage Facility Provider role"""
    st.subheader("Storage Facility Dashboard")
    st.write("Welcome to your storage facility management dashboard.")
    
    # Key metrics and quick actions
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.info("### Inventory & Supply Chain")
        if st.button("Manage Inventory", key="storage_inventory"):
            st.session_state["nav_target"] = "Supply Chain Optimization"
            st.rerun()
        if st.button("Blockchain Tracing", key="storage_blockchain"):
            st.session_state["nav_target"] = "Blockchain Traceability"
            st.rerun()
    
    with col2:
        st.info("### Market & Finance")
        if st.button("Marketplace", key="storage_market"):
            st.session_state["nav_target"] = "Marketplace"
            st.rerun()
        if st.button("Financial Tools", key="storage_finance"):
            st.session_state["nav_target"] = "Financial Tools"
            st.rerun()
    
    with col3:
        st.info("### Analytics & Planning")
        if st.button("Advanced Analytics", key="storage_analytics"):
            st.session_state["nav_target"] = "Advanced Analytics"
            st.rerun()
        if st.button("Capacity Planning", key="storage_capacity"):
            st.session_state["nav_target"] = "Data Analysis"
            st.rerun()
    
    # Storage metrics
    st.markdown("### Storage Operations")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Capacity", "25,000 tons")
    with col2:
        st.metric("Current Utilization", "72%")
    with col3:
        st.metric("Average Storage Time", "45 days")
    with col4:
        st.metric("Quality Preservation Rate", "97.5%")
    
    # Current inventory
    st.markdown("### Current Inventory")
    
    # Sample inventory data
    inventory = [
        {"crop": "Rice", "variety": "Basmati", "quantity": "4,250 tons", "arrival_date": "2025-03-15", "condition": "Excellent"},
        {"crop": "Wheat", "variety": "Common", "quantity": "3,850 tons", "arrival_date": "2025-04-02", "condition": "Good"},
        {"crop": "Corn", "variety": "Yellow", "quantity": "2,750 tons", "arrival_date": "2025-03-28", "condition": "Excellent"},
        {"crop": "Potatoes", "variety": "Red", "quantity": "1,850 tons", "arrival_date": "2025-04-10", "condition": "Fair"}
    ]
    
    st.dataframe(pd.DataFrame(inventory))
    
    # Storage conditions
    st.markdown("### Storage Conditions Monitoring")
    
    # Sample conditions data
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Temperature", "18.5°C")
    with col2:
        st.metric("Humidity", "45%")
    with col3:
        st.metric("Air Quality", "Good")

def render_value_addition_dashboard():
    """Dashboard for Value Addition Facility role"""
    st.subheader("Value Addition Facility Dashboard")
    st.write("Welcome to your processing and value addition management dashboard.")
    
    # Key metrics and quick actions
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.info("### Production Planning")
        if st.button("Plan Production", key="value_production"):
            st.session_state["nav_target"] = "Data Analysis"
            st.rerun()
    
    with col2:
        st.info("### Quality Control")
        if st.button("Quality Control Dashboard", key="value_quality"):
            st.session_state["nav_target"] = "Supply Chain Optimization"
            st.rerun()
    
    with col3:
        st.info("### Production Reports")
        if st.button("Performance Reports", key="value_reports"):
            st.session_state["nav_target"] = "Reports"
            st.rerun()
    
    # Processing metrics
    st.markdown("### Processing Operations")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Processing Capacity", "85 tons/day")
    with col2:
        st.metric("Current Throughput", "68 tons/day")
    with col3:
        st.metric("Product Lines", "12")
    with col4:
        st.metric("Quality Rating", "A+")
    
    # Production schedule
    st.markdown("### Production Schedule")
    
    # Sample production data
    production = [
        {"product": "Milled Rice", "raw_material": "Paddy", "quantity": "25 tons", "status": "In Progress", "completion": "2025-04-30"},
        {"product": "Wheat Flour", "raw_material": "Wheat", "quantity": "18 tons", "status": "Pending", "completion": "2025-05-02"},
        {"product": "Corn Flour", "raw_material": "Corn", "quantity": "12 tons", "status": "Completed", "completion": "2025-04-28"},
        {"product": "Potato Chips", "raw_material": "Potatoes", "quantity": "8 tons", "status": "In Progress", "completion": "2025-05-01"}
    ]
    
    st.dataframe(pd.DataFrame(production))
    
    # Quality metrics
    st.markdown("### Quality Metrics")
    
    # This would show quality charts in a real implementation
    st.info("Quality metrics charts would be displayed here")

def render_exporter_dashboard():
    """Dashboard for Exporter role"""
    st.subheader("Exporter Dashboard")
    st.write("Welcome to your export operations and international trade dashboard.")
    
    # Key metrics and quick actions
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.info("### Market Analysis")
        if st.button("International Market Trends", key="export_market"):
            st.session_state["nav_target"] = "Data Analysis"
            st.rerun()
    
    with col2:
        st.info("### Shipment Tracking")
        if st.button("Track Shipments", key="export_shipments"):
            st.session_state["nav_target"] = "Supply Chain Optimization"
            st.rerun()
    
    with col3:
        st.info("### Export Reports")
        if st.button("Performance Reports", key="export_reports"):
            st.session_state["nav_target"] = "Reports"
            st.rerun()
    
    # Export metrics
    st.markdown("### Export Operations")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Active Export Orders", "28")
    with col2:
        st.metric("Monthly Export Volume", "1,250 tons")
    with col3:
        st.metric("Export Markets", "15 countries")
    with col4:
        st.metric("Average Order Value", "$45,500")
    
    # Export orders
    st.markdown("### Current Export Orders")
    
    # Sample export data
    exports = [
        {"order_id": "EX-4567", "product": "Premium Rice", "quantity": "250 tons", "destination": "Middle East", "status": "Processing", "delivery": "2025-05-15"},
        {"order_id": "EX-4566", "product": "Organic Wheat", "quantity": "180 tons", "destination": "Europe", "status": "Documentation", "delivery": "2025-05-20"},
        {"order_id": "EX-4565", "product": "Yellow Corn", "quantity": "320 tons", "destination": "Southeast Asia", "status": "In Transit", "delivery": "2025-05-05"},
        {"order_id": "EX-4564", "product": "Spices", "quantity": "75 tons", "destination": "North America", "status": "Quality Check", "delivery": "2025-05-18"}
    ]
    
    st.dataframe(pd.DataFrame(exports))
    
    # Global market prices
    st.markdown("### Global Market Prices")
    
    # Sample global price data
    global_prices = [
        {"product": "Rice", "local_price": "₹42.50/kg", "global_price": "$0.52/kg", "trend": "↑"},
        {"product": "Wheat", "local_price": "₹27.25/kg", "global_price": "$0.33/kg", "trend": "→"},
        {"product": "Corn", "local_price": "₹23.75/kg", "global_price": "$0.29/kg", "trend": "↑"},
        {"product": "Spices", "local_price": "₹185.00/kg", "global_price": "$2.25/kg", "trend": "↑"}
    ]
    
    st.dataframe(pd.DataFrame(global_prices))

def render_admin_dashboard():
    """Dashboard for Super Admin role"""
    st.subheader("System Administration Dashboard")
    st.write("Welcome to the ASCASPAI system administration dashboard.")
    
    # System status overview
    st.markdown("### System Status")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("System Uptime", "24.5 days")
    with col2:
        st.metric("Active Users", "87")
    with col3:
        st.metric("CPU Usage", "23%")
    with col4:
        st.metric("Memory Usage", "42%")
    
    # Admin panel navigation cards
    st.markdown("### Administration Panels")
    col1, col2 = st.columns(2)
    
    with col1:
        st.info("### User Management")
        st.write("Manage system users, roles, and permissions")
        if st.button("Open User Management", key="admin_users"):
            st.session_state["admin_option"] = "User Management"
            st.rerun()
    
    with col2:
        st.info("### System Settings")
        st.write("Configure global system settings and preferences")
        if st.button("Open System Settings", key="admin_settings"):
            st.session_state["admin_option"] = "System Settings"
            st.rerun()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.info("### Activity Logs")
        st.write("Monitor system activity and security logs")
        if st.button("Open Activity Logs", key="admin_logs"):
            st.session_state["admin_option"] = "Activity Logs"
            st.rerun()
    
    with col2:
        st.info("### Database Management")
        st.write("Manage system database, backups, and performance")
        if st.button("Open Database Management", key="admin_db"):
            st.session_state["admin_option"] = "Database Management"
            st.rerun()
    
    # Recent system alerts
    st.markdown("### System Alerts")
    
    # Sample system alerts
    alerts = [
        {"timestamp": "2025-04-29 10:45:23", "type": "Security", "message": "Failed login attempts for user 'jsmith'", "severity": "Medium"},
        {"timestamp": "2025-04-29 08:32:17", "type": "Performance", "message": "Database query taking longer than expected", "severity": "Low"},
        {"timestamp": "2025-04-28 23:15:05", "type": "System", "message": "Automated backup completed successfully", "severity": "Info"}
    ]
    
    for alert in alerts:
        if alert["severity"] == "High":
            st.error(f"**{alert['type']} Alert ({alert['timestamp']}):** {alert['message']}")
        elif alert["severity"] == "Medium":
            st.warning(f"**{alert['type']} Alert ({alert['timestamp']}):** {alert['message']}")
        elif alert["severity"] == "Low":
            st.info(f"**{alert['type']} Alert ({alert['timestamp']}):** {alert['message']}")
        else:
            st.success(f"**{alert['type']} Alert ({alert['timestamp']}):** {alert['message']}")

def render_default_dashboard():
    """Default dashboard for any other role"""
    # Key metrics and quick actions
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.info("### Quick Prediction")
        if st.button("Start New Prediction"):
            st.session_state["nav_target"] = "Crop Yield Prediction"
            st.rerun()
    
    with col2:
        st.info("### Data Upload")
        if st.button("Upload Farm Data"):
            st.session_state["nav_target"] = "Data Analysis"
            st.rerun()
    
    with col3:
        st.info("### View Reports")
        if st.button("View Latest Reports"):
            st.session_state["nav_target"] = "Reports"
            st.rerun()
    
    # Recent predictions or activities
    st.markdown("### Recent Activity")
    if st.session_state.prediction_results is not None:
        st.success("Recent prediction available!")
        st.dataframe(st.session_state.prediction_results)
    else:
        st.info("No recent predictions available. Create a new prediction to get started.")
    
    # Weather information
    st.markdown("### Current Weather Conditions")
    try:
        weather_data = get_weather_data("default_location")
        if weather_data:
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Temperature", f"{weather_data.get('temperature', 'N/A')}°C")
            with col2:
                st.metric("Humidity", f"{weather_data.get('humidity', 'N/A')}%")
            with col3:
                st.metric("Rainfall", f"{weather_data.get('rainfall', 'N/A')} mm")
        else:
            st.warning("Weather data currently unavailable.")
    except Exception as e:
        st.warning(f"Could not load weather data: {str(e)}")

def render_prediction_page():
    # Check permission for this page
    if not has_permission("crop_prediction"):
        st.error("You don't have permission to access this page. Please contact the administrator.")
        return
        
    st.title("Crop Yield Prediction")
    st.write("Use our AI-powered prediction model to forecast crop yields based on various parameters.")
    
    # Input form for prediction
    with st.form("prediction_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            crop_type = st.selectbox("Crop Type", ["Rice", "Wheat", "Corn", "Potato", "Tomato", "Cotton"])
            soil_type = st.selectbox("Soil Type", ["Clay", "Silt", "Sandy", "Peaty", "Chalky", "Loamy"])
            area_size = st.number_input("Area Size (hectares)", min_value=0.1, max_value=1000.0, value=1.0)
        
        with col2:
            nitrogen = st.slider("Nitrogen (kg/ha)", 0, 200, 100)
            phosphorus = st.slider("Phosphorus (kg/ha)", 0, 200, 50)
            potassium = st.slider("Potassium (kg/ha)", 0, 200, 50)
            temperature = st.slider("Average Temperature (°C)", 0.0, 40.0, 25.0)
            rainfall = st.slider("Annual Rainfall (mm)", 0, 3000, 1000)
            
        location = st.text_input("Location (City or Coordinates)")
        
        submitted = st.form_submit_button("Predict Yield")
        
    if submitted:
        with st.spinner("Calculating prediction..."):
            # Prepare input data
            input_data = pd.DataFrame({
                'crop_type': [crop_type],
                'soil_type': [soil_type],
                'area_size': [area_size],
                'nitrogen': [nitrogen],
                'phosphorus': [phosphorus],
                'potassium': [potassium],
                'temperature': [temperature],
                'rainfall': [rainfall],
                'location': [location]
            })
            
            # Get prediction from model
            try:
                prediction_result = predict_yield(input_data)
                
                # Store in session state for reference elsewhere
                st.session_state.prediction_results = prediction_result
                
                # Display results
                st.success("Prediction Completed!")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.metric("Predicted Yield", f"{prediction_result['yield'][0]:.2f} tons/hectare")
                    st.metric("Total Expected Production", f"{prediction_result['yield'][0] * area_size:.2f} tons")
                
                with col2:
                    st.markdown("### Prediction Confidence")
                    st.progress(prediction_result['confidence'][0] / 100)
                    st.write(f"Confidence Score: {prediction_result['confidence'][0]:.1f}%")
                
                # Visualization
                st.subheader("Prediction Visualization")
                fig = plot_prediction_results(prediction_result)
                st.plotly_chart(fig, use_container_width=True)
                
                # Recommendations based on prediction
                st.subheader("Recommendations")
                recommendations = [
                    f"Based on your inputs, we recommend applying {nitrogen * 1.1:.1f} kg/ha of nitrogen for optimal yield.",
                    f"The predicted harvest time is in {prediction_result['days_to_harvest'][0]} days.",
                    f"For this crop type and conditions, water requirement is approximately {prediction_result['water_requirements'][0]} liters per hectare daily."
                ]
                
                for rec in recommendations:
                    st.info(rec)
                
                # Geographic visualization if location is provided
                if location:
                    st.subheader("Geographic Visualization")
                    map_fig = plot_geographic_data(input_data)
                    st.plotly_chart(map_fig, use_container_width=True)
                
            except Exception as e:
                st.error(f"Error in prediction: {str(e)}")

def render_data_analysis():
    # Check permission for this page
    if not has_permission("view_analytics"):
        st.error("You don't have permission to access this page. Please contact the administrator.")
        return
        
    st.title("Data Analysis")
    st.write("Upload and analyze your agricultural data to gain insights.")
    
    # Data upload section
    st.subheader("Upload Data")
    data_file = st.file_uploader("Upload CSV or Excel file", type=["csv", "xlsx"])
    
    if data_file is not None:
        try:
            # Load and display the data
            if data_file.name.endswith('.csv'):
                df = pd.read_csv(data_file)
            else:
                df = pd.read_excel(data_file)
            
            st.success(f"File uploaded successfully! {len(df)} records loaded.")
            
            # Display data preview
            st.subheader("Data Preview")
            st.dataframe(df.head())
            
            # Basic statistics
            st.subheader("Data Statistics")
            st.write(df.describe())
            
            # Data visualization options
            st.subheader("Data Visualization")
            
            viz_type = st.selectbox(
                "Select Visualization Type",
                ["Bar Chart", "Line Chart", "Scatter Plot", "Histogram", "Box Plot", "Heatmap"]
            )
            
            if len(df.columns) > 0:
                # Get numeric columns for visualization
                numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
                
                if viz_type in ["Bar Chart", "Line Chart", "Histogram", "Box Plot"]:
                    col_to_plot = st.selectbox("Select Column to Plot", numeric_cols)
                    
                    if viz_type == "Bar Chart":
                        st.bar_chart(df[col_to_plot])
                    elif viz_type == "Line Chart":
                        st.line_chart(df[col_to_plot])
                    elif viz_type == "Histogram":
                        fig = px.histogram(df, x=col_to_plot)
                        st.plotly_chart(fig)
                    elif viz_type == "Box Plot":
                        fig = px.box(df, y=col_to_plot)
                        st.plotly_chart(fig)
                        
                elif viz_type == "Scatter Plot":
                    col_x = st.selectbox("Select X-Axis Column", numeric_cols, index=0)
                    col_y = st.selectbox("Select Y-Axis Column", numeric_cols, index=min(1, len(numeric_cols)-1))
                    
                    fig = px.scatter(df, x=col_x, y=col_y)
                    st.plotly_chart(fig)
                    
                elif viz_type == "Heatmap":
                    if len(numeric_cols) > 1:
                        corr = df[numeric_cols].corr()
                        fig = px.imshow(corr, text_auto=True)
                        st.plotly_chart(fig)
                    else:
                        st.warning("Need at least 2 numeric columns for a correlation heatmap")
            else:
                st.warning("No columns available for visualization")
            
            # Data processing options
            st.subheader("Data Processing")
            if st.button("Process Data for Prediction"):
                with st.spinner("Processing data..."):
                    processed_data = preprocess_data(df)
                    st.success("Data processed successfully!")
                    st.subheader("Processed Data Preview")
                    st.dataframe(processed_data.head())
                    
                    # Option to save processed data
                    if st.button("Use for Prediction"):
                        st.session_state.processed_data = processed_data
                        st.info("Data ready for prediction. Please go to the Crop Yield Prediction page to continue.")
                        
        except Exception as e:
            st.error(f"Error processing file: {str(e)}")
    else:
        # Option to use sample data
        if st.button("Use Sample Data"):
            sample_data = load_sample_data()
            st.success("Sample data loaded successfully!")
            st.dataframe(sample_data.head())
            st.session_state.processed_data = sample_data

def render_land_management():
    # Check permission for this page
    if not has_permission("land_management"):
        st.error("You don't have permission to access this page. Please contact the administrator.")
        return
        
    st.title("Land Management")
    st.write("Manage and analyze agricultural lands.")
    
    # Tabs for different land management functions
    tab1, tab2, tab3 = st.tabs(["Land Registry", "Land Analysis", "Geographic View"])
    
    with tab1:
        st.subheader("Land Registry")
        
        # Land registration form
        with st.form("land_registration_form"):
            st.write("Register a new land plot")
            
            col1, col2 = st.columns(2)
            
            with col1:
                land_name = st.text_input("Land Name/ID")
                owner_name = st.text_input("Owner Name")
                land_size = st.number_input("Size (hectares)", min_value=0.1, value=1.0)
            
            with col2:
                land_type = st.selectbox("Land Type", ["Agricultural", "Commercial", "Residential", "Mixed Use"])
                current_usage = st.selectbox("Current Usage", ["Cultivated", "Fallow", "Unused", "Other"])
                location = st.text_input("Location (City/Coordinates)")
            
            soil_type = st.selectbox("Soil Type", ["Clay", "Silt", "Sandy", "Peaty", "Chalky", "Loamy"])
            additional_notes = st.text_area("Additional Notes")
            
            submit_land = st.form_submit_button("Register Land")
        
        if submit_land:
            # In a real app, this would save to a database
            st.success(f"Land '{land_name}' registered successfully!")
            
            # Display the registered land info
            st.subheader("Registered Land Details")
            land_data = {
                "Land Name": land_name,
                "Owner": owner_name,
                "Size": f"{land_size} hectares",
                "Type": land_type,
                "Usage": current_usage,
                "Location": location,
                "Soil Type": soil_type,
                "Notes": additional_notes
            }
            
            for key, value in land_data.items():
                st.write(f"**{key}:** {value}")
    
    with tab2:
        st.subheader("Land Analysis")
        
        # Sample lands for the MVP
        sample_lands = [
            {"id": "L001", "name": "North Farm", "size": 15.3, "type": "Agricultural", "owner": "John Smith"},
            {"id": "L002", "name": "East Valley", "size": 8.7, "type": "Agricultural", "owner": "Maria Garcia"},
            {"id": "L003", "name": "South Field", "size": 12.0, "type": "Agricultural", "owner": "Robert Johnson"}
        ]
        
        # Display lands in a table
        land_df = pd.DataFrame(sample_lands)
        st.dataframe(land_df)
        
        # Analysis options
        selected_land = st.selectbox("Select Land for Analysis", land_df['name'].tolist())
        
        if st.button("Analyze Selected Land"):
            st.info(f"Analyzing {selected_land}...")
            
            # Display sample analysis (in a real app, this would be based on actual data)
            col1, col2 = st.columns(2)
            
            with col1:
                st.metric("Soil Quality Index", "76/100")
                st.metric("Water Availability", "Good")
                st.metric("Sunlight Exposure", "Excellent")
            
            with col2:
                st.metric("Suitability for Rice", "High")
                st.metric("Suitability for Wheat", "Medium")
                st.metric("Suitability for Vegetables", "High")
            
            # Recommendations
            st.subheader("Recommendations")
            st.info("Based on soil analysis, this land is most suitable for rice cultivation.")
            st.info("Consider crop rotation with legumes to improve nitrogen content.")
            st.info("Water management system recommended due to seasonal rainfall patterns.")
    
    with tab3:
        st.subheader("Geographic View")
        
        # Display a map of lands
        # In a real app, this would use actual coordinates
        import folium
        from streamlit_folium import folium_static
        
        # Create a map centered at a default location
        m = folium.Map(location=[20.5937, 78.9629], zoom_start=5)
        
        # Add sample markers for the MVP
        folium.Marker(
            [19.0760, 72.8777], 
            popup="North Farm: 15.3 hectares", 
            tooltip="North Farm"
        ).add_to(m)
        
        folium.Marker(
            [28.7041, 77.1025], 
            popup="East Valley: 8.7 hectares", 
            tooltip="East Valley"
        ).add_to(m)
        
        folium.Marker(
            [13.0827, 80.2707], 
            popup="South Field: 12.0 hectares", 
            tooltip="South Field"
        ).add_to(m)
        
        # Display the map
        folium_static(m)
        
        st.info("Click on markers to view land details.")

def render_stakeholder_management():
    # Check permission for this page
    if not has_permission("view_stakeholders"):
        st.error("You don't have permission to access this page. Please contact the administrator.")
        return
        
    st.title("Stakeholder Management")
    st.write("Connect and manage relationships with different agricultural stakeholders.")
    
    # Tabs for different stakeholder functions
    tab1, tab2, tab3 = st.tabs(["Stakeholder Directory", "Connect", "Manage Relationships"])
    
    with tab1:
        st.subheader("Stakeholder Directory")
        
        # Filter options
        stakeholder_type = st.selectbox(
            "Filter by Type", 
            ["All", "Farmers", "Suppliers", "Transporters", "Financial Institutions", "Processors", "Exporters"]
        )
        
        # Sample stakeholder data for the MVP
        stakeholders = [
            {"name": "Green Fields Farm", "type": "Farmers", "location": "Colombo", "contact": "info@greenfields.com"},
            {"name": "AgriSupply Co.", "type": "Suppliers", "location": "Kandy", "contact": "sales@agrisupply.com"},
            {"name": "FastTrans Logistics", "type": "Transporters", "location": "Galle", "contact": "dispatch@fasttrans.com"},
            {"name": "AgriBank", "type": "Financial Institutions", "location": "Nuwara Eliya", "contact": "loans@agribank.com"},
            {"name": "FoodProcess Inc.", "type": "Processors", "location": "Batticaloa", "contact": "info@foodprocess.com"},
            {"name": "Global Exports", "type": "Exporters", "location": "Jaffna", "contact": "exports@globalex.com"}
        ]
        
        # Filter the data based on selection
        if stakeholder_type != "All":
            filtered_stakeholders = [s for s in stakeholders if s["type"] == stakeholder_type]
        else:
            filtered_stakeholders = stakeholders
        
        # Display the filtered stakeholders
        st.dataframe(pd.DataFrame(filtered_stakeholders))
        
        # Search functionality
        search_query = st.text_input("Search Stakeholders")
        if search_query:
            search_results = [s for s in stakeholders if search_query.lower() in s["name"].lower() or search_query.lower() in s["type"].lower()]
            if search_results:
                st.success(f"Found {len(search_results)} matches")
                st.dataframe(pd.DataFrame(search_results))
            else:
                st.warning("No stakeholders found matching your search criteria.")
    
    with tab2:
        st.subheader("Connect with Stakeholders")
        
        # Contact form
        with st.form("contact_form"):
            st.write("Send a message or inquiry to a stakeholder")
            
            recipient = st.selectbox("Recipient", [s["name"] for s in stakeholders])
            subject = st.text_input("Subject")
            message = st.text_area("Message")
            
            send_message = st.form_submit_button("Send Message")
        
        if send_message:
            if subject and message:
                st.success(f"Message sent to {recipient}!")
            else:
                st.error("Please fill in both subject and message fields.")
        
        # Connection requests
        st.subheader("Connection Requests")
        st.info("You have no pending connection requests.")
        
        # Quick connect
        st.subheader("Quick Connect")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("Find Suppliers"):
                st.session_state.stakeholder_filter = "Suppliers"
                st.rerun()
        
        with col2:
            if st.button("Find Transporters"):
                st.session_state.stakeholder_filter = "Transporters"
                st.rerun()
        
        with col3:
            if st.button("Find Financial Services"):
                st.session_state.stakeholder_filter = "Financial Institutions"
                st.rerun()
    
    with tab3:
        st.subheader("Manage Relationships")
        
        # Current relationships
        st.write("Your Current Relationships")
        
        if st.session_state.user_role == "Farmer":
            relationships = [
                {"partner": "AgriSupply Co.", "type": "Supplier", "status": "Active", "contract_end": "2024-12-31"},
                {"partner": "FastTrans Logistics", "type": "Transporter", "status": "Active", "contract_end": "2024-10-15"},
                {"partner": "AgriBank", "type": "Financial", "status": "Active", "contract_end": "2025-03-22"}
            ]
        else:
            relationships = [
                {"partner": "Green Fields Farm", "type": "Customer", "status": "Active", "contract_end": "2024-12-31"}
            ]
        
        st.dataframe(pd.DataFrame(relationships))
        
        # Relationship analytics
        st.subheader("Relationship Analytics")
        
        import plotly.express as px
        
        # Sample data for visualization
        interaction_data = pd.DataFrame({
            'Month': ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
            'Transactions': [5, 7, 4, 8, 11, 9]
        })
        
        fig = px.line(interaction_data, x='Month', y='Transactions', title='Transaction History')
        st.plotly_chart(fig, use_container_width=True)
        
        # Relationship management tools
        st.subheader("Relationship Management Tools")
        
        tool = st.selectbox(
            "Select Tool",
            ["Contract Management", "Transaction History", "Communication Log", "Performance Metrics"]
        )
        
        st.info(f"{tool} feature will be available in the next update.")

def render_reports():
    # Check permission for this page
    if not has_permission("view_reports"):
        st.error("You don't have permission to access this page. Please contact the administrator.")
        return
    
    # Import necessary libraries
    import plotly.express as px
        
    st.title("Reports")
    st.write("Generate and view reports on agricultural data and predictions.")
    
    # Report selection
    report_type = st.selectbox(
        "Select Report Type",
        ["Yield Prediction Summary", "Land Utilization", "Stakeholder Activity", "Market Trends", "Weather Impact"]
    )
    
    # Date range selection
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("Start Date")
    with col2:
        end_date = st.date_input("End Date")
    
    # Generate report button
    if st.button("Generate Report"):
        with st.spinner("Generating report..."):
            # In a real app, this would query a database and generate a real report
            
            st.success(f"{report_type} report generated successfully!")
            
            # Sample report content based on type
            if report_type == "Yield Prediction Summary":
                st.subheader("Yield Prediction Summary")
                
                # Sample data for the MVP
                prediction_data = pd.DataFrame({
                    'Crop': ['Rice', 'Wheat', 'Corn', 'Potato', 'Tomato'],
                    'Predicted Yield (tons/ha)': [4.5, 3.2, 8.7, 25.3, 32.1],
                    'Actual Yield (tons/ha)': [4.3, 3.0, 8.9, 24.8, 31.5],
                    'Prediction Accuracy (%)': [95.6, 93.8, 97.8, 98.0, 98.1]
                })
                
                st.dataframe(prediction_data)
                
                # Visualization
                fig = px.bar(prediction_data, x='Crop', y=['Predicted Yield (tons/ha)', 'Actual Yield (tons/ha)'],
                            barmode='group', title='Predicted vs Actual Yield by Crop')
                st.plotly_chart(fig, use_container_width=True)
                
                # Accuracy visualization
                fig2 = px.line(prediction_data, x='Crop', y='Prediction Accuracy (%)',
                              markers=True, title='Prediction Accuracy by Crop')
                fig2.update_layout(yaxis_range=[90, 100])
                st.plotly_chart(fig2, use_container_width=True)
                
            elif report_type == "Land Utilization":
                st.subheader("Land Utilization Report")
                
                # Sample data for the MVP
                land_data = pd.DataFrame({
                    'Land Type': ['Agricultural', 'Commercial', 'Residential', 'Fallow'],
                    'Area (hectares)': [15000, 5000, 8000, 2000],
                    'Percentage': [50, 16.7, 26.7, 6.6]
                })
                
                st.dataframe(land_data)
                
                # Visualization
                fig = px.pie(land_data, values='Area (hectares)', names='Land Type', 
                           title='Land Utilization by Type')
                st.plotly_chart(fig, use_container_width=True)
                
                # Additional metrics
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total Agricultural Land", "15,000 ha")
                with col2:
                    st.metric("Cultivation Rate", "87%")
                with col3:
                    st.metric("Unused Potential", "1,950 ha")
            
            elif report_type == "Weather Impact":
                st.subheader("Weather Impact Analysis")
                
                # Sample data for the MVP
                weather_impact = pd.DataFrame({
                    'Month': ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
                    'Rainfall (mm)': [45, 30, 25, 50, 120, 180],
                    'Temperature (°C)': [22, 24, 27, 29, 30, 29],
                    'Yield Impact (%)': [-2, -1, 0, +1, +3, +2]
                })
                
                st.dataframe(weather_impact)
                
                # Visualization
                fig = px.scatter(weather_impact, x='Rainfall (mm)', y='Temperature (°C)', 
                               size='Yield Impact (%)', color='Yield Impact (%)',
                               hover_name='Month', size_max=15,
                               title='Weather Impact on Crop Yield')
                st.plotly_chart(fig, use_container_width=True)
                
                # Secondary visualization
                fig2 = px.line(weather_impact, x='Month', y=['Rainfall (mm)', 'Temperature (°C)'],
                              title='Weather Patterns')
                st.plotly_chart(fig2, use_container_width=True)
            
            else:
                st.info(f"The {report_type} report will be available in a future update.")
    
    # Export options
    st.subheader("Export Options")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("Export as CSV"):
            st.success("Report exported as CSV successfully!")
    with col2:
        if st.button("Export as PDF"):
            st.success("Report exported as PDF successfully!")
    with col3:
        if st.button("Share Report"):
            st.success("Report shared successfully!")
    
    # Saved reports
    st.subheader("Saved Reports")
    
    saved_reports = [
        {"name": "Q1 Yield Analysis", "date": "2023-04-01", "type": "Yield Prediction Summary"},
        {"name": "Annual Land Usage 2023", "date": "2024-01-15", "type": "Land Utilization"},
        {"name": "Monsoon Impact Study", "date": "2023-09-30", "type": "Weather Impact"}
    ]
    
    st.dataframe(pd.DataFrame(saved_reports))

def render_knowledge_sharing():
    # Check permission for this page
    if not has_permission("access_knowledge_sharing"):
        st.error("You don't have permission to access the Knowledge Sharing Platform. Please contact the administrator.")
        return
    
    from pages import knowledge_sharing
    knowledge_sharing.app()

def render_supply_chain():
    # Check permission for this page
    if not has_permission("access_supply_chain"):
        st.error("You don't have permission to access the Supply Chain Optimization feature. Please contact the administrator.")
        return
    
    from pages import supply_chain
    supply_chain.app()

def render_settings():
    # Check permission for this page
    if not has_permission("view_profile"):
        st.error("You don't have permission to access this page. Please contact the administrator.")
        return
        
    st.title("Settings")
    st.write("Configure your account and application settings.")
    
    # Tabs for different settings
    tab1, tab2, tab3 = st.tabs(["Profile Settings", "Notification Settings", "System Settings"])
    
    with tab1:
        st.subheader("Profile Settings")
        
        # Display current user info
        if st.session_state.user_data:
            st.write(f"**Username:** {st.session_state.user_data['username']}")
            st.write(f"**Role:** {st.session_state.user_data['role']}")
            st.write(f"**ID:** {st.session_state.user_data['id']}")
        
        # Profile edit form
        with st.form("profile_form"):
            st.write("Edit Profile Information")
            
            full_name = st.text_input("Full Name")
            email = st.text_input("Email")
            phone = st.text_input("Phone Number")
            
            profile_picture = st.file_uploader("Upload Profile Picture", type=["jpg", "png", "jpeg"])
            
            update_profile = st.form_submit_button("Update Profile")
        
        if update_profile:
            st.success("Profile updated successfully!")
    
    with tab2:
        st.subheader("Notification Settings")
        
        st.checkbox("Email Notifications", value=True)
        st.checkbox("SMS Notifications", value=False)
        st.checkbox("In-App Notifications", value=True)
        
        st.subheader("Notification Preferences")
        
        st.checkbox("Prediction Results", value=True)
        st.checkbox("Weather Alerts", value=True)
        st.checkbox("Market Updates", value=True)
        st.checkbox("System Announcements", value=True)
        
        if st.button("Save Notification Settings"):
            st.success("Notification preferences saved!")
    
    with tab3:
        st.subheader("System Settings")
        
        st.selectbox("Language", ["English", "Hindi", "Bengali", "Tamil", "Telugu"])
        st.selectbox("Date Format", ["DD/MM/YYYY", "MM/DD/YYYY", "YYYY-MM-DD"])
        st.selectbox("Measurement Units", ["Metric", "Imperial"])
        
        st.checkbox("Enable Dark Mode", value=False)
        st.checkbox("Enable Data Saving Mode", value=False)
        
        if st.button("Save System Settings"):
            st.success("System settings saved!")
        
        # Advanced settings
        st.subheader("Advanced Settings")
        
        st.selectbox("Model Precision", ["Standard", "High", "Very High"])
        st.slider("Cache Size (MB)", 100, 1000, 500)
        
        if st.button("Clear All Data"):
            st.warning("This will delete all your data. Are you sure?")
            if st.button("Yes, Clear All Data"):
                st.success("All data cleared successfully!")

def render_weather_integration():
    # Check permission for this page
    if not has_permission("access_weather_data"):
        st.error("You don't have permission to access this page. Please contact the administrator.")
        return
        
    st.title("Weather Integration")
    st.write("Access real-time weather data and forecasts for agricultural planning.")
    
    # Import necessary modules for integration with OpenWeatherMap API
    from utils.data_loader import get_weather_data, get_default_locations
    
    # Location selection
    st.subheader("Select Location")
    
    # Get default locations
    locations = get_default_locations()
    
    # Check if locations is a dictionary or a list
    if isinstance(locations, dict):
        # Convert dictionary to list format for UI
        location_list = []
        for region, coords in locations.items():
            location_list.append({
                "name": region,
                "latitude": coords.get("lat"),
                "longitude": coords.get("lon"),
                "region": region
            })
        locations = location_list
    
    # Now we can safely assume locations is a list
    location_names = [loc["name"] for loc in locations]
    
    selected_location = st.selectbox("Choose a location", location_names)
    selected_location_data = next((loc for loc in locations if loc["name"] == selected_location), None)
    
    if selected_location_data:
        # Display location on map
        st.subheader("Location Map")
        import folium
        from streamlit_folium import folium_static
        
        m = folium.Map(location=[selected_location_data["latitude"], selected_location_data["longitude"]], zoom_start=10)
        folium.Marker(
            [selected_location_data["latitude"], selected_location_data["longitude"]],
            popup=selected_location_data["name"],
            tooltip=selected_location_data["name"]
        ).add_to(m)
        
        folium_static(m)
        
        # Fetch weather data
        st.subheader("Current Weather Conditions")
        
        with st.spinner("Fetching weather data..."):
            try:
                weather_data = get_weather_data(selected_location)
                
                if weather_data:
                    # Display current weather
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Temperature", f"{weather_data.get('temperature', 'N/A')}°C")
                    with col2:
                        st.metric("Humidity", f"{weather_data.get('humidity', 'N/A')}%")
                    with col3:
                        st.metric("Wind Speed", f"{weather_data.get('wind_speed', 'N/A')} km/h")
                    with col4:
                        st.metric("Rainfall", f"{weather_data.get('rainfall', 'N/A')} mm")
                    
                    # Weather description
                    st.info(f"Weather condition: {weather_data.get('description', 'Not available')}")
                    
                    # Agricultural recommendations based on weather
                    st.subheader("Agricultural Recommendations")
                    
                    temp = weather_data.get('temperature', 25)
                    humidity = weather_data.get('humidity', 50)
                    rainfall = weather_data.get('rainfall', 0)
                    
                    recommendations = []
                    
                    if rainfall > 10:
                        recommendations.append("Heavy rain expected. Consider postponing any fertilizer application.")
                    
                    if rainfall < 2 and temp > 30:
                        recommendations.append("Hot and dry conditions. Increase irrigation if possible.")
                    
                    if humidity > 80 and temp > 25:
                        recommendations.append("High humidity and temperature may increase risk of fungal diseases. Monitor crops closely.")
                    
                    if rainfall > 5 and rainfall < 15 and temp > 20 and temp < 30:
                        recommendations.append("Optimal conditions for most crops. Good time for planting if in season.")
                    
                    if not recommendations:
                        recommendations.append("Normal conditions. Maintain regular agricultural practices.")
                    
                    for rec in recommendations:
                        st.write(f"• {rec}")
                    
                    # Weather forecast visualization
                    st.subheader("5-Day Forecast")
                    
                    # Sample forecast data (to be replaced with API data in production)
                    import plotly.express as px
                    import numpy as np
                    import pandas as pd
                    
                    # In a real implementation, this would come from the API
                    forecast_days = 5
                    dates = pd.date_range(start=pd.Timestamp.now(), periods=forecast_days)
                    
                    # Generate realistic forecast data based on current conditions
                    forecast_data = pd.DataFrame({
                        'Date': dates,
                        'Max Temp': [
                            min(temp + np.random.randint(-2, 3), 45) 
                            for _ in range(forecast_days)
                        ],
                        'Min Temp': [
                            max(temp + np.random.randint(-5, 0), 0) 
                            for _ in range(forecast_days)
                        ],
                        'Rainfall': [
                            max(rainfall + np.random.randint(-5, 6), 0) 
                            for _ in range(forecast_days)
                        ],
                        'Humidity': [
                            min(max(humidity + np.random.randint(-10, 11), 0), 100) 
                            for _ in range(forecast_days)
                        ]
                    })
                    
                    # Display forecast data
                    forecast_data['Date_str'] = forecast_data['Date'].dt.strftime('%Y-%m-%d')
                    
                    # Create temperature chart
                    fig_temp = px.line(forecast_data, x='Date_str', y=['Max Temp', 'Min Temp'], 
                                      title="Temperature Forecast", markers=True,
                                      labels={'value': 'Temperature (°C)', 'Date_str': 'Date'})
                    st.plotly_chart(fig_temp)
                    
                    # Create rainfall chart
                    fig_rain = px.bar(forecast_data, x='Date_str', y='Rainfall', 
                                     title="Rainfall Forecast", 
                                     labels={'Rainfall': 'Rainfall (mm)', 'Date_str': 'Date'})
                    st.plotly_chart(fig_rain)
                    
                    # Create humidity chart
                    fig_humid = px.line(forecast_data, x='Date_str', y='Humidity', 
                                       title="Humidity Forecast", markers=True,
                                       labels={'Humidity': 'Humidity (%)', 'Date_str': 'Date'})
                    st.plotly_chart(fig_humid)
                    
                    # Weather alerts if any
                    if rainfall > 20 or temp > 35 or temp < 5:
                        st.warning(f"⚠️ Weather Alert: Extreme conditions predicted for this region!")
                else:
                    st.error("Could not retrieve weather data for this location.")
            except Exception as e:
                st.error(f"Error fetching weather data: {str(e)}")
                st.info("Please make sure you have your OpenWeather API key configured properly.")
    else:
        st.error("Location data not found.")

if __name__ == "__main__":
    main()
