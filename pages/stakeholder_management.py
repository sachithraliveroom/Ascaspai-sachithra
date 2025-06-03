import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import sys
import os
import random

# Add parent directory to path to import utils
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.data_loader import get_default_locations

def app():
    st.title("Stakeholder Management")
    st.write("Connect and manage relationships with different agricultural stakeholders.")
    
    # Tabs for different stakeholder functions
    tab1, tab2, tab3, tab4 = st.tabs(["Stakeholder Directory", "Connect", "Manage Relationships", "Supply Chain"])
    
    with tab1:
        st.subheader("Stakeholder Directory")
        
        # Filter options
        col1, col2 = st.columns(2)
        
        with col1:
            stakeholder_type = st.selectbox(
                "Filter by Type", 
                ["All", "Farmers", "Suppliers", "Transporters", "Financial Institutions", "Processors", "Exporters"]
            )
        
        with col2:
            location_filter = st.selectbox(
                "Filter by Location",
                ["All", "Western", "Central", "Southern", "Northern", "Eastern", "North-Western", "North-Central", "Uva", "Sabaragamuwa"]
            )
        
        # Sample stakeholder data for the MVP
        stakeholders = [
            {"name": "Green Fields Farm", "type": "Farmers", "location": "Western", "contact": "info@greenfields.com", "rating": 4.5, "services": ["Rice", "Wheat"]},
            {"name": "Northern Crops", "type": "Farmers", "location": "Northern", "contact": "contact@northerncrops.com", "rating": 4.2, "services": ["Wheat", "Corn"]},
            {"name": "AgriSupply Co.", "type": "Suppliers", "location": "Colombo", "contact": "sales@agrisupply.com", "rating": 4.8, "services": ["Fertilizers", "Seeds", "Equipment"]},
            {"name": "Farm Essentials", "type": "Suppliers", "location": "Southern", "contact": "info@farmessentials.com", "rating": 4.0, "services": ["Pesticides", "Fertilizers"]},
            {"name": "FastTrans Logistics", "type": "Transporters", "location": "Central", "contact": "dispatch@fasttrans.com", "rating": 4.7, "services": ["Cold Chain", "Bulk Transport"]},
            {"name": "Rural Movers", "type": "Transporters", "location": "North-Central", "contact": "info@ruralmovers.com", "rating": 3.9, "services": ["Local Transport", "Warehousing"]},
            {"name": "AgriBank", "type": "Financial Institutions", "location": "Kandy", "contact": "loans@agribank.com", "rating": 4.3, "services": ["Crop Loans", "Equipment Financing"]},
            {"name": "Rural Finance Corp", "type": "Financial Institutions", "location": "North-Western", "contact": "info@ruralfinance.com", "rating": 4.1, "services": ["Microfinance", "Insurance"]},
            {"name": "FoodProcess Inc.", "type": "Processors", "location": "Eastern", "contact": "info@foodprocess.com", "rating": 4.6, "services": ["Rice Processing", "Wheat Milling"]},
            {"name": "Fresh Pack Solutions", "type": "Processors", "location": "Sabaragamuwa", "contact": "business@freshpack.com", "rating": 4.4, "services": ["Vegetable Processing", "Packaging"]},
            {"name": "Global Exports", "type": "Exporters", "location": "Galle", "contact": "exports@globalex.com", "rating": 4.9, "services": ["Rice Export", "Spices Export"]},
            {"name": "Eastern Trade Links", "type": "Exporters", "location": "Uva", "contact": "info@easterntradelinks.com", "rating": 4.2, "services": ["Organic Export", "Tea Export"]}
        ]
        
        # Filter the data based on selection
        filtered_stakeholders = stakeholders
        
        if stakeholder_type != "All":
            filtered_stakeholders = [s for s in filtered_stakeholders if s["type"] == stakeholder_type]
        
        if location_filter != "All":
            filtered_stakeholders = [s for s in filtered_stakeholders if s["location"] == location_filter]
        
        # Display the filtered stakeholders
        if filtered_stakeholders:
            # Create a formatted display dataframe
            display_df = pd.DataFrame({
                "Name": [s["name"] for s in filtered_stakeholders],
                "Type": [s["type"] for s in filtered_stakeholders],
                "Location": [s["location"] for s in filtered_stakeholders],
                "Rating": [s["rating"] for s in filtered_stakeholders],
                "Contact": [s["contact"] for s in filtered_stakeholders],
                "Services": [", ".join(s["services"]) for s in filtered_stakeholders]
            })
            
            st.dataframe(display_df)
            
            # Display stakeholders as cards for better visual representation
            st.subheader("Stakeholder Cards")
            
            # Create rows of cards, 3 per row
            for i in range(0, len(filtered_stakeholders), 3):
                cols = st.columns(3)
                for j in range(3):
                    if i + j < len(filtered_stakeholders):
                        s = filtered_stakeholders[i + j]
                        with cols[j]:
                            st.markdown(f"**{s['name']}**")
                            st.markdown(f"*{s['type']} · {s['location']}*")
                            st.markdown(f"**Rating:** {'⭐' * int(s['rating'])} ({s['rating']})")
                            st.markdown(f"**Services:** {', '.join(s['services'])}")
                            st.markdown(f"**Contact:** {s['contact']}")
                            st.markdown("---")
        else:
            st.warning("No stakeholders found matching your filter criteria.")
        
        # Search functionality
        st.subheader("Search Stakeholders")
        search_query = st.text_input("Search by name, type, or service")
        if search_query:
            search_results = [s for s in stakeholders if search_query.lower() in s["name"].lower() or 
                             search_query.lower() in s["type"].lower() or 
                             any(search_query.lower() in service.lower() for service in s["services"])]
            if search_results:
                st.success(f"Found {len(search_results)} matches")
                
                # Create a formatted display dataframe
                search_df = pd.DataFrame({
                    "Name": [s["name"] for s in search_results],
                    "Type": [s["type"] for s in search_results],
                    "Location": [s["location"] for s in search_results],
                    "Rating": [s["rating"] for s in search_results],
                    "Contact": [s["contact"] for s in search_results],
                    "Services": [", ".join(s["services"]) for s in search_results]
                })
                
                st.dataframe(search_df)
            else:
                st.warning("No stakeholders found matching your search criteria.")
        
        # Add new stakeholder option
        st.subheader("Add New Stakeholder")
        with st.form("add_stakeholder_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                new_name = st.text_input("Name")
                new_type = st.selectbox("Type", ["Farmers", "Suppliers", "Transporters", "Financial Institutions", "Processors", "Exporters"])
                new_location = st.selectbox("Location", ["Western", "Central", "Southern", "Northern", "Eastern", "North-Western", "North-Central", "Uva", "Sabaragamuwa", "Colombo", "Kandy", "Galle"])
            
            with col2:
                new_contact = st.text_input("Contact Email")
                new_rating = st.slider("Rating", 1.0, 5.0, 4.0, 0.1)
                new_services = st.text_input("Services (comma separated)")
            
            submit_stakeholder = st.form_submit_button("Add Stakeholder")
        
        if submit_stakeholder:
            if new_name and new_contact and new_services:
                # In a real app, this would save to a database
                services_list = [s.strip() for s in new_services.split(",")]
                
                # Add to session state
                if 'stakeholders' not in st.session_state:
                    st.session_state.stakeholders = stakeholders
                
                st.session_state.stakeholders.append({
                    "name": new_name,
                    "type": new_type,
                    "location": new_location,
                    "contact": new_contact,
                    "rating": new_rating,
                    "services": services_list
                })
                
                st.success(f"Stakeholder '{new_name}' added successfully!")
                st.info("Refresh the page to see the updated directory.")
            else:
                st.error("Please fill in all required fields.")
    
    with tab2:
        st.subheader("Connect with Stakeholders")
        
        # Get stakeholders list
        all_stakeholders = stakeholders
        if 'stakeholders' in st.session_state:
            all_stakeholders = st.session_state.stakeholders
        
        # Contact form
        with st.form("contact_form"):
            st.write("Send a message or inquiry to a stakeholder")
            
            recipient = st.selectbox("Recipient", [s["name"] for s in all_stakeholders])
            subject = st.text_input("Subject")
            message = st.text_area("Message")
            
            send_message = st.form_submit_button("Send Message")
        
        if send_message:
            if subject and message:
                st.success(f"Message sent to {recipient}!")
                
                # Store in session state for demo purposes
                if 'messages' not in st.session_state:
                    st.session_state.messages = []
                
                st.session_state.messages.append({
                    "to": recipient,
                    "subject": subject,
                    "message": message,
                    "date": datetime.now().strftime("%Y-%m-%d %H:%M")
                })
            else:
                st.error("Please fill in both subject and message fields.")
        
        # Connection requests
        st.subheader("Connection Requests")
        
        # Demo connection requests
        if 'connection_requests' not in st.session_state:
            st.session_state.connection_requests = [
                {"from": "AgriSupply Co.", "date": "2023-11-15", "status": "pending"},
                {"from": "FoodProcess Inc.", "date": "2023-11-10", "status": "pending"}
            ]
        
        if st.session_state.connection_requests:
            for i, request in enumerate(st.session_state.connection_requests):
                if request["status"] == "pending":
                    st.markdown(f"**Request from:** {request['from']} ({request['date']})")
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        if st.button(f"Accept {request['from']}", key=f"accept_{i}"):
                            st.session_state.connection_requests[i]["status"] = "accepted"
                            st.success(f"Connection with {request['from']} accepted!")
                            st.rerun()
                    
                    with col2:
                        if st.button(f"Decline {request['from']}", key=f"decline_{i}"):
                            st.session_state.connection_requests[i]["status"] = "declined"
                            st.info(f"Connection with {request['from']} declined.")
                            st.rerun()
        else:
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
        
        # Service search
        st.subheader("Find by Service")
        
        service_options = sorted(list(set([service for s in all_stakeholders for service in s["services"]])))
        service_search = st.selectbox("Select Service", service_options)
        
        if st.button("Search Service"):
            service_results = [s for s in all_stakeholders if service_search in s["services"]]
            
            if service_results:
                st.success(f"Found {len(service_results)} stakeholders offering {service_search}")
                
                # Create display dataframe
                service_df = pd.DataFrame({
                    "Name": [s["name"] for s in service_results],
                    "Type": [s["type"] for s in service_results],
                    "Location": [s["location"] for s in service_results],
                    "Rating": [s["rating"] for s in service_results],
                    "Contact": [s["contact"] for s in service_results]
                })
                
                st.dataframe(service_df)
            else:
                st.warning(f"No stakeholders found offering {service_search}")
    
    with tab3:
        st.subheader("Manage Relationships")
        
        # Current relationships
        st.write("Your Current Relationships")
        
        # Generate sample relationships based on user role
        if 'user_role' in st.session_state:
            user_role = st.session_state.user_role
        else:
            user_role = st.selectbox("Select Your Role for Demo", 
                                    ["Farmer", "Supplier", "Transporter", "Processor", "Exporter", "Financial Institution"])
        
        if user_role == "Farmer":
            relationships = [
                {"partner": "AgriSupply Co.", "type": "Supplier", "status": "Active", "contract_end": "2024-12-31", "transactions": 12},
                {"partner": "FastTrans Logistics", "type": "Transporter", "status": "Active", "contract_end": "2024-10-15", "transactions": 8},
                {"partner": "AgriBank", "type": "Financial", "status": "Active", "contract_end": "2025-03-22", "transactions": 5}
            ]
        elif user_role == "Supplier":
            relationships = [
                {"partner": "Green Fields Farm", "type": "Customer", "status": "Active", "contract_end": "2024-12-31", "transactions": 15},
                {"partner": "Northern Crops", "type": "Customer", "status": "Active", "contract_end": "2024-09-30", "transactions": 10},
                {"partner": "Rural Movers", "type": "Transporter", "status": "Active", "contract_end": "2024-06-15", "transactions": 7}
            ]
        else:
            relationships = [
                {"partner": "Green Fields Farm", "type": "Customer", "status": "Active", "contract_end": "2024-12-31", "transactions": 9},
                {"partner": "AgriSupply Co.", "type": "Partner", "status": "Active", "contract_end": "2024-08-15", "transactions": 6}
            ]
        
        # Create dataframe for display
        relationship_df = pd.DataFrame(relationships)
        st.dataframe(relationship_df)
        
        # Relationship analytics
        st.subheader("Relationship Analytics")
        
        # Generate sample transaction data
        dates = pd.date_range(start="2023-01-01", end="2023-12-31", freq="M")
        
        transaction_data = []
        for date in dates:
            # Generate random transaction counts for each month
            month_str = date.strftime("%b")
            transactions = np.random.randint(3, 15)
            transaction_data.append({
                'Month': month_str,
                'Transactions': transactions
            })
        
        interaction_data = pd.DataFrame(transaction_data)
        
        # Create line chart
        fig = px.line(
            interaction_data, 
            x='Month', 
            y='Transactions', 
            title='Transaction History (2023)',
            markers=True
        )
        
        fig.update_layout(
            xaxis_title="Month",
            yaxis_title="Number of Transactions"
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Partner rating system
        st.subheader("Partner Ratings")
        
        # Select a partner to rate
        partner_to_rate = st.selectbox("Select Partner to Rate", [r["partner"] for r in relationships])
        
        col1, col2 = st.columns(2)
        
        with col1:
            rating = st.slider("Rating", 1, 5, 4)
            rating_category = st.selectbox("Rating Category", ["Overall", "Service Quality", "Reliability", "Value for Money", "Communication"])
        
        with col2:
            rating_comment = st.text_area("Comments", height=100)
            submit_rating = st.button("Submit Rating")
        
        if submit_rating:
            if rating_comment:
                st.success(f"Rating submitted for {partner_to_rate}!")
                
                # In a real app, this would save to a database
                if 'ratings' not in st.session_state:
                    st.session_state.ratings = []
                
                st.session_state.ratings.append({
                    "partner": partner_to_rate,
                    "category": rating_category,
                    "rating": rating,
                    "comment": rating_comment,
                    "date": datetime.now().strftime("%Y-%m-%d")
                })
            else:
                st.warning("Please add comments to your rating.")
        
        # Relationship management tools
        st.subheader("Relationship Management Tools")
        
        tool = st.selectbox(
            "Select Tool",
            ["Contract Management", "Transaction History", "Communication Log", "Performance Metrics"]
        )
        
        if tool == "Contract Management":
            # Contract management tool
            st.write("Manage contracts with your partners")
            
            # Display current contracts
            contract_data = []
            for r in relationships:
                days_remaining = (datetime.strptime(r["contract_end"], "%Y-%m-%d") - datetime.now()).days
                status = "Active" if days_remaining > 0 else "Expired"
                
                contract_data.append({
                    "Partner": r["partner"],
                    "Type": r["type"],
                    "End Date": r["contract_end"],
                    "Days Remaining": max(0, days_remaining),
                    "Status": status
                })
            
            contract_df = pd.DataFrame(contract_data)
            st.dataframe(contract_df)
            
            # Contract renewal option
            st.subheader("Renew Contract")
            
            with st.form("renew_contract_form"):
                partner_to_renew = st.selectbox("Select Partner", [c["Partner"] for c in contract_data])
                renewal_period = st.selectbox("Renewal Period", ["6 months", "1 year", "2 years", "3 years"])
                new_terms = st.text_area("New Terms (if any)")
                
                submit_renewal = st.form_submit_button("Renew Contract")
            
            if submit_renewal:
                # Calculate new end date
                period_map = {
                    "6 months": 6*30,
                    "1 year": 365,
                    "2 years": 2*365,
                    "3 years": 3*365
                }
                days = period_map.get(renewal_period, 365)
                new_end_date = (datetime.now() + timedelta(days=days)).strftime("%Y-%m-%d")
                
                st.success(f"Contract with {partner_to_renew} renewed until {new_end_date}!")
                
                # Update contract in session state
                for i, r in enumerate(relationships):
                    if r["partner"] == partner_to_renew:
                        relationships[i]["contract_end"] = new_end_date
                        break
        
        elif tool == "Transaction History":
            # Transaction history tool
            st.write("View and analyze transaction history with partners")
            
            # Select partner
            partner_for_history = st.selectbox("Select Partner", [r["partner"] for r in relationships])
            
            # Generate transactions for the selected partner
            selected_partner = next((r for r in relationships if r["partner"] == partner_for_history), None)
            
            if selected_partner:
                # Generate random transaction history
                num_transactions = selected_partner["transactions"]
                
                transaction_history = []
                for i in range(num_transactions):
                    transaction_date = datetime.now() - timedelta(days=random.randint(1, 365))
                    
                    if selected_partner["type"] == "Supplier":
                        transaction_type = "Purchase"
                        amount = random.randint(5000, 50000)
                    elif selected_partner["type"] == "Customer":
                        transaction_type = "Sale"
                        amount = random.randint(5000, 50000)
                    elif selected_partner["type"] == "Transporter":
                        transaction_type = "Transport Service"
                        amount = random.randint(1000, 10000)
                    elif selected_partner["type"] == "Financial":
                        transaction_type = "Loan/Payment"
                        amount = random.randint(10000, 100000)
                    else:
                        transaction_type = "Service"
                        amount = random.randint(1000, 20000)
                    
                    transaction_history.append({
                        "Date": transaction_date.strftime("%Y-%m-%d"),
                        "Type": transaction_type,
                        "Amount": amount,
                        "Status": random.choice(["Completed", "Completed", "Completed", "Pending", "Processing"]),
                        "ID": f"TXN-{random.randint(10000, 99999)}"
                    })
                
                # Sort by date (newest first)
                transaction_history.sort(key=lambda x: x["Date"], reverse=True)
                
                # Display transactions
                transaction_df = pd.DataFrame(transaction_history)
                st.dataframe(transaction_df)
                
                # Transaction analytics
                st.subheader("Transaction Analytics")
                
                # Total transaction value
                total_value = sum(t["Amount"] for t in transaction_history if t["Status"] == "Completed")
                avg_value = total_value / len(transaction_history) if transaction_history else 0
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Total Transactions", len(transaction_history))
                
                with col2:
                    st.metric("Total Value", f"${total_value:,.2f}")
                
                with col3:
                    st.metric("Average Value", f"${avg_value:,.2f}")
                
                # Create chart of transaction amounts over time
                chart_data = pd.DataFrame(transaction_history)
                chart_data["Date"] = pd.to_datetime(chart_data["Date"])
                chart_data = chart_data.sort_values("Date")
                
                fig = px.line(
                    chart_data,
                    x="Date",
                    y="Amount",
                    title=f"Transaction Amounts with {partner_for_history}",
                    markers=True
                )
                
                fig.update_layout(
                    xaxis_title="Date",
                    yaxis_title="Amount ($)"
                )
                
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.warning(f"No relationship found with {partner_for_history}")
        
        elif tool == "Communication Log":
            # Communication log tool
            st.write("Track communications with stakeholders")
            
            # Display communication log
            if 'messages' in st.session_state and st.session_state.messages:
                st.subheader("Sent Messages")
                
                for msg in st.session_state.messages:
                    with st.expander(f"{msg['subject']} - To: {msg['to']} ({msg['date']})"):
                        st.write(msg['message'])
            else:
                st.info("No messages sent yet. Use the Connect tab to send messages.")
            
            # Add new communication log entry
            st.subheader("Add Communication Entry")
            
            with st.form("comm_log_form"):
                comm_partner = st.selectbox("Partner", [r["partner"] for r in relationships])
                comm_date = st.date_input("Date", datetime.now())
                comm_type = st.selectbox("Communication Type", ["Email", "Phone Call", "Meeting", "Video Conference", "Other"])
                comm_notes = st.text_area("Notes")
                
                submit_comm = st.form_submit_button("Add Entry")
            
            if submit_comm:
                if comm_notes:
                    st.success(f"Communication entry with {comm_partner} added!")
                    
                    # Store in session state
                    if 'communications' not in st.session_state:
                        st.session_state.communications = []
                    
                    st.session_state.communications.append({
                        "partner": comm_partner,
                        "date": comm_date.strftime("%Y-%m-%d"),
                        "type": comm_type,
                        "notes": comm_notes
                    })
                else:
                    st.warning("Please add notes to your communication entry.")
        
        elif tool == "Performance Metrics":
            # Performance metrics tool
            st.write("Track and analyze partner performance")
            
            # Select partner
            partner_for_metrics = st.selectbox("Select Partner", [r["partner"] for r in relationships])
            
            # Generate performance metrics
            st.subheader(f"Performance Metrics for {partner_for_metrics}")
            
            # Generate random metrics
            metrics = {
                "On-time Delivery": random.randint(85, 99),
                "Quality Rating": random.randint(80, 99),
                "Price Competitiveness": random.randint(75, 95),
                "Communication Responsiveness": random.randint(80, 99),
                "Issue Resolution": random.randint(80, 99)
            }
            
            # Display as gauge charts
            col1, col2 = st.columns(2)
            
            for i, (metric, value) in enumerate(metrics.items()):
                col = col1 if i % 2 == 0 else col2
                
                with col:
                    fig = go.Figure(go.Indicator(
                        mode="gauge+number",
                        value=value,
                        domain={'x': [0, 1], 'y': [0, 1]},
                        title={'text': metric},
                        gauge={
                            'axis': {'range': [0, 100]},
                            'bar': {'color': "#4CAF50" if value >= 90 else "#FFC107" if value >= 80 else "#FF5722"},
                            'steps': [
                                {'range': [0, 70], 'color': "#FFEBEE"},
                                {'range': [70, 85], 'color': "#FFECB3"},
                                {'range': [85, 100], 'color': "#E8F5E9"}
                            ],
                            'threshold': {
                                'line': {'color': "red", 'width': 4},
                                'thickness': 0.75,
                                'value': 85
                            }
                        }
                    ))
                    
                    fig.update_layout(height=220, margin=dict(l=20, r=20, t=50, b=20))
                    st.plotly_chart(fig, use_container_width=True)
            
            # Overall performance score
            overall_score = sum(metrics.values()) / len(metrics)
            
            st.info(f"**Overall Performance Score:** {overall_score:.1f}/100")
            
            # Performance trend
            st.subheader("Performance Trend")
            
            # Generate random trend data
            months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
            
            trend_data = []
            for month in months:
                # Generate a random score with an upward trend
                base_score = 75 + len(trend_data) * 1.5  # Trend upward
                variance = random.uniform(-5, 5)  # Add some randomness
                score = min(99, max(70, base_score + variance))  # Keep between 70 and 99
                
                trend_data.append({
                    "Month": month,
                    "Performance Score": score
                })
            
            # Create trend chart
            trend_df = pd.DataFrame(trend_data)
            
            fig = px.line(
                trend_df,
                x="Month",
                y="Performance Score",
                title="Performance Score Trend",
                markers=True
            )
            
            fig.update_layout(
                xaxis_title="Month",
                yaxis_title="Performance Score",
                yaxis=dict(range=[70, 100])
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
            # Improvement areas
            st.subheader("Suggested Improvement Areas")
            
            # Find the lowest scoring metrics
            lowest_metrics = sorted(metrics.items(), key=lambda x: x[1])[:2]
            
            for metric, value in lowest_metrics:
                st.warning(f"**{metric}:** Current score is {value}/100. Consider discussing improvement strategies.")
    
    with tab4:
        st.subheader("Supply Chain Management")
        st.write("Visualize and optimize your agricultural supply chain.")
        
        # Supply chain visualization
        st.write("The agricultural supply chain connects farmers, suppliers, transporters, processors, and consumers.")
        
        # Create a Sankey diagram of the agricultural supply chain
        st.subheader("Supply Chain Flow")
        
        fig = go.Figure(go.Sankey(
            node = dict(
                pad = 15,
                thickness = 20,
                line = dict(color = "black", width = 0.5),
                label = ["Farmers", "Suppliers", "Transporters", "Processors", "Exporters", "Consumers", "Financial Institutions"],
                color = ["#81C784", "#64B5F6", "#FFB74D", "#BA68C8", "#4DB6AC", "#9575CD", "#F06292"]
            ),
            link = dict(
                source = [0, 0, 0, 1, 1, 2, 2, 3, 3, 4, 5, 6, 6, 6],
                target = [2, 3, 4, 0, 2, 3, 5, 4, 5, 5, 0, 0, 3, 4],
                value = [8, 7, 4, 6, 3, 10, 5, 3, 7, 4, 2, 5, 2, 1],
                color = ["rgba(129, 199, 132, 0.4)", "rgba(129, 199, 132, 0.4)", "rgba(129, 199, 132, 0.4)",
                         "rgba(100, 181, 246, 0.4)", "rgba(100, 181, 246, 0.4)",
                         "rgba(255, 183, 77, 0.4)", "rgba(255, 183, 77, 0.4)",
                         "rgba(186, 104, 200, 0.4)", "rgba(186, 104, 200, 0.4)",
                         "rgba(77, 182, 172, 0.4)",
                         "rgba(149, 117, 205, 0.4)",
                         "rgba(240, 98, 146, 0.4)", "rgba(240, 98, 146, 0.4)", "rgba(240, 98, 146, 0.4)"]
            )
        ))
        
        fig.update_layout(title_text="Agricultural Supply Chain Flow", height=600)
        st.plotly_chart(fig, use_container_width=True)
        
        # Supply chain optimization
        st.subheader("Supply Chain Optimization")
        
        # Select a crop for supply chain analysis
        crop_for_chain = st.selectbox("Select Crop", ["Rice", "Wheat", "Corn", "Potato", "Tomato", "Cotton"])
        
        # Generate supply chain data for the selected crop
        st.write(f"**{crop_for_chain} Supply Chain Analysis**")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Production to Market Time", "7-12 days")
            st.metric("Supply Chain Efficiency", "73%")
            st.metric("Post-Harvest Loss", "12%")
        
        with col2:
            st.metric("Average Intermediaries", "3")
            st.metric("Transport Cost", "$0.15/kg")
            st.metric("Traceability Level", "Medium")
        
        # Select optimization strategy
        st.subheader("Optimization Strategies")
        
        strategy = st.radio(
            "Select Optimization Strategy",
            ["Reduce Intermediaries", "Improve Transportation", "Enhance Storage", "Implement Traceability"]
        )
        
        if strategy == "Reduce Intermediaries":
            st.write("**Reduce Intermediaries Strategy**")
            st.info("Connect directly with processors and retailers to reduce middlemen in the supply chain.")
            
            # Show benefits
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**Benefits:**")
                st.write("• Increased farmer share in final price")
                st.write("• Reduced overall supply chain cost")
                st.write("• Faster delivery to market")
            
            with col2:
                st.write("**Implementation Steps:**")
                st.write("1. Identify direct market opportunities")
                st.write("2. Form farmer producer organizations")
                st.write("3. Develop direct contracts with processors")
            
            # Show projected impact
            st.subheader("Projected Impact")
            
            before_after = pd.DataFrame({
                "Metric": ["Farmer's Share of Final Price", "Time to Market", "Supply Chain Cost", "Overall Revenue"],
                "Before": ["35%", "12 days", "$0.20/kg", "100%"],
                "After": ["48%", "8 days", "$0.14/kg", "115%"]
            })
            
            st.table(before_after)
        
        elif strategy == "Improve Transportation":
            st.write("**Improve Transportation Strategy**")
            st.info("Optimize logistics and transportation to reduce cost and time while preserving quality.")
            
            # Show benefits
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**Benefits:**")
                st.write("• Reduced transportation costs")
                st.write("• Lower carbon footprint")
                st.write("• Faster delivery times")
                st.write("• Reduced product damage")
            
            with col2:
                st.write("**Implementation Steps:**")
                st.write("1. Route optimization analysis")
                st.write("2. Consolidate shipments")
                st.write("3. Use appropriate vehicles for each crop")
                st.write("4. Implement real-time tracking")
            
            # Show projected impact
            st.subheader("Projected Impact")
            
            before_after = pd.DataFrame({
                "Metric": ["Transportation Cost", "Delivery Time", "Product Damage", "Carbon Emissions"],
                "Before": ["$0.15/kg", "3-4 days", "8%", "100%"],
                "After": ["$0.11/kg", "1-2 days", "3%", "75%"]
            })
            
            st.table(before_after)
        
        elif strategy == "Enhance Storage":
            st.write("**Enhance Storage Strategy**")
            st.info("Improve storage facilities to extend shelf life and reduce post-harvest losses.")
            
            # Show benefits
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**Benefits:**")
                st.write("• Reduced post-harvest losses")
                st.write("• Extended market window")
                st.write("• Better price negotiation")
                st.write("• Improved product quality")
            
            with col2:
                st.write("**Implementation Steps:**")
                st.write("1. Assess current storage facilities")
                st.write("2. Implement temperature-controlled storage")
                st.write("3. Train staff on proper storage practices")
                st.write("4. Monitor storage conditions with IoT sensors")
            
            # Show projected impact
            st.subheader("Projected Impact")
            
            before_after = pd.DataFrame({
                "Metric": ["Post-Harvest Loss", "Shelf Life", "Quality Preservation", "Price Premium"],
                "Before": ["12%", "10 days", "Medium", "Standard"],
                "After": ["5%", "21 days", "High", "+15%"]
            })
            
            st.table(before_after)
        
        elif strategy == "Implement Traceability":
            st.write("**Implement Traceability Strategy**")
            st.info("Develop a system to track products from farm to consumer, increasing transparency and trust.")
            
            # Show benefits
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**Benefits:**")
                st.write("• Increased consumer trust")
                st.write("• Premium pricing opportunities")
                st.write("• Faster issue resolution")
                st.write("• Compliance with regulations")
            
            with col2:
                st.write("**Implementation Steps:**")
                st.write("1. Select appropriate traceability technology")
                st.write("2. Implement batch/lot tracking")
                st.write("3. Train all supply chain participants")
                st.write("4. Create consumer-facing traceability interface")
            
            # Show projected impact
            st.subheader("Projected Impact")
            
            before_after = pd.DataFrame({
                "Metric": ["Traceability Level", "Consumer Trust", "Price Premium", "Issue Resolution Time"],
                "Before": ["Low", "Medium", "None", "7 days"],
                "After": ["High", "High", "+10%", "1 day"]
            })
            
            st.table(before_after)
        
        # Generate recommended partners
        st.subheader("Recommended Partners for Your Supply Chain")
        
        # Filter stakeholders based on crop type and supply chain needs
        all_stakeholders = stakeholders
        if 'stakeholders' in st.session_state:
            all_stakeholders = st.session_state.stakeholders
        
        # Simulate filtered recommendations
        recommended_partners = [s for s in all_stakeholders if 
                               (s["type"] == "Transporters" and crop_for_chain in s.get("services", [])) or
                               (s["type"] == "Processors" and crop_for_chain in s.get("services", [])) or
                               (s["type"] == "Exporters" and crop_for_chain in s.get("services", []))]
        
        if not recommended_partners:
            # Just show some recommendations if none match the filter
            recommended_partners = [s for s in all_stakeholders if s["type"] in ["Transporters", "Processors", "Exporters"]][:3]
        
        # Display recommendations
        if recommended_partners:
            for partner in recommended_partners:
                st.markdown(f"**{partner['name']}** - {partner['type']} ({partner['location']})")
                st.markdown(f"Services: {', '.join(partner['services'])}")
                st.markdown(f"Rating: {'⭐' * int(partner['rating'])} ({partner['rating']})")
                st.markdown(f"Contact: {partner['contact']}")
                st.markdown("---")
        else:
            st.info("No specific partners found for your supply chain needs.")

if __name__ == "__main__":
    app()
