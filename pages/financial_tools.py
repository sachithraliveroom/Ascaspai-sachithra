import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import random
from scipy import stats
from scipy.optimize import newton

def app():
    # Check permission for this page
    if "authenticated" not in st.session_state or not st.session_state.authenticated:
        st.error("Please log in to access this page.")
        return
    
    # Check for financial permissions
    if st.session_state.user_role not in ["Bank/Financial Institution", "Land Owner/Farmer", "Super Admin"]:
        st.warning("You don't have permission to access all features of this page.")
    
    st.title("Financial & Administrative Tools")
    st.write("Manage loans, insurance, contracts, and financial planning for agricultural operations.")
    
    # Financial tools navigation tabs
    tab1, tab2, tab3, tab4 = st.tabs(["Loan Management", "Crop Insurance", "Contract Management", "Financial Planning"])
    
    with tab1:
        render_loan_management()
    
    with tab2:
        render_crop_insurance()
    
    with tab3:
        render_contract_management()
    
    with tab4:
        render_financial_planning()

def render_loan_management():
    st.subheader("Agricultural Loan Management")
    
    # Different views based on user role
    if st.session_state.user_role == "Bank/Financial Institution":
        render_bank_loan_view()
    else:
        render_farmer_loan_view()

def render_bank_loan_view():
    st.write("Manage and review agricultural loan applications")
    
    # Loan application filter options
    col1, col2, col3 = st.columns(3)
    with col1:
        status_filter = st.selectbox("Filter by Status", 
                                    ["All", "Pending Review", "Approved", "Disbursed", "Rejected", "Completed"])
    with col2:
        type_filter = st.selectbox("Loan Type", 
                                  ["All", "Crop Production", "Equipment Purchase", "Land Development", "Storage Facility", "Working Capital"])
    with col3:
        risk_filter = st.selectbox("Risk Rating", 
                                  ["All", "Low", "Medium", "High"])
    
    # Sample loan application data
    loan_applications = [
        {"id": "LA2025-001", "applicant": "Northern Rice Farm", "loan_type": "Crop Production", "amount": 250000, 
         "term_months": 12, "purpose": "Seasonal rice cultivation", "status": "Disbursed", "risk_rating": "Low",
         "application_date": "2025-03-15", "approval_date": "2025-03-20", "disbursement_date": "2025-03-25"},
        
        {"id": "LA2025-002", "applicant": "Eastern Vegetable Growers", "loan_type": "Equipment Purchase", "amount": 1500000, 
         "term_months": 36, "purpose": "Purchase of irrigation system", "status": "Approved", "risk_rating": "Medium",
         "application_date": "2025-03-18", "approval_date": "2025-03-28", "disbursement_date": None},
        
        {"id": "LA2025-003", "applicant": "Central Fruit Plantation", "loan_type": "Working Capital", "amount": 500000, 
         "term_months": 6, "purpose": "Harvest labor and transportation", "status": "Pending Review", "risk_rating": "Low",
         "application_date": "2025-04-05", "approval_date": None, "disbursement_date": None},
        
        {"id": "LA2025-004", "applicant": "Southern Coconut Farm", "loan_type": "Land Development", "amount": 3500000, 
         "term_months": 60, "purpose": "Land preparation and planting", "status": "Pending Review", "risk_rating": "Medium",
         "application_date": "2025-04-10", "approval_date": None, "disbursement_date": None},
        
        {"id": "LA2025-005", "applicant": "Western Spice Cooperative", "loan_type": "Storage Facility", "amount": 2800000, 
         "term_months": 48, "purpose": "Construction of storage facility", "status": "Rejected", "risk_rating": "High",
         "application_date": "2025-03-25", "approval_date": "2025-04-05", "disbursement_date": None},
        
        {"id": "LA2025-006", "applicant": "Northern Tea Estate", "loan_type": "Crop Production", "amount": 1800000, 
         "term_months": 24, "purpose": "Tea plantation renewal", "status": "Disbursed", "risk_rating": "Low",
         "application_date": "2025-03-05", "approval_date": "2025-03-15", "disbursement_date": "2025-03-20"},
        
        {"id": "LA2025-007", "applicant": "Central Rice Processor", "loan_type": "Equipment Purchase", "amount": 4500000, 
         "term_months": 60, "purpose": "Rice mill equipment upgrade", "status": "Approved", "risk_rating": "Medium",
         "application_date": "2025-03-28", "approval_date": "2025-04-15", "disbursement_date": None}
    ]
    
    # Apply filters
    filtered_applications = loan_applications
    if status_filter != "All":
        filtered_applications = [app for app in filtered_applications if app["status"] == status_filter]
    if type_filter != "All":
        filtered_applications = [app for app in filtered_applications if app["loan_type"] == type_filter]
    if risk_filter != "All":
        filtered_applications = [app for app in filtered_applications if app["risk_rating"] == risk_filter]
    
    # Display applications
    if filtered_applications:
        # Create DataFrame for display
        apps_df = pd.DataFrame(filtered_applications)
        st.dataframe(apps_df)
        
        # Application details section
        st.subheader("Loan Application Details")
        
        selected_app = st.selectbox("Select an application to review", 
                                   [f"{app['id']} - {app['applicant']} ({app['loan_type']})" for app in filtered_applications])
        
        # Get the selected application ID
        selected_id = selected_app.split(" - ")[0]
        app_details = next((item for item in filtered_applications if item["id"] == selected_id), None)
        
        if app_details:
            col1, col2 = st.columns(2)
            
            with col1:
                st.write(f"**Application ID:** {app_details['id']}")
                st.write(f"**Applicant:** {app_details['applicant']}")
                st.write(f"**Loan Type:** {app_details['loan_type']}")
                st.write(f"**Amount:** Rs. {app_details['amount']:,}")
                st.write(f"**Term:** {app_details['term_months']} months")
                st.write(f"**Purpose:** {app_details['purpose']}")
            
            with col2:
                st.write(f"**Application Date:** {app_details['application_date']}")
                st.write(f"**Approval Date:** {app_details['approval_date'] or 'N/A'}")
                st.write(f"**Disbursement Date:** {app_details['disbursement_date'] or 'N/A'}")
                st.write(f"**Risk Rating:** {app_details['risk_rating']}")
                
                # Status with different colors
                if app_details['status'] == "Approved":
                    st.success(f"**Status:** {app_details['status']}")
                elif app_details['status'] == "Disbursed":
                    st.success(f"**Status:** {app_details['status']}")
                elif app_details['status'] == "Pending Review":
                    st.warning(f"**Status:** {app_details['status']}")
                elif app_details['status'] == "Rejected":
                    st.error(f"**Status:** {app_details['status']}")
                else:
                    st.info(f"**Status:** {app_details['status']}")
            
            # Application management
            st.subheader("Application Management")
            
            # Different actions based on status
            if app_details['status'] == "Pending Review":
                col1, col2, col3 = st.columns(3)
                with col1:
                    if st.button("Approve", key=f"approve_{selected_id}"):
                        st.success(f"Application {selected_id} has been approved.")
                with col2:
                    if st.button("Reject", key=f"reject_{selected_id}"):
                        st.error(f"Application {selected_id} has been rejected.")
                with col3:
                    if st.button("Request More Info", key=f"info_{selected_id}"):
                        st.info(f"Request for additional information has been sent to the applicant.")
            
            elif app_details['status'] == "Approved":
                if st.button("Disburse Loan", key=f"disburse_{selected_id}"):
                    st.success(f"Loan {selected_id} has been disbursed.")
            
            elif app_details['status'] == "Disbursed":
                st.write("##### Repayment Tracking")
                
                # Generate some repayment data for demo
                total_payments = app_details['term_months']
                payments_made = min(random.randint(1, app_details['term_months']), app_details['term_months'])
                monthly_payment = app_details['amount'] / app_details['term_months'] * 1.08  # Simple interest approximation
                
                # Show progress
                st.progress(payments_made / total_payments)
                st.write(f"**Payments Made:** {payments_made} of {total_payments}")
                st.write(f"**Monthly Amount:** Rs. {monthly_payment:,.2f}")
                st.write(f"**Total Paid:** Rs. {payments_made * monthly_payment:,.2f}")
                st.write(f"**Remaining:** Rs. {(total_payments - payments_made) * monthly_payment:,.2f}")
                
                # Payment history
                if st.checkbox("View Payment History"):
                    # Generate payment history
                    payment_history = []
                    start_date = datetime.strptime(app_details['disbursement_date'], "%Y-%m-%d")
                    
                    for i in range(payments_made):
                        payment_date = start_date + timedelta(days=30 * (i+1))
                        
                        payment_history.append({
                            "payment_number": i + 1,
                            "date": payment_date.strftime("%Y-%m-%d"),
                            "amount": round(monthly_payment, 2),
                            "principal": round(app_details['amount'] / app_details['term_months'], 2),
                            "interest": round(monthly_payment - (app_details['amount'] / app_details['term_months']), 2),
                            "status": "Paid"
                        })
                    
                    st.dataframe(pd.DataFrame(payment_history))
    else:
        st.info("No loan applications match your filters.")
    
    # Loan portfolio analysis
    st.subheader("Loan Portfolio Analysis")
    
    # Portfolio overview
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        total_amount = sum(loan["amount"] for loan in loan_applications)
        st.metric("Total Portfolio", f"Rs. {total_amount:,}")
    with col2:
        active_loans = sum(1 for loan in loan_applications if loan["status"] in ["Approved", "Disbursed"])
        st.metric("Active Loans", f"{active_loans}")
    with col3:
        pending_amount = sum(loan["amount"] for loan in loan_applications if loan["status"] == "Pending Review")
        st.metric("Pending Amount", f"Rs. {pending_amount:,}")
    with col4:
        avg_risk = np.mean([1 if loan["risk_rating"] == "Low" else 2 if loan["risk_rating"] == "Medium" else 3 
                          for loan in loan_applications])
        st.metric("Avg. Risk Rating", f"{avg_risk:.1f}/3")
    
    # Visualization of portfolio distribution
    col1, col2 = st.columns(2)
    
    with col1:
        # Distribution by loan type
        loan_type_df = pd.DataFrame(loan_applications)
        type_counts = loan_type_df['loan_type'].value_counts().reset_index()
        type_counts.columns = ['Loan Type', 'Count']
        
        fig = px.pie(type_counts, values='Count', names='Loan Type', title='Loan Distribution by Type')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Distribution by risk
        risk_df = pd.DataFrame(loan_applications)
        risk_counts = risk_df['risk_rating'].value_counts().reset_index()
        risk_counts.columns = ['Risk Rating', 'Count']
        
        fig = px.pie(risk_counts, values='Count', names='Risk Rating', title='Loan Distribution by Risk')
        st.plotly_chart(fig, use_container_width=True)

def render_farmer_loan_view():
    st.write("Manage your agricultural loans and applications")
    
    # Check if the user is a farmer/land owner
    is_farmer = st.session_state.user_role == "Land Owner/Farmer"
    
    if is_farmer:
        # Loan summary for farmers
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Active Loans", "1")
        with col2:
            st.metric("Total Borrowed", "Rs. 250,000")
        with col3:
            st.metric("Total Repaid", "Rs. 85,000")
        
        # Active loans
        st.subheader("Your Active Loans")
        
        # Sample active loan
        active_loan = {
            "id": "LA2025-001", 
            "loan_type": "Crop Production", 
            "amount": 250000, 
            "term_months": 12, 
            "purpose": "Seasonal rice cultivation", 
            "status": "Disbursed", 
            "disbursement_date": "2025-03-25",
            "monthly_payment": 22500,
            "payments_made": 4,
            "next_payment_date": "2025-08-25"
        }
        
        st.write(f"**Loan ID:** {active_loan['id']}")
        st.write(f"**Type:** {active_loan['loan_type']}")
        st.write(f"**Amount:** Rs. {active_loan['amount']:,}")
        st.write(f"**Term:** {active_loan['term_months']} months")
        st.write(f"**Monthly Payment:** Rs. {active_loan['monthly_payment']:,}")
        st.write(f"**Next Payment Date:** {active_loan['next_payment_date']}")
        
        # Repayment progress
        st.subheader("Repayment Progress")
        progress = active_loan['payments_made'] / active_loan['term_months']
        st.progress(progress)
        st.write(f"**Payments Made:** {active_loan['payments_made']} of {active_loan['term_months']}")
        
        # Make payment button
        if st.button("Make Payment"):
            st.success("Payment processed successfully!")
    
    # Loan application section (for all users)
    st.subheader("Apply for Agricultural Loan")
    
    with st.form("loan_application_form"):
        loan_type = st.selectbox("Loan Type", ["Crop Production", "Equipment Purchase", "Land Development", 
                                             "Storage Facility", "Working Capital"])
        
        amount = st.number_input("Loan Amount (LKR)", min_value=10000, max_value=5000000, value=250000, step=10000)
        term = st.selectbox("Loan Term", [6, 12, 24, 36, 48, 60], index=1)
        purpose = st.text_area("Loan Purpose", height=100)
        
        # Collateral information
        st.write("##### Collateral Information")
        collateral_type = st.selectbox("Collateral Type", ["Land", "Equipment", "Crop", "Property", "None"])
        
        if collateral_type != "None":
            collateral_value = st.number_input("Collateral Value (LKR)", min_value=0, value=amount)
            collateral_desc = st.text_input("Collateral Description")
        
        # Documents
        st.write("##### Required Documents")
        st.checkbox("ID Copy", value=True)
        st.checkbox("Land Ownership Documents")
        st.checkbox("Business Plan")
        st.checkbox("Financial Statements")
        st.checkbox("Tax Returns")
        
        submitted = st.form_submit_button("Submit Application")
        
        if submitted:
            if purpose and amount > 0:
                st.success("Your loan application has been submitted successfully!")
            else:
                st.error("Please fill in all required fields.")

def render_crop_insurance():
    st.subheader("Crop Insurance Management")
    
    # Different views based on user role
    if st.session_state.user_role == "Bank/Financial Institution":
        # For financial institutions - overview of all policies
        st.write("Manage and review crop insurance policies and claims")
        
        # Policy filter options
        col1, col2, col3 = st.columns(3)
        with col1:
            status_filter = st.selectbox("Filter by Status", 
                                       ["All", "Active", "Expired", "Pending Approval", "Canceled"], key="ins_status")
        with col2:
            crop_filter = st.selectbox("Filter by Crop", 
                                     ["All", "Rice", "Tea", "Vegetables", "Fruits", "Coconut", "Spices"], key="ins_crop")
        with col3:
            risk_filter = st.selectbox("Risk Level", 
                                     ["All", "Low", "Medium", "High"], key="ins_risk")
            
        # Sample insurance policies
        insurance_policies = [
            {"policy_id": "INS2025-001", "farmer": "Northern Rice Farm", "crop_type": "Rice", 
             "area_hectares": 12.5, "coverage_amount": 1500000, "premium": 75000, "duration_months": 6, 
             "status": "Active", "risk_level": "Low", "start_date": "2025-02-15", "end_date": "2025-08-15"},
            
            {"policy_id": "INS2025-002", "farmer": "Central Tea Plantation", "crop_type": "Tea", 
             "area_hectares": 25.0, "coverage_amount": 3500000, "premium": 210000, "duration_months": 12, 
             "status": "Active", "risk_level": "Medium", "start_date": "2025-01-10", "end_date": "2026-01-10"},
            
            {"policy_id": "INS2025-003", "farmer": "Southern Vegetable Farms", "crop_type": "Vegetables", 
             "area_hectares": 5.5, "coverage_amount": 850000, "premium": 59500, "duration_months": 4, 
             "status": "Pending Approval", "risk_level": "Medium", "start_date": None, "end_date": None},
            
            {"policy_id": "INS2025-004", "farmer": "Eastern Fruit Orchard", "crop_type": "Fruits", 
             "area_hectares": 8.2, "coverage_amount": 1200000, "premium": 84000, "duration_months": 12, 
             "status": "Active", "risk_level": "High", "start_date": "2025-03-01", "end_date": "2026-03-01"},
            
            {"policy_id": "INS2025-005", "farmer": "Western Coconut Grove", "crop_type": "Coconut", 
             "area_hectares": 15.0, "coverage_amount": 2250000, "premium": 135000, "duration_months": 12, 
             "status": "Expired", "risk_level": "Low", "start_date": "2024-03-15", "end_date": "2025-03-15"},
            
            {"policy_id": "INS2025-006", "farmer": "Central Spice Garden", "crop_type": "Spices", 
             "area_hectares": 3.8, "coverage_amount": 950000, "premium": 76000, "duration_months": 6, 
             "status": "Active", "risk_level": "Medium", "start_date": "2025-03-20", "end_date": "2025-09-20"}
        ]
        
        # Apply filters
        filtered_policies = insurance_policies
        if status_filter != "All":
            filtered_policies = [policy for policy in filtered_policies if policy["status"] == status_filter]
        if crop_filter != "All":
            filtered_policies = [policy for policy in filtered_policies if policy["crop_type"] == crop_filter]
        if risk_filter != "All":
            filtered_policies = [policy for policy in filtered_policies if policy["risk_level"] == risk_filter]
        
        # Display policies
        if filtered_policies:
            # Create DataFrame for display
            policies_df = pd.DataFrame(filtered_policies)
            st.dataframe(policies_df)
            
            # Policy details section
            st.subheader("Policy Details")
            
            selected_policy = st.selectbox("Select a policy to review", 
                                         [f"{policy['policy_id']} - {policy['farmer']} ({policy['crop_type']})" for policy in filtered_policies])
            
            # Get the selected policy ID
            selected_id = selected_policy.split(" - ")[0]
            policy_details = next((item for item in filtered_policies if item["policy_id"] == selected_id), None)
            
            if policy_details:
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**Policy ID:** {policy_details['policy_id']}")
                    st.write(f"**Farmer:** {policy_details['farmer']}")
                    st.write(f"**Crop Type:** {policy_details['crop_type']}")
                    st.write(f"**Area:** {policy_details['area_hectares']} hectares")
                    st.write(f"**Coverage Amount:** Rs. {policy_details['coverage_amount']:,}")
                
                with col2:
                    st.write(f"**Premium:** Rs. {policy_details['premium']:,}")
                    st.write(f"**Duration:** {policy_details['duration_months']} months")
                    st.write(f"**Start Date:** {policy_details['start_date'] or 'Not started'}")
                    st.write(f"**End Date:** {policy_details['end_date'] or 'Not set'}")
                    st.write(f"**Risk Level:** {policy_details['risk_level']}")
                    
                    # Status with different colors
                    if policy_details['status'] == "Active":
                        st.success(f"**Status:** {policy_details['status']}")
                    elif policy_details['status'] == "Pending Approval":
                        st.warning(f"**Status:** {policy_details['status']}")
                    elif policy_details['status'] == "Expired":
                        st.error(f"**Status:** {policy_details['status']}")
                    else:
                        st.info(f"**Status:** {policy_details['status']}")
                
                # Policy management
                st.subheader("Policy Management")
                
                # Different actions based on status
                if policy_details['status'] == "Pending Approval":
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        if st.button("Approve", key=f"app_ins_{selected_id}"):
                            st.success(f"Policy {selected_id} has been approved.")
                    with col2:
                        if st.button("Reject", key=f"rej_ins_{selected_id}"):
                            st.error(f"Policy {selected_id} has been rejected.")
                    with col3:
                        if st.button("Request More Info", key=f"info_ins_{selected_id}"):
                            st.info(f"Request for additional information has been sent.")
                
                elif policy_details['status'] == "Active":
                    # Claims management
                    st.write("#### Claims History")
                    
                    # Generate sample claims data
                    has_claims = random.choice([True, False])
                    
                    if has_claims:
                        claims = [
                            {"claim_id": f"CL-{selected_id}-001", "date": "2025-04-10", "reason": "Flood damage", 
                             "amount": round(policy_details['coverage_amount'] * 0.3), "status": "Approved"},
                            {"claim_id": f"CL-{selected_id}-002", "date": "2025-05-20", "reason": "Pest infestation", 
                             "amount": round(policy_details['coverage_amount'] * 0.15), "status": "Under Review"}
                        ]
                        
                        claims_df = pd.DataFrame(claims)
                        st.dataframe(claims_df)
                        
                        # Claims analysis
                        total_claimed = sum(claim["amount"] for claim in claims)
                        remaining_coverage = policy_details['coverage_amount'] - total_claimed
                        
                        st.write(f"**Total Claimed:** Rs. {total_claimed:,} ({total_claimed/policy_details['coverage_amount']*100:.1f}% of coverage)")
                        st.write(f"**Remaining Coverage:** Rs. {remaining_coverage:,}")
                    else:
                        st.info("No claims have been filed for this policy.")
                
                elif policy_details['status'] == "Expired":
                    if st.button("Renew Policy", key=f"renew_{selected_id}"):
                        st.success(f"Renewal process initiated for policy {selected_id}.")
        else:
            st.info("No insurance policies match your filters.")
        
        # Insurance analytics
        st.subheader("Insurance Portfolio Analytics")
        
        # Portfolio summary
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            active_policies = sum(1 for policy in insurance_policies if policy["status"] == "Active")
            st.metric("Active Policies", f"{active_policies}")
        with col2:
            total_coverage = sum(policy["coverage_amount"] for policy in insurance_policies if policy["status"] == "Active")
            st.metric("Total Coverage", f"Rs. {total_coverage:,}")
        with col3:
            total_premium = sum(policy["premium"] for policy in insurance_policies if policy["status"] == "Active")
            st.metric("Premium Income", f"Rs. {total_premium:,}")
        with col4:
            premium_ratio = (total_premium / total_coverage) * 100 if total_coverage > 0 else 0
            st.metric("Premium Ratio", f"{premium_ratio:.1f}%")
        
        # Risk analysis visualization
        st.write("#### Risk Distribution Analysis")
        
        # Create risk analysis chart
        risk_data = pd.DataFrame(insurance_policies)
        risk_by_crop = risk_data.groupby(['crop_type', 'risk_level']).size().reset_index(name='count')
        
        fig = px.bar(risk_by_crop, x='crop_type', y='count', color='risk_level',
                   title='Risk Distribution by Crop Type',
                   labels={'crop_type': 'Crop Type', 'count': 'Number of Policies', 'risk_level': 'Risk Level'})
        st.plotly_chart(fig, use_container_width=True)
        
    else:
        # Farmer view - their own insurance
        st.write("Manage your crop insurance policies and claims")
        
        # Insurance summary for farmers
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Active Policies", "1")
        with col2:
            st.metric("Total Coverage", "Rs. 1,500,000")
        with col3:
            st.metric("Annual Premium", "Rs. 75,000")
        
        # Active insurance policy
        st.subheader("Your Active Insurance")
        
        # Sample active policy
        active_policy = {
            "policy_id": "INS2025-001", 
            "crop_type": "Rice", 
            "area_hectares": 12.5, 
            "coverage_amount": 1500000, 
            "premium": 75000, 
            "start_date": "2025-02-15", 
            "end_date": "2025-08-15",
            "status": "Active"
        }
        
        st.write(f"**Policy ID:** {active_policy['policy_id']}")
        st.write(f"**Crop Type:** {active_policy['crop_type']}")
        st.write(f"**Insured Area:** {active_policy['area_hectares']} hectares")
        st.write(f"**Coverage Amount:** Rs. {active_policy['coverage_amount']:,}")
        st.write(f"**Premium Paid:** Rs. {active_policy['premium']:,}")
        st.write(f"**Coverage Period:** {active_policy['start_date']} to {active_policy['end_date']}")
        
        # Policy validity
        days_remaining = (datetime.strptime(active_policy['end_date'], "%Y-%m-%d") - datetime.now()).days
        st.progress(max(0, days_remaining) / 180)  # Assuming 6-month policy (180 days)
        st.write(f"**Days Remaining:** {max(0, days_remaining)} days")
        
        # Claims section
        st.subheader("File Insurance Claim")
        
        with st.form("insurance_claim_form"):
            incident_date = st.date_input("Date of Incident", datetime.now())
            damage_type = st.selectbox("Type of Damage", ["Flood", "Drought", "Pest Infestation", "Disease", "Fire", "Wind", "Other"])
            
            if damage_type == "Other":
                damage_desc = st.text_input("Specify Damage Type")
            
            affected_area = st.number_input("Affected Area (hectares)", min_value=0.1, max_value=active_policy['area_hectares'], value=1.0, step=0.1)
            damage_percentage = st.slider("Estimated Damage (%)", 0, 100, 50)
            
            claim_amount = active_policy['coverage_amount'] * (affected_area / active_policy['area_hectares']) * (damage_percentage / 100)
            st.write(f"**Estimated Claim Amount:** Rs. {claim_amount:,.2f}")
            
            description = st.text_area("Detailed Description of Damage")
            
            # Document upload
            st.write("##### Supporting Documentation")
            st.info("Photo evidence, damage assessment reports, and other supporting documents would be uploaded here.")
            
            submitted = st.form_submit_button("Submit Claim")
            
            if submitted:
                if description and affected_area > 0 and damage_percentage > 0:
                    st.success("Your insurance claim has been submitted successfully!")
                else:
                    st.error("Please fill in all required fields.")
    
    # Insurance application section (for farmers)
    if st.session_state.user_role == "Land Owner/Farmer":
        st.subheader("Apply for New Crop Insurance")
        
        with st.form("insurance_application_form"):
            crop_type = st.selectbox("Crop Type", ["Rice", "Tea", "Vegetables", "Fruits", "Coconut", "Spices", "Other"])
            
            if crop_type == "Other":
                other_crop = st.text_input("Specify Crop Type")
            
            area = st.number_input("Area to Insure (hectares)", min_value=0.1, value=5.0, step=0.1)
            
            # Calculate estimated value and premium
            if crop_type == "Rice":
                value_per_hectare = 120000
            elif crop_type == "Tea":
                value_per_hectare = 140000
            elif crop_type == "Vegetables":
                value_per_hectare = 180000
            elif crop_type == "Fruits":
                value_per_hectare = 150000
            elif crop_type == "Coconut":
                value_per_hectare = 160000
            elif crop_type == "Spices":
                value_per_hectare = 250000
            else:
                value_per_hectare = 130000
            
            estimated_value = area * value_per_hectare
            st.write(f"**Estimated Crop Value:** Rs. {estimated_value:,.2f}")
            
            coverage_percentage = st.slider("Coverage Percentage", 50, 100, 80)
            coverage_amount = estimated_value * (coverage_percentage / 100)
            st.write(f"**Coverage Amount:** Rs. {coverage_amount:,.2f}")
            
            premium_rate = st.slider("Premium Rate (%)", 3.0, 8.0, 5.0, 0.1)
            premium_amount = coverage_amount * (premium_rate / 100)
            st.write(f"**Premium Amount:** Rs. {premium_amount:,.2f}")
            
            coverage_period = st.selectbox("Coverage Period", [3, 4, 6, 12], index=2)
            st.write(f"**Coverage Period:** {coverage_period} months")
            
            risk_factors = st.multiselect("Known Risk Factors", 
                                        ["Flood Prone Area", "Drought History", "Pest Issues", "Disease History", "Wind Damage Risk"])
            
            farm_details = st.text_area("Additional Farm Details")
            
            submitted = st.form_submit_button("Apply for Insurance")
            
            if submitted:
                if crop_type and area > 0:
                    st.success("Your insurance application has been submitted successfully!")
                else:
                    st.error("Please fill in all required fields.")

def render_contract_management():
    st.subheader("Agricultural Contract Management")
    
    # Different views based on user role
    if st.session_state.user_role == "Land Owner/Farmer":
        # For farmers - their own contracts
        st.write("Manage your agricultural contracts and agreements")
        
        # Tabs for different contract types
        tab1, tab2, tab3 = st.tabs(["Sales Contracts", "Land Lease Agreements", "Contract Templates"])
        
        with tab1:
            render_sales_contracts()
        
        with tab2:
            render_lease_agreements()
        
        with tab3:
            render_contract_templates()
    else:
        # For financial institutions - overview of contracts they finance
        st.write("Manage and review agricultural contracts in your portfolio")
        
        # Contract filter options
        col1, col2, col3 = st.columns(3)
        with col1:
            status_filter = st.selectbox("Filter by Status", 
                                       ["All", "Active", "Completed", "Under Review", "Terminated"])
        with col2:
            type_filter = st.selectbox("Contract Type", 
                                     ["All", "Sales", "Purchase", "Lease", "Processing", "Distribution"])
        with col3:
            party_filter = st.text_input("Search by Party Name")
        
        # Sample contract data
        contract_data = [
            {"id": "CON2025-001", "type": "Sales", "farmer": "Northern Rice Farm", "buyer": "Central Processing Ltd", 
             "product": "Rice", "quantity": "50 tons", "value": 3750000, "start_date": "2025-03-10", 
             "end_date": "2025-09-10", "status": "Active", "payment_terms": "50% advance, 50% on delivery"},
            
            {"id": "CON2025-002", "type": "Lease", "farmer": "Eastern Vegetable Growers", "buyer": "Southern Land Holdings", 
             "product": "Land Lease", "quantity": "10 hectares", "value": 500000, "start_date": "2025-01-15", 
             "end_date": "2026-01-15", "status": "Active", "payment_terms": "Quarterly payments"},
            
            {"id": "CON2025-003", "type": "Purchase", "farmer": "Central Fruit Plantation", "buyer": "Western Markets", 
             "product": "Mangoes", "quantity": "15 tons", "value": 1200000, "start_date": "2025-04-01", 
             "end_date": "2025-08-01", "status": "Under Review", "payment_terms": "Payment on delivery"},
            
            {"id": "CON2025-004", "type": "Processing", "farmer": "Southern Coconut Farm", "buyer": "Tropical Products Inc.", 
             "product": "Coconut", "quantity": "25 tons", "value": 1875000, "start_date": "2025-03-20", 
             "end_date": "2025-06-20", "status": "Active", "payment_terms": "Monthly processing fees"},
            
            {"id": "CON2025-005", "type": "Distribution", "farmer": "Western Spice Cooperative", "buyer": "Global Spice Traders", 
             "product": "Cinnamon", "quantity": "5 tons", "value": 4250000, "start_date": "2025-02-15", 
             "end_date": "2025-08-15", "status": "Completed", "payment_terms": "30% advance, 70% on delivery"},
            
            {"id": "CON2025-006", "type": "Sales", "farmer": "Northern Tea Estate", "buyer": "Tea Exports Ltd", 
             "product": "Tea", "quantity": "12 tons", "value": 6600000, "start_date": "2025-01-10", 
             "end_date": "2025-07-10", "status": "Active", "payment_terms": "Monthly delivery payments"}
        ]
        
        # Apply filters
        filtered_contracts = contract_data
        if status_filter != "All":
            filtered_contracts = [contract for contract in filtered_contracts if contract["status"] == status_filter]
        if type_filter != "All":
            filtered_contracts = [contract for contract in filtered_contracts if contract["type"] == type_filter]
        if party_filter:
            filtered_contracts = [contract for contract in filtered_contracts if 
                                party_filter.lower() in contract["farmer"].lower() or 
                                party_filter.lower() in contract["buyer"].lower()]
        
        # Display contracts
        if filtered_contracts:
            # Create DataFrame for display
            contracts_df = pd.DataFrame(filtered_contracts)
            st.dataframe(contracts_df)
            
            # Contract details section
            st.subheader("Contract Details")
            
            selected_contract = st.selectbox("Select a contract to review", 
                                           [f"{contract['id']} - {contract['farmer']} & {contract['buyer']} ({contract['product']})" 
                                            for contract in filtered_contracts])
            
            # Get the selected contract ID
            selected_id = selected_contract.split(" - ")[0]
            contract_details = next((item for item in filtered_contracts if item["id"] == selected_id), None)
            
            if contract_details:
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**Contract ID:** {contract_details['id']}")
                    st.write(f"**Type:** {contract_details['type']} Contract")
                    st.write(f"**Farmer/Seller:** {contract_details['farmer']}")
                    st.write(f"**Buyer/Lessee:** {contract_details['buyer']}")
                    st.write(f"**Product/Service:** {contract_details['product']}")
                    st.write(f"**Quantity:** {contract_details['quantity']}")
                
                with col2:
                    st.write(f"**Contract Value:** Rs. {contract_details['value']:,}")
                    st.write(f"**Start Date:** {contract_details['start_date']}")
                    st.write(f"**End Date:** {contract_details['end_date']}")
                    st.write(f"**Payment Terms:** {contract_details['payment_terms']}")
                    
                    # Status with different colors
                    if contract_details['status'] == "Active":
                        st.success(f"**Status:** {contract_details['status']}")
                    elif contract_details['status'] == "Under Review":
                        st.warning(f"**Status:** {contract_details['status']}")
                    elif contract_details['status'] == "Completed":
                        st.info(f"**Status:** {contract_details['status']}")
                    elif contract_details['status'] == "Terminated":
                        st.error(f"**Status:** {contract_details['status']}")
                    else:
                        st.write(f"**Status:** {contract_details['status']}")
                
                # Contract document
                st.subheader("Contract Document")
                st.info("Contract document preview would be displayed here.")
                
                # Contract management
                st.subheader("Contract Management")
                
                # Different actions based on status
                if contract_details['status'] == "Under Review":
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        if st.button("Approve Contract"):
                            st.success(f"Contract {selected_id} has been approved.")
                    with col2:
                        if st.button("Request Changes"):
                            st.warning(f"Change requests sent for contract {selected_id}.")
                    with col3:
                        if st.button("Reject Contract"):
                            st.error(f"Contract {selected_id} has been rejected.")
                
                elif contract_details['status'] == "Active":
                    col1, col2 = st.columns(2)
                    with col1:
                        if st.button("Track Deliveries"):
                            st.info("Delivery tracking information would be shown here.")
                    with col2:
                        if st.button("Track Payments"):
                            st.info("Payment tracking information would be shown here.")
                
                # Contract performance
                if contract_details['status'] in ["Active", "Completed"]:
                    st.subheader("Contract Performance")
                    
                    # Generate random performance metrics for demo
                    completion_percentage = random.randint(0, 100) if contract_details['status'] == "Active" else 100
                    on_time_delivery = random.randint(70, 100)
                    quality_rating = random.randint(3, 5)
                    payment_compliance = random.randint(80, 100)
                    
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Completion", f"{completion_percentage}%")
                    with col2:
                        st.metric("On-time Delivery", f"{on_time_delivery}%")
                    with col3:
                        st.metric("Quality Rating", f"{quality_rating}/5")
                    with col4:
                        st.metric("Payment Compliance", f"{payment_compliance}%")
        else:
            st.info("No contracts match your filters.")
        
        # Contract analytics
        st.subheader("Contract Analytics")
        
        # Portfolio overview
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            active_contracts = sum(1 for contract in contract_data if contract["status"] == "Active")
            st.metric("Active Contracts", f"{active_contracts}")
        with col2:
            total_value = sum(contract["value"] for contract in contract_data if contract["status"] == "Active")
            st.metric("Active Contract Value", f"Rs. {total_value:,}")
        with col3:
            avg_duration = np.mean([(datetime.strptime(contract["end_date"], "%Y-%m-%d") - 
                                   datetime.strptime(contract["start_date"], "%Y-%m-%d")).days
                                  for contract in contract_data]) / 30  # Convert to months
            st.metric("Avg. Duration", f"{avg_duration:.1f} months")
        with col4:
            completed_contracts = sum(1 for contract in contract_data if contract["status"] == "Completed")
            st.metric("Completed Contracts", f"{completed_contracts}")
        
        # Contract distribution visualization
        col1, col2 = st.columns(2)
        
        with col1:
            # Distribution by contract type
            contract_type_df = pd.DataFrame(contract_data)
            type_counts = contract_type_df['type'].value_counts().reset_index()
            type_counts.columns = ['Contract Type', 'Count']
            
            fig = px.pie(type_counts, values='Count', names='Contract Type', title='Contract Distribution by Type')
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Distribution by product
            product_df = pd.DataFrame(contract_data)
            product_counts = product_df['product'].value_counts().reset_index()
            product_counts.columns = ['Product', 'Count']
            
            fig = px.pie(product_counts, values='Count', names='Product', title='Contract Distribution by Product')
            st.plotly_chart(fig, use_container_width=True)

def render_sales_contracts():
    st.write("Manage your crop sales agreements")
    
    # Current sales contracts
    st.subheader("Current Sales Agreements")
    
    # Sample contracts for the farmer
    sales_contracts = [
        {"id": "CON2025-001", "buyer": "Central Processing Ltd", "product": "Rice", 
         "quantity": "50 tons", "price": "Rs. 75,000/ton", "total_value": "Rs. 3,750,000", 
         "delivery_schedule": "Monthly (10 tons)", "start_date": "2025-03-10", "end_date": "2025-09-10", 
         "status": "Active", "payments_received": "Rs. 1,875,000", "deliveries_completed": "20 tons"}
    ]
    
    if sales_contracts:
        for contract in sales_contracts:
            with st.expander(f"{contract['id']} - {contract['product']} with {contract['buyer']}"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**Product:** {contract['product']}")
                    st.write(f"**Quantity:** {contract['quantity']}")
                    st.write(f"**Price:** {contract['price']}")
                    st.write(f"**Total Value:** {contract['total_value']}")
                    st.write(f"**Delivery Schedule:** {contract['delivery_schedule']}")
                
                with col2:
                    st.write(f"**Start Date:** {contract['start_date']}")
                    st.write(f"**End Date:** {contract['end_date']}")
                    st.write(f"**Status:** {contract['status']}")
                    st.write(f"**Payments Received:** {contract['payments_received']}")
                    st.write(f"**Deliveries Completed:** {contract['deliveries_completed']}")
                
                # Contract progress
                st.write("##### Contract Progress")
                
                # Calculate progress percentages
                quantity_parts = contract['quantity'].split()
                total_quantity = float(quantity_parts[0])
                delivered_quantity = float(contract['deliveries_completed'].split()[0])
                delivery_progress = delivered_quantity / total_quantity
                
                payment_received = float(contract['payments_received'].replace("Rs. ", "").replace(",", ""))
                total_value = float(contract['total_value'].replace("Rs. ", "").replace(",", ""))
                payment_progress = payment_received / total_value
                
                col1, col2 = st.columns(2)
                with col1:
                    st.write("**Delivery Progress:**")
                    st.progress(delivery_progress)
                    st.write(f"{delivery_progress*100:.1f}% delivered")
                
                with col2:
                    st.write("**Payment Progress:**")
                    st.progress(payment_progress)
                    st.write(f"{payment_progress*100:.1f}% received")
                
                # Contract actions
                col1, col2, col3 = st.columns(3)
                with col1:
                    if st.button("Record Delivery", key=f"delivery_{contract['id']}"):
                        st.success("Delivery recorded successfully!")
                with col2:
                    if st.button("Record Payment", key=f"payment_{contract['id']}"):
                        st.success("Payment recorded successfully!")
                with col3:
                    if st.button("View Full Contract", key=f"view_{contract['id']}"):
                        st.info("Contract document would be displayed here.")
    else:
        st.info("You don't have any active sales contracts.")
    
    # Create new contract
    st.subheader("Create New Sales Contract")
    
    with st.form("sales_contract_form"):
        buyer_name = st.text_input("Buyer Name")
        product = st.selectbox("Product", ["Rice", "Vegetables", "Fruits", "Coconut", "Spices", "Tea"])
        quantity = st.number_input("Quantity (tons)", min_value=1, value=10)
        price_per_unit = st.number_input("Price per ton (LKR)", min_value=1000, value=75000, step=1000)
        
        total_value = quantity * price_per_unit
        st.write(f"**Total Contract Value:** Rs. {total_value:,}")
        
        delivery_schedule = st.selectbox("Delivery Schedule", ["One-time", "Weekly", "Bi-weekly", "Monthly", "Quarterly"])
        contract_duration = st.selectbox("Contract Duration", [1, 3, 6, 12], index=2)
        
        start_date = st.date_input("Start Date")
        end_date = start_date + timedelta(days=30 * contract_duration)
        st.write(f"**End Date:** {end_date.strftime('%Y-%m-%d')}")
        
        payment_terms = st.selectbox("Payment Terms", 
                                   ["Full payment on delivery", 
                                    "50% advance, 50% on delivery", 
                                    "30% advance, 70% on delivery",
                                    "Payment after each delivery",
                                    "Custom"])
        
        if payment_terms == "Custom":
            custom_terms = st.text_area("Specify Custom Payment Terms")
        
        quality_standards = st.text_area("Quality Standards")
        
        additional_terms = st.text_area("Additional Terms and Conditions")
        
        submitted = st.form_submit_button("Create Contract")
        
        if submitted:
            if buyer_name and quantity > 0 and price_per_unit > 0:
                st.success("Contract created successfully! It has been sent to the buyer for review.")
            else:
                st.error("Please fill in all required fields.")

def render_lease_agreements():
    st.write("Manage your land lease agreements")
    
    # Current lease agreements
    st.subheader("Current Lease Agreements")
    
    # Sample lease agreements
    lease_agreements = [
        {"id": "LEASE2025-001", "lessee": "Southern Land Holdings", "area": "10 hectares", 
         "location": "Eastern District", "annual_rent": "Rs. 500,000", "lease_term": "1 year", 
         "start_date": "2025-01-15", "end_date": "2026-01-15", "payment_frequency": "Quarterly",
         "status": "Active", "last_payment_date": "2025-04-15"}
    ]
    
    if lease_agreements:
        for lease in lease_agreements:
            with st.expander(f"{lease['id']} - {lease['area']} to {lease['lessee']}"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**Leased Area:** {lease['area']}")
                    st.write(f"**Location:** {lease['location']}")
                    st.write(f"**Annual Rent:** {lease['annual_rent']}")
                    st.write(f"**Lease Term:** {lease['lease_term']}")
                    st.write(f"**Payment Frequency:** {lease['payment_frequency']}")
                
                with col2:
                    st.write(f"**Start Date:** {lease['start_date']}")
                    st.write(f"**End Date:** {lease['end_date']}")
                    st.write(f"**Status:** {lease['status']}")
                    st.write(f"**Last Payment Date:** {lease['last_payment_date']}")
                
                # Lease progress
                st.write("##### Lease Progress")
                
                # Calculate lease progress
                start_date = datetime.strptime(lease['start_date'], "%Y-%m-%d")
                end_date = datetime.strptime(lease['end_date'], "%Y-%m-%d")
                total_days = (end_date - start_date).days
                days_elapsed = (datetime.now() - start_date).days
                progress = min(1.0, max(0.0, days_elapsed / total_days))
                
                st.progress(progress)
                st.write(f"Lease Period: {progress*100:.1f}% completed")
                
                # Days remaining
                days_remaining = max(0, (end_date - datetime.now()).days)
                st.write(f"**Days Remaining:** {days_remaining} days")
                
                # Lease actions
                col1, col2, col3 = st.columns(3)
                with col1:
                    if st.button("Record Payment", key=f"payment_{lease['id']}"):
                        st.success("Payment recorded successfully!")
                with col2:
                    if st.button("View Terms", key=f"terms_{lease['id']}"):
                        st.info("Lease terms document would be displayed here.")
                with col3:
                    if st.button("Contact Lessee", key=f"contact_{lease['id']}"):
                        st.info(f"Contact information for {lease['lessee']} would be displayed here.")
    else:
        st.info("You don't have any active lease agreements.")
    
    # Create new lease agreement
    st.subheader("Create New Lease Agreement")
    
    with st.form("lease_agreement_form"):
        lessee_name = st.text_input("Lessee Name")
        area = st.number_input("Area (hectares)", min_value=0.1, value=5.0, step=0.1)
        location = st.text_input("Location")
        
        annual_rent = st.number_input("Annual Rent (LKR)", min_value=10000, value=500000, step=10000)
        lease_term = st.selectbox("Lease Term", [1, 2, 3, 5, 10], index=0)
        payment_frequency = st.selectbox("Payment Frequency", ["Monthly", "Quarterly", "Semi-annually", "Annually"])
        
        start_date = st.date_input("Start Date")
        end_date = start_date + timedelta(days=365 * lease_term)
        st.write(f"**End Date:** {end_date.strftime('%Y-%m-%d')}")
        
        land_use = st.selectbox("Permitted Land Use", 
                              ["Agriculture - General", "Rice Cultivation", "Vegetable Farming", 
                               "Fruit Orchard", "Tea Plantation", "Mixed Farming"])
        
        restrictions = st.multiselect("Use Restrictions", 
                                    ["No permanent structures", "No tree cutting", "No chemical fertilizers", 
                                     "Water conservation required", "Soil protection measures required"])
        
        additional_terms = st.text_area("Additional Terms and Conditions")
        
        submitted = st.form_submit_button("Create Lease Agreement")
        
        if submitted:
            if lessee_name and area > 0 and annual_rent > 0:
                st.success("Lease agreement created successfully! It has been sent to the lessee for review.")
            else:
                st.error("Please fill in all required fields.")

def render_contract_templates():
    st.write("Access and customize agricultural contract templates")
    
    # Template categories
    template_categories = ["Sales Contracts", "Purchase Agreements", "Land Lease", "Equipment Lease", 
                         "Labor Contracts", "Storage Agreements", "Distribution Agreements"]
    
    selected_category = st.selectbox("Select Template Category", template_categories)
    
    # Sample templates based on category
    if selected_category == "Sales Contracts":
        templates = ["Standard Crop Sales Contract", "Premium Crop Sales Contract", "Organic Produce Contract", 
                    "Export Sales Agreement", "Long-term Supply Agreement"]
    elif selected_category == "Land Lease":
        templates = ["Standard Agricultural Land Lease", "Sharecropping Agreement", "Land Development Lease", 
                    "Seasonal Land Lease", "Multi-year Farming Lease"]
    else:
        templates = ["Standard Template", "Comprehensive Template", "Simplified Template"]
    
    selected_template = st.selectbox(f"Select {selected_category} Template", templates)
    
    # Template preview
    st.subheader("Template Preview")
    st.info(f"Preview of {selected_template} would be displayed here.")
    
    # Template customization
    st.subheader("Customize Template")
    
    st.write("##### Basic Information")
    col1, col2 = st.columns(2)
    with col1:
        your_name = st.text_input("Your Name/Company")
        counterparty = st.text_input("Counterparty Name")
    with col2:
        contract_date = st.date_input("Contract Date")
        contract_term = st.number_input("Contract Term (months)", min_value=1, value=6)
    
    st.write("##### Contract Details")
    details = st.text_area("Contract Specific Details")
    
    # Template actions
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("Generate Contract"):
            if your_name and counterparty:
                st.success("Contract generated successfully!")
            else:
                st.error("Please fill in required fields.")
    with col2:
        if st.button("Download Template"):
            st.info("Template download would start here.")
    with col3:
        if st.button("Save to Library"):
            st.success("Template saved to your library.")

def render_financial_planning():
    st.subheader("Financial Planning Tools")
    
    # Different tools based on user role
    if st.session_state.user_role == "Land Owner/Farmer":
        # For farmers - personal financial planning
        st.write("Plan your agricultural finances and investments")
        
        # Financial planning tabs
        tab1, tab2, tab3, tab4 = st.tabs(["Farm Budget", "Cash Flow Forecast", "Loan Calculator", "Investment Analysis"])
        
        with tab1:
            render_farm_budget()
        
        with tab2:
            render_cash_flow()
        
        with tab3:
            render_loan_calculator()
        
        with tab4:
            render_investment_calculator()
    else:
        # For financial institutions - client financial planning
        st.write("Assist clients with agricultural financial planning")
        
        # Client selection
        client_list = ["Northern Rice Farm", "Eastern Vegetable Growers", "Western Spice Cooperative", 
                      "Southern Coconut Farm", "Central Tea Estate"]
        selected_client = st.selectbox("Select Client", client_list)
        
        # Financial planning tabs for clients
        tab1, tab2, tab3, tab4 = st.tabs(["Budget Analysis", "Cash Flow Projection", "Loan Planning", "Investment Planning"])
        
        with tab1:
            render_client_budget(selected_client)
        
        with tab2:
            render_client_cash_flow(selected_client)
        
        with tab3:
            render_loan_calculator()
        
        with tab4:
            render_investment_calculator()

def render_farm_budget():
    st.write("Create and manage your farm budget")
    
    # Sample year selection
    year = st.selectbox("Budget Year", [2025, 2026, 2027])
    crop = st.selectbox("Crop Type", ["Rice", "Vegetables", "Fruits", "Coconut", "Tea", "Spices", "Mixed Farming"])
    
    # Sample farm size
    farm_size = st.number_input("Farm Size (hectares)", min_value=0.1, value=5.0, step=0.1)
    
    # Budget sections
    st.write("### Income Sources")
    
    # Income entries
    with st.expander("Crop Sales"):
        expected_yield = st.number_input("Expected Yield (tons/hectare)", min_value=0.1, value=4.5, step=0.1)
        expected_price = st.number_input("Expected Price (LKR/ton)", min_value=1000, value=75000, step=1000)
        total_yield = expected_yield * farm_size
        total_income = total_yield * expected_price
        
        st.write(f"**Total Estimated Yield:** {total_yield:.2f} tons")
        st.write(f"**Total Estimated Income:** Rs. {total_income:,.2f}")
    
    with st.expander("Other Income"):
        subsidy_income = st.number_input("Government Subsidies", min_value=0, value=25000, step=1000)
        rental_income = st.number_input("Equipment/Land Rental Income", min_value=0, value=0, step=1000)
        other_income = st.number_input("Other Farm Income", min_value=0, value=0, step=1000)
        
        total_other_income = subsidy_income + rental_income + other_income
        st.write(f"**Total Other Income:** Rs. {total_other_income:,.2f}")
    
    total_farm_income = total_income + total_other_income
    
    # Expense entries
    st.write("### Expenses")
    
    with st.expander("Seed/Planting Materials"):
        seed_cost_per_hectare = st.number_input("Seed/Planting Cost (LKR/hectare)", min_value=0, value=15000, step=1000)
        total_seed_cost = seed_cost_per_hectare * farm_size
        st.write(f"**Total Seed/Planting Cost:** Rs. {total_seed_cost:,.2f}")
    
    with st.expander("Fertilizers"):
        fertilizer_cost_per_hectare = st.number_input("Fertilizer Cost (LKR/hectare)", min_value=0, value=35000, step=1000)
        total_fertilizer_cost = fertilizer_cost_per_hectare * farm_size
        st.write(f"**Total Fertilizer Cost:** Rs. {total_fertilizer_cost:,.2f}")
    
    with st.expander("Pesticides/Herbicides"):
        chemical_cost_per_hectare = st.number_input("Pesticide/Herbicide Cost (LKR/hectare)", min_value=0, value=18000, step=1000)
        total_chemical_cost = chemical_cost_per_hectare * farm_size
        st.write(f"**Total Pesticide/Herbicide Cost:** Rs. {total_chemical_cost:,.2f}")
    
    with st.expander("Labor"):
        labor_cost_per_hectare = st.number_input("Labor Cost (LKR/hectare)", min_value=0, value=45000, step=1000)
        total_labor_cost = labor_cost_per_hectare * farm_size
        st.write(f"**Total Labor Cost:** Rs. {total_labor_cost:,.2f}")
    
    with st.expander("Equipment and Machinery"):
        equipment_cost = st.number_input("Equipment Rental/Maintenance", min_value=0, value=30000, step=1000)
        fuel_cost = st.number_input("Fuel and Oil", min_value=0, value=20000, step=1000)
        total_equipment_cost = equipment_cost + fuel_cost
        st.write(f"**Total Equipment and Machinery Cost:** Rs. {total_equipment_cost:,.2f}")
    
    with st.expander("Irrigation"):
        irrigation_cost_per_hectare = st.number_input("Irrigation Cost (LKR/hectare)", min_value=0, value=12000, step=1000)
        total_irrigation_cost = irrigation_cost_per_hectare * farm_size
        st.write(f"**Total Irrigation Cost:** Rs. {total_irrigation_cost:,.2f}")
    
    with st.expander("Land Costs"):
        land_rent = st.number_input("Land Rent (if applicable)", min_value=0, value=0, step=1000)
        land_tax = st.number_input("Land Tax/Fees", min_value=0, value=5000, step=1000)
        total_land_cost = land_rent + land_tax
        st.write(f"**Total Land Cost:** Rs. {total_land_cost:,.2f}")
    
    with st.expander("Marketing and Transportation"):
        marketing_cost = st.number_input("Marketing", min_value=0, value=5000, step=1000)
        transport_cost = st.number_input("Transportation", min_value=0, value=15000, step=1000)
        total_marketing_transport = marketing_cost + transport_cost
        st.write(f"**Total Marketing and Transportation Cost:** Rs. {total_marketing_transport:,.2f}")
    
    with st.expander("Other Expenses"):
        insurance_cost = st.number_input("Insurance", min_value=0, value=10000, step=1000)
        utilities_cost = st.number_input("Utilities", min_value=0, value=8000, step=1000)
        misc_cost = st.number_input("Miscellaneous", min_value=0, value=10000, step=1000)
        total_other_expenses = insurance_cost + utilities_cost + misc_cost
        st.write(f"**Total Other Expenses:** Rs. {total_other_expenses:,.2f}")
    
    # Total expenses
    total_expenses = (total_seed_cost + total_fertilizer_cost + total_chemical_cost + 
                     total_labor_cost + total_equipment_cost + total_irrigation_cost + 
                     total_land_cost + total_marketing_transport + total_other_expenses)
    
    # Budget summary
    st.write("### Budget Summary")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Income", f"Rs. {total_farm_income:,.2f}")
    with col2:
        st.metric("Total Expenses", f"Rs. {total_expenses:,.2f}")
    with col3:
        net_profit = total_farm_income - total_expenses
        st.metric("Net Profit", f"Rs. {net_profit:,.2f}", 
                delta=f"{(net_profit/total_farm_income*100):.1f}% margin" if total_farm_income > 0 else "N/A")
    
    # Budget visualization
    st.write("### Budget Visualization")
    
    # Create expense categories and values for chart
    expense_categories = [
        "Seeds/Planting", "Fertilizers", "Pesticides/Herbicides", "Labor", 
        "Equipment", "Irrigation", "Land Costs", "Marketing/Transport", "Other"
    ]
    
    expense_values = [
        total_seed_cost, total_fertilizer_cost, total_chemical_cost, total_labor_cost,
        total_equipment_cost, total_irrigation_cost, total_land_cost, 
        total_marketing_transport, total_other_expenses
    ]
    
    # Create expense breakdown chart
    expense_df = pd.DataFrame({
        'Category': expense_categories,
        'Amount': expense_values
    })
    
    fig = px.pie(expense_df, values='Amount', names='Category', title='Expense Breakdown')
    st.plotly_chart(fig, use_container_width=True)
    
    # Income vs. Expense comparison
    income_expense_df = pd.DataFrame({
        'Category': ['Income', 'Expenses'],
        'Amount': [total_farm_income, total_expenses]
    })
    
    fig = px.bar(income_expense_df, x='Category', y='Amount', title='Income vs. Expenses',
               labels={'Amount': 'Amount (LKR)', 'Category': ''})
    st.plotly_chart(fig, use_container_width=True)
    
    # Budget actions
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Save Budget"):
            st.success("Farm budget saved successfully!")
    with col2:
        if st.button("Export Budget"):
            st.info("Budget export would start here.")

def render_cash_flow():
    st.write("Forecast your farm cash flow")
    
    # Time period selection
    period = st.selectbox("Forecast Period", ["3 months", "6 months", "1 year"])
    start_month = st.selectbox("Starting Month", ["January", "February", "March", "April", "May", "June", 
                                                "July", "August", "September", "October", "November", "December"])
    
    # Number of months based on period selection
    if period == "3 months":
        num_months = 3
    elif period == "6 months":
        num_months = 6
    else:
        num_months = 12
    
    # Generate month labels
    months = ["January", "February", "March", "April", "May", "June", 
              "July", "August", "September", "October", "November", "December"]
    
    start_idx = months.index(start_month)
    forecast_months = []
    
    for i in range(num_months):
        month_idx = (start_idx + i) % 12
        forecast_months.append(months[month_idx])
    
    # Initial cash balance
    initial_balance = st.number_input("Initial Cash Balance (LKR)", min_value=0, value=100000, step=10000)
    
    # Generate sample cash flow data
    cash_flow_data = []
    
    # Get some inputs for cash flow projection
    st.write("### Income Sources")
    
    crop_sales_pattern = st.selectbox("Crop Sales Pattern", 
                                    ["Even throughout period", "One-time harvest", "Seasonal peaks"])
    
    other_income_monthly = st.number_input("Other Monthly Income (LKR)", min_value=0, value=10000, step=1000)
    
    st.write("### Expense Categories")
    
    planting_expenses = st.number_input("Planting Expenses (one-time, LKR)", min_value=0, value=75000, step=5000)
    planting_month = st.selectbox("Planting Expense Month", forecast_months)
    
    monthly_expenses = st.number_input("Regular Monthly Expenses (LKR)", min_value=0, value=25000, step=5000)
    
    harvest_expenses = st.number_input("Harvest Expenses (one-time, LKR)", min_value=0, value=50000, step=5000)
    harvest_month = st.selectbox("Harvest Expense Month", forecast_months)
    
    # Generate cash flow based on inputs
    running_balance = initial_balance
    
    for month in forecast_months:
        # Income calculation
        if crop_sales_pattern == "Even throughout period":
            crop_income = 50000  # Constant monthly income
        elif crop_sales_pattern == "One-time harvest":
            crop_income = 300000 if month == harvest_month else 0
        else:  # Seasonal peaks
            if forecast_months.index(month) % 3 == 0:  # Peak every 3 months
                crop_income = 100000
            else:
                crop_income = 25000
        
        total_income = crop_income + other_income_monthly
        
        # Expense calculation
        planting_cost = planting_expenses if month == planting_month else 0
        harvest_cost = harvest_expenses if month == harvest_month else 0
        total_expenses = monthly_expenses + planting_cost + harvest_cost
        
        # Net cash flow
        net_flow = total_income - total_expenses
        running_balance += net_flow
        
        cash_flow_data.append({
            "Month": month,
            "Income": total_income,
            "Expenses": total_expenses,
            "Net Cash Flow": net_flow,
            "Running Balance": running_balance
        })
    
    # Convert to DataFrame
    cf_df = pd.DataFrame(cash_flow_data)
    
    # Display cash flow table
    st.write("### Cash Flow Forecast")
    st.dataframe(cf_df)
    
    # Cash flow visualization
    st.write("### Cash Flow Chart")
    
    # Line chart
    fig = go.Figure()
    
    # Add income line
    fig.add_trace(go.Scatter(
        x=cf_df['Month'], 
        y=cf_df['Income'],
        mode='lines+markers',
        name='Income',
        line=dict(color='green')
    ))
    
    # Add expense line
    fig.add_trace(go.Scatter(
        x=cf_df['Month'], 
        y=cf_df['Expenses'],
        mode='lines+markers',
        name='Expenses',
        line=dict(color='red')
    ))
    
    # Add running balance line
    fig.add_trace(go.Scatter(
        x=cf_df['Month'], 
        y=cf_df['Running Balance'],
        mode='lines+markers',
        name='Running Balance',
        line=dict(color='blue')
    ))
    
    # Layout improvements
    fig.update_layout(
        title='Cash Flow Forecast',
        xaxis_title='Month',
        yaxis_title='Amount (LKR)',
        hovermode='x unified',
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Cash flow insights
    st.write("### Cash Flow Insights")
    
    min_balance = cf_df['Running Balance'].min()
    max_balance = cf_df['Running Balance'].max()
    end_balance = cf_df['Running Balance'].iloc[-1]
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Starting Balance", f"Rs. {initial_balance:,}")
    with col2:
        st.metric("Lowest Balance", f"Rs. {min_balance:,}")
    with col3:
        st.metric("Ending Balance", f"Rs. {end_balance:,}", 
                delta=f"Rs. {end_balance - initial_balance:,}")
    
    # Cash flow warnings and recommendations
    if min_balance < 0:
        st.warning(f"⚠️ Potential cash flow shortage detected! Your balance may fall below zero during {cf_df.loc[cf_df['Running Balance'] == min_balance, 'Month'].values[0]}.")
        st.write("**Recommendation:** Consider arranging for a short-term loan or credit line to cover the shortfall.")
    
    months_negative = cf_df.loc[cf_df['Net Cash Flow'] < 0, 'Month'].tolist()
    if months_negative:
        st.warning(f"⚠️ Negative cash flow expected in: {', '.join(months_negative)}")
    
    # Highest expense month
    highest_expense_month = cf_df.loc[cf_df['Expenses'] == cf_df['Expenses'].max(), 'Month'].values[0]
    st.info(f"ℹ️ Your highest expenses are expected in {highest_expense_month}. Plan accordingly.")
    
    # Cash flow actions
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Save Cash Flow Forecast"):
            st.success("Cash flow forecast saved successfully!")
    with col2:
        if st.button("Export Forecast"):
            st.info("Forecast export would start here.")

def render_loan_calculator():
    st.write("Calculate agricultural loan details and payment schedules")
    
    # Loan parameters
    loan_amount = st.number_input("Loan Amount (LKR)", min_value=10000, value=500000, step=10000)
    interest_rate = st.number_input("Annual Interest Rate (%)", min_value=1.0, max_value=30.0, value=10.0, step=0.1)
    loan_term_years = st.number_input("Loan Term (years)", min_value=1, max_value=30, value=3, step=1)
    
    # Payment frequency
    payment_frequency = st.selectbox("Payment Frequency", ["Monthly", "Quarterly", "Semi-annually", "Annually"])
    
    # Convert to monthly parameters
    if payment_frequency == "Monthly":
        payments_per_year = 12
    elif payment_frequency == "Quarterly":
        payments_per_year = 4
    elif payment_frequency == "Semi-annually":
        payments_per_year = 2
    else:  # Annually
        payments_per_year = 1
    
    total_payments = loan_term_years * payments_per_year
    periodic_interest_rate = interest_rate / 100 / payments_per_year
    
    # Calculate payment amount (PMT formula)
    payment_amount = loan_amount * (periodic_interest_rate * (1 + periodic_interest_rate) ** total_payments) / ((1 + periodic_interest_rate) ** total_payments - 1)
    
    # Display loan summary
    st.write("### Loan Summary")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Loan Amount", f"Rs. {loan_amount:,}")
    with col2:
        st.metric(f"{payment_frequency} Payment", f"Rs. {payment_amount:,.2f}")
    with col3:
        total_cost = payment_amount * total_payments
        st.metric("Total Cost", f"Rs. {total_cost:,.2f}")
    
    # Amortization schedule
    st.write("### Amortization Schedule")
    
    # Generate amortization schedule
    schedule = []
    balance = loan_amount
    
    for payment_number in range(1, total_payments + 1):
        interest_payment = balance * periodic_interest_rate
        principal_payment = payment_amount - interest_payment
        balance -= principal_payment
        
        # Ensure the final payment is accurate (rounding issues)
        if payment_number == total_payments:
            principal_payment += balance
            balance = 0
        
        schedule.append({
            "Payment Number": payment_number,
            "Payment Amount": payment_amount,
            "Principal": principal_payment,
            "Interest": interest_payment,
            "Remaining Balance": max(0, balance)
        })
    
    # Convert to DataFrame
    schedule_df = pd.DataFrame(schedule)
    
    # Display the first few payments
    st.write("#### Payment Schedule (first 5 payments)")
    st.dataframe(schedule_df.head())
    
    # Option to view full schedule
    if st.checkbox("View Full Payment Schedule"):
        st.dataframe(schedule_df)
    
    # Loan cost visualization
    st.write("### Loan Cost Visualization")
    
    # Calculate total interest
    total_interest = total_cost - loan_amount
    
    # Create pie chart
    cost_breakdown = pd.DataFrame({
        'Component': ['Principal', 'Interest'],
        'Amount': [loan_amount, total_interest]
    })
    
    fig = px.pie(cost_breakdown, values='Amount', names='Component', 
               title='Loan Cost Breakdown',
               color='Component', 
               color_discrete_map={'Principal': 'blue', 'Interest': 'red'})
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Principal vs. interest over time
    principal_paid = [0]
    interest_paid = [0]
    
    for payment in schedule:
        principal_paid.append(principal_paid[-1] + payment["Principal"])
        interest_paid.append(interest_paid[-1] + payment["Interest"])
    
    # Remove first element (initial 0 value)
    principal_paid = principal_paid[1:]
    interest_paid = interest_paid[1:]
    
    # Time periods for x-axis
    time_periods = list(range(1, total_payments + 1))
    
    # Create area chart
    fig = go.Figure()
    
    # Add principal area
    fig.add_trace(go.Scatter(
        x=time_periods, 
        y=principal_paid,
        name='Principal Paid',
        fill='tozeroy',
        line=dict(color='blue')
    ))
    
    # Add interest area
    fig.add_trace(go.Scatter(
        x=time_periods, 
        y=interest_paid,
        name='Interest Paid',
        fill='tozeroy',
        line=dict(color='red')
    ))
    
    # Layout improvements
    fig.update_layout(
        title='Cumulative Payments Over Time',
        xaxis_title=f'Payment Number',
        yaxis_title='Amount Paid (LKR)',
        hovermode='x unified',
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Loan calculator actions
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Save Calculation"):
            st.success("Loan calculation saved successfully!")
    with col2:
        if st.button("Export Schedule"):
            st.info("Amortization schedule export would start here.")

def render_investment_calculator():
    st.write("Analyze farm investments and return on investment")
    
    # Investment parameters
    st.write("### Investment Details")
    
    investment_type = st.selectbox("Investment Type", 
                                 ["Farm Equipment", "Land Purchase", "Infrastructure", "Irrigation System", 
                                  "Processing Facility", "Storage Facility", "Transportation"])
    
    investment_amount = st.number_input("Investment Amount (LKR)", min_value=10000, value=1000000, step=10000)
    investment_lifespan = st.number_input("Expected Lifespan (years)", min_value=1, value=10, step=1)
    
    # Financing method
    financing_method = st.selectbox("Financing Method", ["Cash/Savings", "Loan", "Combination"])
    
    if financing_method in ["Loan", "Combination"]:
        loan_percentage = st.slider("Loan Percentage", 0, 100, 50 if financing_method == "Combination" else 100)
        loan_interest = st.number_input("Loan Interest Rate (%)", min_value=1.0, max_value=30.0, value=10.0, step=0.1)
        loan_term = st.number_input("Loan Term (years)", min_value=1, value=5, step=1)
    else:
        loan_percentage = 0
        loan_interest = 0
        loan_term = 0
    
    # Expected benefits
    st.write("### Expected Benefits")
    
    benefit_type = st.selectbox("Primary Benefit Type", 
                              ["Increased Yield", "Reduced Costs", "Time Savings", "Quality Improvement", 
                               "New Revenue Stream", "Multiple Benefits"])
    
    if benefit_type == "Increased Yield":
        current_yield = st.number_input("Current Yield (tons/hectare)", min_value=0.1, value=4.0, step=0.1)
        expected_yield = st.number_input("Expected Yield After Investment (tons/hectare)", min_value=0.1, value=5.5, step=0.1)
        area_affected = st.number_input("Area Affected (hectares)", min_value=0.1, value=5.0, step=0.1)
        crop_price = st.number_input("Crop Price (LKR/ton)", min_value=1000, value=75000, step=1000)
        
        annual_benefit = (expected_yield - current_yield) * area_affected * crop_price
    
    elif benefit_type == "Reduced Costs":
        current_costs = st.number_input("Current Annual Costs (LKR)", min_value=0, value=500000, step=10000)
        expected_costs = st.number_input("Expected Annual Costs After Investment (LKR)", min_value=0, value=350000, step=10000)
        
        annual_benefit = current_costs - expected_costs
    
    elif benefit_type == "Time Savings":
        hours_saved = st.number_input("Hours Saved per Year", min_value=1, value=500, step=10)
        hourly_value = st.number_input("Value of Time (LKR/hour)", min_value=0, value=500, step=50)
        
        annual_benefit = hours_saved * hourly_value
    
    elif benefit_type == "Quality Improvement":
        current_price = st.number_input("Current Product Price (LKR/unit)", min_value=0, value=75000, step=1000)
        improved_price = st.number_input("Improved Product Price (LKR/unit)", min_value=0, value=90000, step=1000)
        annual_volume = st.number_input("Annual Production Volume (units)", min_value=1, value=25, step=1)
        
        annual_benefit = (improved_price - current_price) * annual_volume
    
    elif benefit_type == "New Revenue Stream":
        annual_benefit = st.number_input("Estimated Annual Revenue (LKR)", min_value=0, value=350000, step=10000)
    
    else:  # Multiple Benefits
        annual_benefit = st.number_input("Estimated Annual Benefit (LKR)", min_value=0, value=450000, step=10000)
    
    # Annual costs
    maintenance_cost = st.number_input("Annual Maintenance Cost (LKR)", min_value=0, value=round(investment_amount * 0.03), step=5000)
    operational_cost = st.number_input("Annual Operational Cost (LKR)", min_value=0, value=round(investment_amount * 0.05), step=5000)
    
    total_annual_cost = maintenance_cost + operational_cost
    
    # Loan repayment calculation if applicable
    annual_loan_payment = 0
    if loan_percentage > 0:
        loan_amount = investment_amount * (loan_percentage / 100)
        monthly_interest = loan_interest / 100 / 12
        total_payments = loan_term * 12
        
        # Calculate monthly payment
        monthly_payment = loan_amount * (monthly_interest * (1 + monthly_interest) ** total_payments) / ((1 + monthly_interest) ** total_payments - 1)
        annual_loan_payment = monthly_payment * 12
    
    # Net annual benefit
    net_annual_benefit = annual_benefit - total_annual_cost - annual_loan_payment
    
    # Calculate ROI and other metrics
    simple_roi = (net_annual_benefit / investment_amount) * 100
    payback_period = investment_amount / net_annual_benefit if net_annual_benefit > 0 else float('inf')
    
    # Calculate NPV and IRR
    discount_rate = st.number_input("Discount Rate (%)", min_value=1.0, max_value=30.0, value=8.0, step=0.1)
    
    # Cash flows for NPV calculation
    cash_flows = [-investment_amount]  # Initial investment (negative)
    
    for year in range(1, investment_lifespan + 1):
        # For simplicity, assuming consistent annual benefit
        cash_flows.append(net_annual_benefit)
    
    # Calculate NPV using scipy
    def npv_formula(rate, cashflows):
        return sum(cf / (1 + rate) ** i for i, cf in enumerate(cashflows))
    
    npv = npv_formula(discount_rate / 100, cash_flows)
    
    # Try to calculate IRR
    try:
        # IRR is the discount rate that makes NPV = 0
        def irr_equation(r):
            return npv_formula(r, cash_flows)
        
        # Try to solve for IRR using scipy's root-finding
        irr_decimal = newton(irr_equation, x0=0.1, tol=1e-6, maxiter=1000)
        irr = irr_decimal * 100
    except:
        irr = "N/A"  # If IRR calculation fails
    
    # Display investment analysis results
    st.write("### Investment Analysis Results")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Annual Benefit", f"Rs. {annual_benefit:,}")
    with col2:
        st.metric("Annual Cost", f"Rs. {total_annual_cost:,}")
    with col3:
        if loan_percentage > 0:
            st.metric("Annual Loan Payment", f"Rs. {annual_loan_payment:,.2f}")
        else:
            st.metric("Net Annual Benefit", f"Rs. {net_annual_benefit:,}")
    with col4:
        if loan_percentage > 0:
            st.metric("Net Annual Benefit", f"Rs. {net_annual_benefit:,}")
        else:
            st.metric("Simple ROI", f"{simple_roi:.2f}%")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        if loan_percentage > 0:
            st.metric("Simple ROI", f"{simple_roi:.2f}%")
        else:
            st.metric("Payback Period", f"{payback_period:.2f} years")
    with col2:
        if loan_percentage > 0:
            st.metric("Payback Period", f"{payback_period:.2f} years")
        else:
            st.metric("Net Present Value", f"Rs. {npv:,.2f}")
    with col3:
        if loan_percentage > 0:
            st.metric("Net Present Value", f"Rs. {npv:,.2f}")
        else:
            st.metric("IRR", f"{irr if isinstance(irr, str) else f'{irr:.2f}%'}")
    with col4:
        if loan_percentage > 0:
            st.metric("IRR", f"{irr if isinstance(irr, str) else f'{irr:.2f}%'}")
    
    # Investment recommendation
    st.write("### Investment Recommendation")
    
    if npv > 0 and (not isinstance(irr, str) and irr > discount_rate):
        st.success(f"✅ This investment is financially viable with a positive NPV of Rs. {npv:,.2f} and IRR of {irr:.2f}%.")
        if payback_period < investment_lifespan / 2:
            st.success(f"✅ The payback period of {payback_period:.2f} years is less than half the investment lifespan.")
        else:
            st.info(f"ℹ️ The payback period of {payback_period:.2f} years is {payback_period/investment_lifespan*100:.1f}% of the investment lifespan.")
    elif npv > 0:
        st.info(f"ℹ️ This investment has a positive NPV of Rs. {npv:,.2f}, but verify other considerations.")
    else:
        st.warning(f"⚠️ This investment has a negative NPV of Rs. {npv:,.2f} and may not be financially viable.")
    
    # Risk factors
    if loan_percentage > 50:
        st.warning(f"⚠️ This investment relies heavily on debt financing ({loan_percentage}%), which increases financial risk.")
    
    if payback_period > investment_lifespan / 2:
        st.warning(f"⚠️ The payback period ({payback_period:.2f} years) is relatively long compared to the investment lifespan.")
    
    # Cash flow visualization
    st.write("### Investment Cash Flow")
    
    # Prepare cash flow data
    years = list(range(investment_lifespan + 1))
    cumulative_cash_flow = [sum(cash_flows[:i+1]) for i in range(len(cash_flows))]
    
    # Create cash flow chart
    fig = go.Figure()
    
    # Add annual cash flow bars
    fig.add_trace(go.Bar(
        x=years,
        y=cash_flows,
        name='Annual Cash Flow',
        marker_color=['red' if cf < 0 else 'green' for cf in cash_flows]
    ))
    
    # Add cumulative cash flow line
    fig.add_trace(go.Scatter(
        x=years,
        y=cumulative_cash_flow,
        name='Cumulative Cash Flow',
        line=dict(color='blue', width=3)
    ))
    
    # Add zero line
    fig.add_hline(y=0, line_dash="dash", line_color="gray")
    
    # Layout improvements
    fig.update_layout(
        title='Investment Cash Flow Over Time',
        xaxis_title='Year',
        yaxis_title='Cash Flow (LKR)',
        hovermode='x unified',
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Investment calculator actions
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Save Analysis"):
            st.success("Investment analysis saved successfully!")
    with col2:
        if st.button("Export Analysis"):
            st.info("Analysis export would start here.")

def render_client_budget(client_name):
    st.write(f"Budget analysis for {client_name}")
    
    # Sample year selection
    year = st.selectbox("Budget Year", [2025, 2026, 2027], key="client_budget_year")
    
    # Sample farm information (would be pulled from database in a real app)
    if client_name == "Northern Rice Farm":
        farm_size = 20.0
        crop = "Rice"
        expected_yield = 4.8
        expected_price = 78000
    elif client_name == "Eastern Vegetable Growers":
        farm_size = 8.5
        crop = "Vegetables"
        expected_yield = 12.5
        expected_price = 45000
    elif client_name == "Western Spice Cooperative":
        farm_size = 15.0
        crop = "Spices"
        expected_yield = 2.8
        expected_price = 350000
    elif client_name == "Southern Coconut Farm":
        farm_size = 25.0
        crop = "Coconut"
        expected_yield = 18000  # nuts per hectare
        expected_price = 35  # per nut
    else:  # Central Tea Estate
        farm_size = 35.0
        crop = "Tea"
        expected_yield = 2.2
        expected_price = 450000
    
    # Display farm information
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Farm Size", f"{farm_size} hectares")
    with col2:
        st.metric("Primary Crop", crop)
    with col3:
        st.metric("Expected Yield", f"{expected_yield} tons/ha" if crop != "Coconut" else f"{expected_yield} nuts/ha")
    
    # Calculate totals
    total_yield = expected_yield * farm_size
    total_revenue = total_yield * expected_price
    
    # Budget analysis
    st.write("### Budget Analysis")
    
    # Income sources
    st.write("#### Income Sources")
    income_sources = []
    
    if crop == "Rice":
        income_sources = [
            {"source": "Main Crop (Rice)", "amount": total_revenue},
            {"source": "Government Subsidies", "amount": 150000},
            {"source": "Straw Sales", "amount": 75000}
        ]
    elif crop == "Vegetables":
        income_sources = [
            {"source": "Primary Vegetables", "amount": total_revenue},
            {"source": "Secondary Crops", "amount": 350000},
            {"source": "Direct Market Sales", "amount": 180000}
        ]
    elif crop == "Spices":
        income_sources = [
            {"source": "Spice Sales", "amount": total_revenue},
            {"source": "Value-added Products", "amount": 450000},
            {"source": "Tourism/Farm Visits", "amount": 120000}
        ]
    elif crop == "Coconut":
        income_sources = [
            {"source": "Fresh Coconuts", "amount": total_revenue},
            {"source": "Coconut Oil", "amount": 550000},
            {"source": "Coir Products", "amount": 225000}
        ]
    else:  # Tea
        income_sources = [
            {"source": "Tea Leaves", "amount": total_revenue},
            {"source": "Premium Tea Products", "amount": 850000},
            {"source": "Tourism/Tea Tasting", "amount": 350000}
        ]
    
    income_df = pd.DataFrame(income_sources)
    st.dataframe(income_df)
    
    total_income = sum(source["amount"] for source in income_sources)
    st.write(f"**Total Income:** Rs. {total_income:,}")
    
    # Expenses
    st.write("#### Expense Categories")
    
    # Generate realistic expenses based on farm type
    total_costs = total_revenue * 0.65  # Assume 65% cost to revenue ratio
    
    if crop == "Rice":
        expense_categories = [
            {"category": "Seeds/Planting Materials", "amount": total_costs * 0.08},
            {"category": "Fertilizers", "amount": total_costs * 0.15},
            {"category": "Pesticides/Herbicides", "amount": total_costs * 0.12},
            {"category": "Labor", "amount": total_costs * 0.25},
            {"category": "Machinery", "amount": total_costs * 0.15},
            {"category": "Irrigation", "amount": total_costs * 0.10},
            {"category": "Land Costs", "amount": total_costs * 0.05},
            {"category": "Transport", "amount": total_costs * 0.05},
            {"category": "Other", "amount": total_costs * 0.05}
        ]
    elif crop == "Vegetables":
        expense_categories = [
            {"category": "Seeds/Planting Materials", "amount": total_costs * 0.10},
            {"category": "Fertilizers", "amount": total_costs * 0.12},
            {"category": "Pesticides/Herbicides", "amount": total_costs * 0.15},
            {"category": "Labor", "amount": total_costs * 0.28},
            {"category": "Machinery", "amount": total_costs * 0.10},
            {"category": "Irrigation", "amount": total_costs * 0.12},
            {"category": "Land Costs", "amount": total_costs * 0.05},
            {"category": "Transport", "amount": total_costs * 0.03},
            {"category": "Other", "amount": total_costs * 0.05}
        ]
    elif crop == "Spices":
        expense_categories = [
            {"category": "Seeds/Planting Materials", "amount": total_costs * 0.12},
            {"category": "Fertilizers", "amount": total_costs * 0.10},
            {"category": "Pesticides/Herbicides", "amount": total_costs * 0.12},
            {"category": "Labor", "amount": total_costs * 0.30},
            {"category": "Machinery", "amount": total_costs * 0.08},
            {"category": "Irrigation", "amount": total_costs * 0.08},
            {"category": "Processing", "amount": total_costs * 0.10},
            {"category": "Transport", "amount": total_costs * 0.05},
            {"category": "Other", "amount": total_costs * 0.05}
        ]
    elif crop == "Coconut":
        expense_categories = [
            {"category": "Planting Materials", "amount": total_costs * 0.05},
            {"category": "Fertilizers", "amount": total_costs * 0.12},
            {"category": "Pesticides/Herbicides", "amount": total_costs * 0.08},
            {"category": "Labor", "amount": total_costs * 0.35},
            {"category": "Machinery", "amount": total_costs * 0.10},
            {"category": "Irrigation", "amount": total_costs * 0.05},
            {"category": "Processing", "amount": total_costs * 0.15},
            {"category": "Transport", "amount": total_costs * 0.05},
            {"category": "Other", "amount": total_costs * 0.05}
        ]
    else:  # Tea
        expense_categories = [
            {"category": "Planting Materials", "amount": total_costs * 0.05},
            {"category": "Fertilizers", "amount": total_costs * 0.15},
            {"category": "Pesticides/Herbicides", "amount": total_costs * 0.10},
            {"category": "Labor", "amount": total_costs * 0.35},
            {"category": "Machinery", "amount": total_costs * 0.10},
            {"category": "Processing", "amount": total_costs * 0.12},
            {"category": "Transport", "amount": total_costs * 0.08},
            {"category": "Other", "amount": total_costs * 0.05}
        ]
    
    expense_df = pd.DataFrame(expense_categories)
    st.dataframe(expense_df)
    
    total_expenses = sum(category["amount"] for category in expense_categories)
    st.write(f"**Total Expenses:** Rs. {total_expenses:,}")
    
    # Budget summary
    net_profit = total_income - total_expenses
    profit_margin = (net_profit / total_income) * 100
    
    st.write("#### Budget Summary")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Income", f"Rs. {total_income:,.2f}")
    with col2:
        st.metric("Total Expenses", f"Rs. {total_expenses:,.2f}")
    with col3:
        st.metric("Net Profit", f"Rs. {net_profit:,.2f}", 
                delta=f"{profit_margin:.1f}% margin")
    
    # Budget visualization
    st.write("### Budget Visualization")
    
    # Prepare data for visualization
    expense_labels = [category["category"] for category in expense_categories]
    expense_values = [category["amount"] for category in expense_categories]
    
    income_labels = [source["source"] for source in income_sources]
    income_values = [source["amount"] for source in income_sources]
    
    # Create pie charts
    col1, col2 = st.columns(2)
    
    with col1:
        fig = px.pie(
            names=expense_labels,
            values=expense_values,
            title="Expense Breakdown"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        fig = px.pie(
            names=income_labels,
            values=income_values,
            title="Income Sources"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Financial recommendations
    st.write("### Financial Recommendations")
    
    if profit_margin < 10:
        st.warning(f"⚠️ The current profit margin of {profit_margin:.1f}% is relatively low.")
        
        # Identify highest expense categories
        sorted_expenses = sorted(expense_categories, key=lambda x: x["amount"], reverse=True)
        top_expenses = sorted_expenses[:3]
        
        st.write("Consider reducing costs in these top expense categories:")
        for i, expense in enumerate(top_expenses, 1):
            st.write(f"{i}. {expense['category']} - Rs. {expense['amount']:,.2f} ({expense['amount']/total_expenses*100:.1f}% of expenses)")
    elif profit_margin > 30:
        st.success(f"✅ The current profit margin of {profit_margin:.1f}% is excellent.")
        st.write("Consider these opportunities for reinvestment:")
        st.write("1. Expand production area")
        st.write("2. Invest in value-added processing")
        st.write("3. Upgrade equipment for greater efficiency")
    else:
        st.info(f"ℹ️ The current profit margin of {profit_margin:.1f}% is within a healthy range.")
        st.write("Consider these options to optimize operations:")
        st.write("1. Review fertilizer and pesticide usage for potential savings")
        st.write("2. Explore additional revenue streams")
        st.write("3. Investigate equipment leasing vs. ownership")
    
    # Budget actions
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Save Analysis"):
            st.success("Budget analysis saved for client!")
    with col2:
        if st.button("Export Analysis"):
            st.info("Analysis export would start here.")

def render_client_cash_flow(client_name):
    st.write(f"Cash flow projection for {client_name}")
    
    # Sample farm information (would be pulled from database in a real app)
    if client_name == "Northern Rice Farm":
        total_revenue = 7500000
        loan_payment = 850000
        seasonal_pattern = "Rice Growing Season"
    elif client_name == "Eastern Vegetable Growers":
        total_revenue = 4800000
        loan_payment = 450000
        seasonal_pattern = "Year-round Production"
    elif client_name == "Western Spice Cooperative":
        total_revenue = 12500000
        loan_payment = 1250000
        seasonal_pattern = "Seasonal Spice Harvests"
    elif client_name == "Southern Coconut Farm":
        total_revenue = 15750000
        loan_payment = 1200000
        seasonal_pattern = "Even Year-round"
    else:  # Central Tea Estate
        total_revenue = 34500000
        loan_payment = 2750000
        seasonal_pattern = "Tea Growing Seasons"
    
    # Time period selection
    period = st.selectbox("Forecast Period", ["3 months", "6 months", "1 year"], key="client_cf_period")
    start_month = st.selectbox("Starting Month", ["January", "February", "March", "April", "May", "June", 
                                                "July", "August", "September", "October", "November", "December"],
                             key="client_cf_start")
    
    # Number of months based on period selection
    if period == "3 months":
        num_months = 3
    elif period == "6 months":
        num_months = 6
    else:
        num_months = 12
    
    # Generate month labels
    months = ["January", "February", "March", "April", "May", "June", 
              "July", "August", "September", "October", "November", "December"]
    
    start_idx = months.index(start_month)
    forecast_months = []
    
    for i in range(num_months):
        month_idx = (start_idx + i) % 12
        forecast_months.append(months[month_idx])
    
    # Generate cash flow based on selected client and seasonal pattern
    cash_flow_data = []
    running_balance = 0
    
    for month in forecast_months:
        month_idx = months.index(month)
        
        # Income calculation based on seasonal pattern
        if seasonal_pattern == "Rice Growing Season":
            # Two main seasons: Apr-Sep and Oct-Mar
            if month in ["March", "September"]:
                income = total_revenue / 2.5  # Major harvest months
            elif month in ["April", "October"]:
                income = total_revenue / 10  # Planting months, lower income
            else:
                income = total_revenue / 20  # Regular months
        
        elif seasonal_pattern == "Year-round Production":
            # More consistent income with slight variations
            season_factor = 1.0 + 0.2 * np.sin(month_idx * np.pi / 6)
            income = total_revenue / 12 * season_factor
        
        elif seasonal_pattern == "Seasonal Spice Harvests":
            # Major harvests in specific months
            if month in ["August", "December"]:
                income = total_revenue * 0.3  # Major harvest
            elif month in ["January", "September"]:
                income = total_revenue * 0.15  # Secondary harvest
            else:
                income = total_revenue * 0.025  # Regular months
        
        elif seasonal_pattern == "Even Year-round":
            # Very consistent income
            income = total_revenue / 12
        
        else:  # Tea Growing Seasons
            # Peak periods with variations
            if month in ["May", "June", "July", "November", "December"]:
                income = total_revenue / 10  # Peak months
            else:
                income = total_revenue / 14  # Regular months
        
        # Expense calculation
        # Fixed expenses (relatively constant)
        fixed_expenses = total_revenue * 0.03  # 3% of annual revenue per month
        
        # Variable expenses (related to production)
        if income > total_revenue / 12:
            variable_expenses = income * 0.4  # Higher expenses in high-income months
        else:
            variable_expenses = income * 0.3  # Lower expenses in low-income months
        
        # Loan payment (constant)
        monthly_loan = loan_payment / 12
        
        # Seasonal expenses
        seasonal_expense = 0
        if month in ["April", "October"] and seasonal_pattern == "Rice Growing Season":
            seasonal_expense = total_revenue * 0.1  # Planting season expenses
        elif month in ["May", "November"] and seasonal_pattern == "Seasonal Spice Harvests":
            seasonal_expense = total_revenue * 0.05  # Preparation for harvest
        elif month in ["January", "June"] and seasonal_pattern == "Tea Growing Seasons":
            seasonal_expense = total_revenue * 0.04  # Pruning and maintenance
        
        # Total expenses
        total_expenses = fixed_expenses + variable_expenses + monthly_loan + seasonal_expense
        
        # Net cash flow
        net_flow = income - total_expenses
        running_balance += net_flow
        
        cash_flow_data.append({
            "Month": month,
            "Income": income,
            "Fixed Expenses": fixed_expenses,
            "Variable Expenses": variable_expenses,
            "Loan Payment": monthly_loan,
            "Seasonal Expenses": seasonal_expense,
            "Total Expenses": total_expenses,
            "Net Cash Flow": net_flow,
            "Running Balance": running_balance
        })
    
    # Convert to DataFrame
    cf_df = pd.DataFrame(cash_flow_data)
    
    # Display cash flow table
    st.write("### Cash Flow Forecast")
    st.dataframe(cf_df)
    
    # Cash flow visualization
    st.write("### Cash Flow Chart")
    
    # Line chart
    fig = go.Figure()
    
    # Add income line
    fig.add_trace(go.Scatter(
        x=cf_df['Month'], 
        y=cf_df['Income'],
        mode='lines+markers',
        name='Income',
        line=dict(color='green')
    ))
    
    # Add expense line
    fig.add_trace(go.Scatter(
        x=cf_df['Month'], 
        y=cf_df['Total Expenses'],
        mode='lines+markers',
        name='Expenses',
        line=dict(color='red')
    ))
    
    # Add running balance line
    fig.add_trace(go.Scatter(
        x=cf_df['Month'], 
        y=cf_df['Running Balance'],
        mode='lines+markers',
        name='Running Balance',
        line=dict(color='blue')
    ))
    
    # Layout improvements
    fig.update_layout(
        title='Cash Flow Forecast',
        xaxis_title='Month',
        yaxis_title='Amount (LKR)',
        hovermode='x unified',
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Cash flow insights
    st.write("### Cash Flow Insights")
    
    min_balance = cf_df['Running Balance'].min()
    max_balance = cf_df['Running Balance'].max()
    end_balance = cf_df['Running Balance'].iloc[-1]
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Starting Balance", f"Rs. 0")
    with col2:
        st.metric("Lowest Balance", f"Rs. {min_balance:,.2f}")
    with col3:
        st.metric("Ending Balance", f"Rs. {end_balance:,.2f}")
    
    # Cash flow warnings and recommendations
    if min_balance < 0:
        st.warning(f"⚠️ Potential cash flow shortage detected! The balance may fall below zero during {cf_df.loc[cf_df['Running Balance'] == min_balance, 'Month'].values[0]}.")
        
        # Find months with negative cash flow
        negative_months = cf_df.loc[cf_df['Net Cash Flow'] < 0, 'Month'].tolist()
        
        st.write("#### Recommendations to address negative cash flow:")
        st.write(f"1. Plan for additional working capital during {', '.join(negative_months)}")
        st.write("2. Consider agricultural credit line to cover seasonal cash flow gaps")
        st.write("3. Review expense timing to better align with income patterns")
        
        # Calculate shortfall amount
        shortfall = abs(min_balance) * 1.2  # Add 20% buffer
        st.write(f"The client should arrange for at least Rs. {shortfall:,.2f} in additional liquidity.")
    else:
        months_negative_flow = cf_df.loc[cf_df['Net Cash Flow'] < 0, 'Month'].tolist()
        if months_negative_flow:
            st.info(f"ℹ️ Months with negative cash flow: {', '.join(months_negative_flow)}")
            st.write("The client should monitor expenses carefully during these months.")
        else:
            st.success("✅ Positive cash flow projected throughout the forecast period.")
            
        # Excess cash recommendation
        if end_balance > total_revenue / 6:  # More than 2 months of annual revenue
            st.write("#### Recommendations for excess cash:")
            st.write("1. Consider reinvestment opportunities to expand operations")
            st.write("2. Evaluate early loan repayment to reduce interest expenses")
            st.write("3. Build reserves for future capital expenditures")
    
    # Cash flow actions
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Save Cash Flow Projection"):
            st.success("Cash flow projection saved for client!")
    with col2:
        if st.button("Export Projection"):
            st.info("Projection export would start here.")