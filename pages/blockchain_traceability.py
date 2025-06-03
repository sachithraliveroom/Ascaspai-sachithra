import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import random
import hashlib
import json
import folium
from streamlit_folium import folium_static

def app():
    # Check permission for this page
    if "authenticated" not in st.session_state or not st.session_state.authenticated:
        st.error("Please log in to access this page.")
        return
    
    st.title("Blockchain-Based Supply Chain Traceability")
    st.write("Track agricultural products from farm to market with secure, immutable blockchain records")
    
    # Tabs for different functionality
    tabs = st.tabs(["Product Tracing", "Carbon Footprint", "Certification Verification", "Quality Checkpoints", "Analytics"])
    
    with tabs[0]:
        render_product_tracing()
    
    with tabs[1]:
        render_carbon_footprint()
    
    with tabs[2]:
        render_certification_verification()
    
    with tabs[3]:
        render_quality_checkpoints()
    
    with tabs[4]:
        render_blockchain_analytics()

def render_product_tracing():
    st.subheader("Product Tracing & Provenance")
    
    # Search options
    col1, col2 = st.columns(2)
    with col1:
        search_method = st.selectbox("Search Method", ["Batch ID", "QR Code", "Farm ID", "Product Category"])
    
    with col2:
        if search_method == "Batch ID":
            search_value = st.text_input("Enter Batch ID", "BATCH-2025-04-0127", key="product_tracing_batch_id")
        elif search_method == "QR Code":
            st.info("In a production environment, a QR code scanner would be available here.")
            search_value = st.text_input("Enter QR Code Value", "RICEBT20250427NP", key="product_tracing_qr")
        elif search_method == "Farm ID":
            search_value = st.text_input("Enter Farm ID", "FARM-NP-1024", key="product_tracing_farm_id")
        else:  # Product Category
            search_value = st.selectbox("Select Product Category", ["Rice", "Tea", "Vegetables", "Fruits", "Coconut", "Spices"], key="product_tracing_category")
    
    # Search button
    if st.button("Trace Product"):
        if search_method == "Batch ID" and search_value == "BATCH-2025-04-0127":
            render_sample_trace_results()
        elif search_method == "QR Code" and search_value == "RICEBT20250427NP":
            render_sample_trace_results()
        elif search_method == "Farm ID" and search_value == "FARM-NP-1024":
            # Show multiple batches from this farm
            render_farm_batches()
        elif search_method == "Product Category":
            # Show recent batches of this category
            render_category_batches(search_value)
        else:
            st.warning("No records found for the specified search criteria.")

def render_sample_trace_results():
    st.success("Product trace record found!")
    
    # Product overview
    st.write("### Product Overview")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.write("**Product:** Premium Basmati Rice")
        st.write("**Batch ID:** BATCH-2025-04-0127")
        st.write("**Origin:** Northern Province, Sri Lanka")
    with col2:
        st.write("**Harvest Date:** April 27, 2025")
        st.write("**Processing Date:** April 29, 2025")
        st.write("**Total Volume:** 12.5 tons")
    with col3:
        st.write("**Quality Grade:** Premium")
        st.write("**Certifications:** Organic, Fair Trade")
        st.write("**Blockchain Verifications:** 24")
    
    # Blockchain trail
    st.write("### Blockchain Trail")
    st.info("Each transaction in this product's journey is secured with blockchain technology, providing an immutable record of its provenance.")
    
    # Sample blockchain data
    blockchain_data = [
        {
            "timestamp": "2025-04-27 07:30:12",
            "transaction_type": "Harvest Record",
            "location": "Northern Rice Farm (9.6583, 80.0250)",
            "handler": "Farmer: K. Rajapaksa",
            "details": "12.5 tons of Basmati rice harvested. Moisture level: 24%, Initial quality check passed",
            "hash": "8f7d8c6b5a4e3d2c1b0a9f8e7d6c5b4a3f2e1d0c9b8a7f6e5d4c3b2a1f0e9d8c7",
            "previous_hash": "0000000000000000000000000000000000000000000000000000000000000000"
        },
        {
            "timestamp": "2025-04-28 10:15:45",
            "transaction_type": "Transport",
            "location": "Route: Northern Farm to Central Processing (9.2583, 80.1250)",
            "handler": "Transporter: NP Logistics",
            "details": "Cargo loaded into vehicle TR-45678. Temperature: 28°C, Humidity: 65%",
            "hash": "1a2b3c4d5e6f7g8h9i0j1k2l3m4n5o6p7q8r9s0t1u2v3w4x5y6z7a8b9c0d1e2f",
            "previous_hash": "8f7d8c6b5a4e3d2c1b0a9f8e7d6c5b4a3f2e1d0c9b8a7f6e5d4c3b2a1f0e9d8c7"
        },
        {
            "timestamp": "2025-04-29 08:45:30",
            "transaction_type": "Processing",
            "location": "Central Rice Mill (7.2906, 80.6337)",
            "handler": "Processor: Central Agro Processing Ltd",
            "details": "Cleaning and drying completed. Moisture reduced to 14%. 12.2 tons after cleaning.",
            "hash": "9s8r7q6p5o4n3m2l1k0j9i8h7g6f5e4d3c2b1a0z9y8x7w6v5u4t3s2r1q0p9o8n",
            "previous_hash": "1a2b3c4d5e6f7g8h9i0j1k2l3m4n5o6p7q8r9s0t1u2v3w4x5y6z7a8b9c0d1e2f"
        },
        {
            "timestamp": "2025-04-30 14:20:15",
            "transaction_type": "Quality Control",
            "location": "Central Rice Mill (7.2906, 80.6337)",
            "handler": "QC Inspector: A. Silva",
            "details": "Quality testing completed. Grade: Premium. Broken rice: 4.5%, Foreign matter: 0.2%",
            "hash": "5f4e3d2c1b0a9f8e7d6c5b4a3f2e1d0c9b8a7f6e5d4c3b2a1f0e9d8c7b6a5f4e",
            "previous_hash": "9s8r7q6p5o4n3m2l1k0j9i8h7g6f5e4d3c2b1a0z9y8x7w6v5u4t3s2r1q0p9o8n"
        },
        {
            "timestamp": "2025-05-01 09:30:45",
            "transaction_type": "Packaging",
            "location": "Central Rice Mill (7.2906, 80.6337)",
            "handler": "Packaging Supervisor: M. Fernando",
            "details": "Packaged into 25kg bags. Total packages: 488. QR codes applied to each package.",
            "hash": "2a3b4c5d6e7f8g9h0i1j2k3l4m5n6o7p8q9r0s1t2u3v4w5x6y7z8a9b0c1d2e3f",
            "previous_hash": "5f4e3d2c1b0a9f8e7d6c5b4a3f2e1d0c9b8a7f6e5d4c3b2a1f0e9d8c7b6a5f4e"
        },
        {
            "timestamp": "2025-05-02 12:15:30",
            "transaction_type": "Transport",
            "location": "Route: Mill to Distributor (7.5906, 80.3337)",
            "handler": "Transporter: Central Logistics Ltd",
            "details": "Shipment loaded into container CL-78956. Temperature: 26°C, Humidity: 60%",
            "hash": "7g6f5e4d3c2b1a0z9y8x7w6v5u4t3s2r1q0p9o8n7m6l5k4j3i2h1g0f9e8d7c6b",
            "previous_hash": "2a3b4c5d6e7f8g9h0i1j2k3l4m5n6o7p8q9r0s1t2u3v4w5x6y7z8a9b0c1d2e3f"
        },
        {
            "timestamp": "2025-05-03 10:45:20",
            "transaction_type": "Distribution Center",
            "location": "NorthEast Distribution Hub (8.3350, 80.5000)",
            "handler": "Warehouse Manager: T. Perera",
            "details": "Inventory received and stored. Warehouse section A-12. Temperature: 22°C, Humidity: 55%",
            "hash": "4d3c2b1a0z9y8x7w6v5u4t3s2r1q0p9o8n7m6l5k4j3i2h1g0f9e8d7c6b5a4d3c",
            "previous_hash": "7g6f5e4d3c2b1a0z9y8x7w6v5u4t3s2r1q0p9o8n7m6l5k4j3i2h1g0f9e8d7c6b"
        },
        {
            "timestamp": "2025-05-05 08:30:15",
            "transaction_type": "Retail Delivery",
            "location": "Northern Supermarket Chain (9.6583, 80.0250)",
            "handler": "Retail Manager: S. Gunawardena",
            "details": "200 packages (5 tons) received at retail location. Final quality check passed.",
            "hash": "0a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6q7r8s9t0u1v2w3x4y5z6a7b8c9d0e1f2",
            "previous_hash": "4d3c2b1a0z9y8x7w6v5u4t3s2r1q0p9o8n7m6l5k4j3i2h1g0f9e8d7c6b5a4d3c"
        },
    ]
    
    # Create blockchain visualization
    for i, block in enumerate(blockchain_data, 1):
        with st.expander(f"Block {i}: {block['transaction_type']} - {block['timestamp']}"):
            col1, col2 = st.columns(2)
            with col1:
                st.write(f"**Transaction Type:** {block['transaction_type']}")
                st.write(f"**Timestamp:** {block['timestamp']}")
                st.write(f"**Location:** {block['location']}")
                st.write(f"**Handler:** {block['handler']}")
                
            with col2:
                st.write(f"**Details:** {block['details']}")
                st.write(f"**Block Hash:** {block['hash'][:15]}...")
                st.write(f"**Previous Hash:** {block['previous_hash'][:15]}...")
                
                # Verification status (simulated)
                st.success("✓ Block Verified")
    
    # Supply chain map visualization
    st.write("### Supply Chain Journey Map")
    
    # Extract locations for the map
    locations = []
    for block in blockchain_data:
        # Parse location string to get coordinates
        loc_str = block['location']
        if "(" in loc_str and ")" in loc_str:
            coords_str = loc_str[loc_str.find("(")+1:loc_str.find(")")]
            try:
                lat, lon = map(float, coords_str.split(", "))
                locations.append({
                    "name": loc_str.split(" (")[0],
                    "lat": lat,
                    "lon": lon,
                    "type": block['transaction_type'],
                    "timestamp": block['timestamp']
                })
            except:
                continue
    
    # Create a map centered on Sri Lanka
    m = folium.Map(location=[7.8731, 80.7718], zoom_start=8)
    
    # Add location markers
    for i, loc in enumerate(locations):
        # Different colors for different transaction types
        if "Harvest" in loc['type']:
            color = "green"
            icon = "leaf"
        elif "Transport" in loc['type']:
            color = "blue"
            icon = "truck"
        elif "Processing" in loc['type'] or "Quality" in loc['type'] or "Packaging" in loc['type']:
            color = "orange"
            icon = "industry"
        elif "Distribution" in loc['type']:
            color = "purple"
            icon = "archive"
        elif "Retail" in loc['type']:
            color = "red"
            icon = "shopping-cart"
        else:
            color = "gray"
            icon = "info-sign"
        
        # Create marker
        folium.Marker(
            location=[loc['lat'], loc['lon']],
            popup=f"{loc['name']}<br>{loc['type']}<br>{loc['timestamp']}",
            icon=folium.Icon(color=color, icon=icon, prefix='fa'),
        ).add_to(m)
        
        # Add line to next location if not the last one
        if i < len(locations) - 1:
            next_loc = locations[i + 1]
            folium.PolyLine(
                locations=[[loc['lat'], loc['lon']], [next_loc['lat'], next_loc['lon']]],
                color=color,
                weight=3,
                opacity=0.7
            ).add_to(m)
    
    # Display the map
    folium_static(m)
    
    # Product details and certifications
    st.write("### Product Details & Certifications")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("#### Product Specifications")
        st.write("**Variety:** Basmati")
        st.write("**Cultivation Method:** Organic")
        st.write("**Grain Length:** Long (>7mm)")
        st.write("**Aromatics:** High")
        st.write("**Moisture Content:** 14%")
        st.write("**Broken Rice Percentage:** 4.5%")
        st.write("**Harvest Season:** Yala Season")
        
    with col2:
        st.write("#### Certifications & Standards")
        st.write("**Organic Certification:** SL-ORG-2025-782")
        st.write("**Fair Trade Certification:** FT-SL-2025-143")
        st.write("**ISO 22000:** Food Safety Management")
        st.write("**HACCP Certified:** Yes")
        st.write("**Export Standard:** Meets EU Requirements")
        st.write("**Chemical Analysis:** Pesticide-free")
        
        # Display certification badges
        col1, col2, col3 = st.columns(3)
        with col1:
            st.info("Organic Badge")
        with col2:
            st.info("Fair Trade Badge")
        with col3:
            st.info("HACCP Badge")
    
    # Farmer information
    st.write("### Producer Information")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Farm:** Northern Rice Farm")
        st.write("**Farmer:** K. Rajapaksa")
        st.write("**Location:** Northern Province, Sri Lanka")
        st.write("**Farming Experience:** 15 years")
        st.write("**Sustainable Practices:** Water conservation, Organic fertilizers")
        
    with col2:
        st.info("Farmer profile and story would be displayed here, connecting consumers with the producers of their food.")
        
        # Farmer support information
        st.write("By purchasing this product, you're supporting small-scale farmers and sustainable agricultural practices in Sri Lanka.")
    
    # Verification actions
    st.write("### Verify Authenticity")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("Verify on Blockchain"):
            st.success("Product authenticity verified on blockchain!")
    
    with col2:
        if st.button("Check Certification"):
            st.success("All certifications are valid and current.")
    
    with col3:
        if st.button("Download Certificate"):
            st.info("Product certificate would be downloaded.")

def render_farm_batches():
    st.success("Farm records found!")
    
    # Farm information
    st.write("### Farm Information")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.write("**Farm ID:** FARM-NP-1024")
        st.write("**Farm Name:** Northern Rice Farm")
        st.write("**Owner:** K. Rajapaksa")
    with col2:
        st.write("**Location:** Northern Province, Sri Lanka")
        st.write("**Total Area:** 15.7 hectares")
        st.write("**Primary Crops:** Rice, Vegetables")
    with col3:
        st.write("**Certifications:** Organic, Fair Trade")
        st.write("**Established:** 2010")
        st.write("**Blockchain Entries:** 128")
    
    # Recent batches
    st.write("### Recent Product Batches")
    
    batches = [
        {"batch_id": "BATCH-2025-04-0127", "product": "Premium Basmati Rice", "harvest_date": "2025-04-27", "volume": "12.5 tons", "status": "In Retail", "quality": "Premium"},
        {"batch_id": "BATCH-2025-03-0089", "product": "White Rice", "harvest_date": "2025-03-15", "volume": "10.2 tons", "status": "Sold", "quality": "Standard"},
        {"batch_id": "BATCH-2025-02-0042", "product": "Red Rice", "harvest_date": "2025-02-10", "volume": "8.5 tons", "status": "Sold", "quality": "Premium"},
        {"batch_id": "BATCH-2025-01-0018", "product": "Mixed Vegetables", "harvest_date": "2025-01-25", "volume": "4.8 tons", "status": "Sold", "quality": "Standard"},
        {"batch_id": "BATCH-2024-12-0156", "product": "Basmati Rice", "harvest_date": "2024-12-12", "volume": "11.0 tons", "status": "Sold", "quality": "Premium"}
    ]
    
    # Create dataframe
    batches_df = pd.DataFrame(batches)
    
    # Display table
    st.dataframe(batches_df)
    
    # Select batch to trace
    selected_batch = st.selectbox("Select Batch to Trace", batches_df["batch_id"])
    
    if st.button("Trace Selected Batch"):
        if selected_batch == "BATCH-2025-04-0127":
            render_sample_trace_results()
        else:
            st.info(f"Tracing information for {selected_batch} would be displayed here.")

def render_category_batches(category):
    st.success(f"{category} products found!")
    
    # Category information
    st.write(f"### {category} Products")
    
    # Display statistics
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Active Batches", "48")
    with col2:
        st.metric("Total Volume", "560 tons")
    with col3:
        st.metric("Avg. Quality Score", "87/100")
    
    # Recent batches
    st.write("### Recent Product Batches")
    
    # Generate sample data based on category
    if category == "Rice":
        batches = [
            {"batch_id": "BATCH-2025-04-0127", "product": "Premium Basmati Rice", "farm": "Northern Rice Farm", "harvest_date": "2025-04-27", "volume": "12.5 tons", "status": "In Retail"},
            {"batch_id": "BATCH-2025-04-0135", "product": "White Rice", "farm": "Eastern Rice Producers", "harvest_date": "2025-04-28", "volume": "18.2 tons", "status": "In Distribution"},
            {"batch_id": "BATCH-2025-04-0142", "product": "Red Rice", "farm": "Central Highland Farm", "harvest_date": "2025-04-30", "volume": "9.8 tons", "status": "In Processing"},
            {"batch_id": "BATCH-2025-04-0118", "product": "Basmati Rice", "farm": "Northern Cooperative", "harvest_date": "2025-04-25", "volume": "22.5 tons", "status": "In Retail"},
            {"batch_id": "BATCH-2025-04-0105", "product": "Samba Rice", "farm": "Southern Rice Growers", "harvest_date": "2025-04-22", "volume": "15.0 tons", "status": "In Distribution"}
        ]
    elif category == "Tea":
        batches = [
            {"batch_id": "BATCH-2025-04-0201", "product": "Premium Black Tea", "farm": "Highland Tea Estate", "harvest_date": "2025-04-28", "volume": "5.2 tons", "status": "In Processing"},
            {"batch_id": "BATCH-2025-04-0195", "product": "Green Tea", "farm": "Central Hills Estate", "harvest_date": "2025-04-26", "volume": "3.8 tons", "status": "In Packaging"},
            {"batch_id": "BATCH-2025-04-0187", "product": "White Tea", "farm": "Nuwara Hill Garden", "harvest_date": "2025-04-25", "volume": "1.2 tons", "status": "In Distribution"},
            {"batch_id": "BATCH-2025-04-0176", "product": "Black Tea", "farm": "Uva Highland Estate", "harvest_date": "2025-04-23", "volume": "4.5 tons", "status": "In Retail"},
            {"batch_id": "BATCH-2025-04-0168", "product": "Herbal Tea Mix", "farm": "Southern Tea Garden", "harvest_date": "2025-04-22", "volume": "2.0 tons", "status": "In Distribution"}
        ]
    elif category == "Coconut":
        batches = [
            {"batch_id": "BATCH-2025-04-0302", "product": "King Coconuts", "farm": "Western Coconut Grove", "harvest_date": "2025-04-29", "volume": "25.0 tons", "status": "In Distribution"},
            {"batch_id": "BATCH-2025-04-0298", "product": "Coconut Oil", "farm": "Northwestern Processors", "harvest_date": "2025-04-28", "volume": "8.5 tons", "status": "In Packaging"},
            {"batch_id": "BATCH-2025-04-0285", "product": "Desiccated Coconut", "farm": "Southern Coconut Farm", "harvest_date": "2025-04-26", "volume": "12.0 tons", "status": "In Processing"},
            {"batch_id": "BATCH-2025-04-0274", "product": "Fresh Coconuts", "farm": "Northwestern Plantation", "harvest_date": "2025-04-25", "volume": "30.0 tons", "status": "In Retail"},
            {"batch_id": "BATCH-2025-04-0269", "product": "Coconut Flour", "farm": "Western Processors", "harvest_date": "2025-04-24", "volume": "5.5 tons", "status": "In Distribution"}
        ]
    elif category == "Vegetables":
        batches = [
            {"batch_id": "BATCH-2025-04-0423", "product": "Organic Tomatoes", "farm": "Central Vegetable Farm", "harvest_date": "2025-04-30", "volume": "8.2 tons", "status": "In Processing"},
            {"batch_id": "BATCH-2025-04-0418", "product": "Green Beans", "farm": "Uva Highlands Farm", "harvest_date": "2025-04-29", "volume": "6.5 tons", "status": "In Distribution"},
            {"batch_id": "BATCH-2025-04-0410", "product": "Carrots", "farm": "Nuwara Vegetable Garden", "harvest_date": "2025-04-28", "volume": "7.8 tons", "status": "In Processing"},
            {"batch_id": "BATCH-2025-04-0405", "product": "Bell Peppers", "farm": "Western Greenhouse", "harvest_date": "2025-04-27", "volume": "4.2 tons", "status": "In Retail"},
            {"batch_id": "BATCH-2025-04-0392", "product": "Mixed Greens", "farm": "Eastern Organic Farm", "harvest_date": "2025-04-26", "volume": "3.5 tons", "status": "In Packaging"}
        ]
    elif category == "Fruits":
        batches = [
            {"batch_id": "BATCH-2025-04-0518", "product": "Mangoes", "farm": "Eastern Fruit Orchard", "harvest_date": "2025-04-30", "volume": "12.5 tons", "status": "In Processing"},
            {"batch_id": "BATCH-2025-04-0510", "product": "Pineapples", "farm": "Southern Plantation", "harvest_date": "2025-04-29", "volume": "18.0 tons", "status": "In Distribution"},
            {"batch_id": "BATCH-2025-04-0502", "product": "Papaya", "farm": "Northwestern Farm", "harvest_date": "2025-04-28", "volume": "9.5 tons", "status": "In Retail"},
            {"batch_id": "BATCH-2025-04-0495", "product": "Bananas", "farm": "Southern Hills Estate", "harvest_date": "2025-04-27", "volume": "22.0 tons", "status": "In Distribution"},
            {"batch_id": "BATCH-2025-04-0486", "product": "Rambutan", "farm": "Western Fruit Garden", "harvest_date": "2025-04-26", "volume": "7.5 tons", "status": "In Processing"}
        ]
    else:  # Spices
        batches = [
            {"batch_id": "BATCH-2025-04-0615", "product": "Ceylon Cinnamon", "farm": "Central Spice Garden", "harvest_date": "2025-04-29", "volume": "2.8 tons", "status": "In Processing"},
            {"batch_id": "BATCH-2025-04-0608", "product": "Black Pepper", "farm": "Southern Spice Farm", "harvest_date": "2025-04-28", "volume": "3.5 tons", "status": "In Packaging"},
            {"batch_id": "BATCH-2025-04-0602", "product": "Cardamom", "farm": "Highland Spice Estate", "harvest_date": "2025-04-27", "volume": "1.2 tons", "status": "In Distribution"},
            {"batch_id": "BATCH-2025-04-0595", "product": "Cloves", "farm": "Western Spice Garden", "harvest_date": "2025-04-26", "volume": "0.8 tons", "status": "In Processing"},
            {"batch_id": "BATCH-2025-04-0589", "product": "Nutmeg", "farm": "Sabaragamuwa Farm", "harvest_date": "2025-04-25", "volume": "1.5 tons", "status": "In Retail"}
        ]
    
    # Create dataframe
    batches_df = pd.DataFrame(batches)
    
    # Display table
    st.dataframe(batches_df)
    
    # Select batch to trace
    selected_batch = st.selectbox("Select Batch to Trace", batches_df["batch_id"])
    
    if st.button("Trace Selected Batch"):
        if selected_batch == "BATCH-2025-04-0127":
            render_sample_trace_results()
        else:
            st.info(f"Tracing information for {selected_batch} would be displayed here.")
    
    # Category analytics
    st.write(f"### {category} Supply Chain Analytics")
    
    # Sample analytics visualization
    col1, col2 = st.columns(2)
    
    with col1:
        # Status distribution
        status_counts = batches_df['status'].value_counts().reset_index()
        status_counts.columns = ['Status', 'Count']
        
        fig = px.pie(status_counts, values='Count', names='Status',
                   title=f"Current {category} Batch Status Distribution")
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Volume by farm
        volume_data = batches_df.copy()
        # Extract numeric volume
        volume_data['Volume (tons)'] = volume_data['volume'].str.extract('(\d+\.\d+|\d+)').astype(float)
        
        fig = px.bar(volume_data, x='farm', y='Volume (tons)',
                   title=f"{category} Volume by Farm",
                   labels={"farm": "Farm", "Volume (tons)": "Volume (tons)"})
        st.plotly_chart(fig, use_container_width=True)

def render_carbon_footprint():
    st.subheader("Carbon Footprint Tracking")
    
    st.write("""
    This module tracks the carbon footprint of agricultural products throughout the supply chain. 
    Each stage of the product journey is analyzed for its environmental impact, providing transparency 
    to consumers and helping suppliers identify opportunities for sustainability improvements.
    """)
    
    # Product selection
    col1, col2 = st.columns(2)
    with col1:
        product_category = st.selectbox("Product Category", ["Rice", "Tea", "Coconut", "Vegetables", "Fruits", "Spices"])
    
    with col2:
        if product_category == "Rice":
            product = st.selectbox("Specific Product", ["Premium Basmati Rice", "White Rice", "Red Rice", "Samba Rice"])
        elif product_category == "Tea":
            product = st.selectbox("Specific Product", ["Premium Black Tea", "Green Tea", "White Tea", "Herbal Tea Mix"])
        elif product_category == "Coconut":
            product = st.selectbox("Specific Product", ["Fresh Coconuts", "Coconut Oil", "Desiccated Coconut", "Coconut Flour"])
        elif product_category == "Vegetables":
            product = st.selectbox("Specific Product", ["Organic Tomatoes", "Green Beans", "Carrots", "Mixed Vegetables"])
        elif product_category == "Fruits":
            product = st.selectbox("Specific Product", ["Mangoes", "Pineapples", "Bananas", "Papaya"])
        else:  # Spices
            product = st.selectbox("Specific Product", ["Ceylon Cinnamon", "Black Pepper", "Cardamom", "Cloves"])
    
    # Batch selection
    batch_id = st.text_input("Batch ID (optional)", "BATCH-2025-04-0127", key="carbon_footprint_batch_id")
    
    # Analysis button
    if st.button("Analyze Carbon Footprint"):
        if product == "Premium Basmati Rice" and batch_id == "BATCH-2025-04-0127":
            render_sample_carbon_footprint()
        else:
            # Render a different sample
            st.info(f"Carbon footprint analysis for {product} would be displayed here.")
            
            # Placeholder visualization
            st.write("### Carbon Footprint Summary")
            
            # Generate random data
            stages = ["Farming", "Processing", "Packaging", "Transportation", "Retail"]
            emissions = [random.uniform(0.2, 0.5), random.uniform(0.1, 0.3), 
                       random.uniform(0.05, 0.2), random.uniform(0.2, 0.6), 
                       random.uniform(0.05, 0.1)]
            
            # Create chart
            fig = px.bar(x=stages, y=emissions,
                       title=f"Carbon Footprint Breakdown for {product}",
                       labels={"x": "Supply Chain Stage", "y": "CO₂e (kg) per kg of product"})
            st.plotly_chart(fig, use_container_width=True)
            
            # Total footprint
            total_emissions = sum(emissions)
            st.metric("Total Carbon Footprint", f"{total_emissions:.2f} kg CO₂e per kg of product")

def render_sample_carbon_footprint():
    st.success("Carbon footprint data found for Premium Basmati Rice (BATCH-2025-04-0127)")
    
    # Product overview
    st.write("### Product Carbon Footprint Overview")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.write("**Product:** Premium Basmati Rice")
        st.write("**Batch ID:** BATCH-2025-04-0127")
        st.write("**Producer:** Northern Rice Farm")
    with col2:
        st.write("**Total CO₂e:** 1.24 kg per kg of product")
        st.write("**Water Usage:** 1,850 liters per kg")
        st.write("**Land Use:** 1.2 m² per kg")
    with col3:
        st.write("**Carbon Rating:** B (Low-Medium)")
        st.write("**Compared to Average:** 27% lower")
        st.write("**Last Updated:** May 3, 2025")
    
    # Carbon footprint breakdown
    st.write("### Carbon Footprint Breakdown")
    
    # Sample data
    carbon_data = {
        "Stage": ["Farming", "Processing", "Packaging", "Transportation", "Retail"],
        "Emissions": [0.45, 0.32, 0.17, 0.25, 0.05],
        "Description": [
            "Includes land preparation, irrigation, fertilizers, and harvesting",
            "Includes cleaning, drying, and milling",
            "Includes production of packaging materials and packaging process",
            "Includes transportation from farm to processing facility to distribution centers to retail",
            "Includes retail storage and refrigeration"
        ],
        "Improvement": [
            "Organic farming methods reduced emissions by 18%",
            "Solar-powered drying reduced emissions by 15%",
            "Recyclable packaging reduced emissions by 12%",
            "Optimized logistics reduced emissions by 10%",
            "Energy-efficient storage reduced emissions by 5%"
        ]
    }
    
    # Create DataFrame
    carbon_df = pd.DataFrame(carbon_data)
    
    # Create stacked bar chart
    fig = px.bar(carbon_df, x="Stage", y="Emissions",
               title="Carbon Footprint Breakdown (kg CO₂e per kg of product)",
               labels={"Stage": "Supply Chain Stage", "Emissions": "CO₂e (kg)"},
               color="Stage",
               color_discrete_sequence=px.colors.qualitative.Bold)
    
    # Add a line for industry average
    industry_avg = [0.55, 0.38, 0.20, 0.45, 0.12]
    total_avg = sum(industry_avg)
    
    for i, stage in enumerate(carbon_df["Stage"]):
        fig.add_trace(go.Scatter(
            x=[stage],
            y=[industry_avg[i]],
            mode="markers",
            marker=dict(symbol="line-ns", size=10, color="red", line=dict(width=2)),
            name="Industry Average" if i == 0 else None,
            showlegend=(i == 0)
        ))
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Total footprint comparison
    total_emissions = sum(carbon_df["Emissions"])
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("This Product", f"{total_emissions:.2f} kg CO₂e")
    with col2:
        st.metric("Industry Average", f"{total_avg:.2f} kg CO₂e", delta=f"{((total_emissions-total_avg)/total_avg*100):.1f}%")
    with col3:
        sustainability_score = int(100 - (total_emissions/total_avg*100))
        st.metric("Sustainability Score", f"{sustainability_score}/100")
    
    # Detailed breakdown table
    st.write("### Detailed Carbon Footprint Analysis")
    st.dataframe(carbon_df)
    
    # Carbon footprint over time
    st.write("### Carbon Footprint Reduction Over Time")
    
    # Sample historical data
    historical_data = {
        "Year": [2021, 2022, 2023, 2024, 2025],
        "Total Emissions": [1.85, 1.65, 1.48, 1.36, 1.24]
    }
    
    hist_df = pd.DataFrame(historical_data)
    
    # Calculate reduction percentage
    base_emissions = historical_data["Total Emissions"][0]
    current_emissions = historical_data["Total Emissions"][-1]
    reduction_pct = ((base_emissions - current_emissions) / base_emissions) * 100
    
    # Create line chart
    fig = px.line(hist_df, x="Year", y="Total Emissions",
                title=f"Carbon Footprint Reduction ({reduction_pct:.1f}% over 5 years)",
                labels={"Year": "Year", "Total Emissions": "CO₂e (kg) per kg of product"},
                markers=True)
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Sustainable practices
    st.write("### Sustainability Initiatives")
    
    sustainable_practices = [
        {
            "practice": "Organic Farming Methods",
            "description": "Using natural fertilizers and pest management techniques",
            "impact": "18% reduction in farming emissions",
            "implementation": "Fully implemented in 2023"
        },
        {
            "practice": "Solar-Powered Processing",
            "description": "Solar panels installed at the processing facility",
            "impact": "15% reduction in processing emissions",
            "implementation": "Implemented in 2024"
        },
        {
            "practice": "Water Conservation",
            "description": "Drip irrigation and rainwater harvesting",
            "impact": "25% reduction in water usage",
            "implementation": "Implemented in 2022"
        },
        {
            "practice": "Optimized Logistics",
            "description": "Route optimization and full-load transportation",
            "impact": "10% reduction in transportation emissions",
            "implementation": "Implemented in 2024"
        },
        {
            "practice": "Recyclable Packaging",
            "description": "Using recyclable and biodegradable packaging materials",
            "impact": "12% reduction in packaging emissions",
            "implementation": "Implemented in 2023"
        }
    ]
    
    # Create expandable sections for each practice
    for practice in sustainable_practices:
        with st.expander(practice["practice"]):
            st.write(f"**Description:** {practice['description']}")
            st.write(f"**Environmental Impact:** {practice['impact']}")
            st.write(f"**Implementation Status:** {practice['implementation']}")
    
    # Sustainability certification
    st.write("### Sustainability Certification")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.success("✓ Low Carbon Footprint Certified")
        st.success("✓ Water Stewardship Program Participant")
        st.success("✓ Sustainable Agriculture Certified")
    
    with col2:
        st.info("Sustainability badges and certificates would be displayed here.")
        
        if st.button("Verify Sustainability Claims"):
            st.success("All sustainability claims are verified and recorded on blockchain.")

def render_certification_verification():
    st.subheader("Certification & Standards Verification")
    
    st.write("""
    This module provides transparent verification of agricultural certifications and standards compliance.
    All certification data is securely recorded on blockchain, allowing for instant verification and 
    providing confidence in the authenticity of product claims.
    """)
    
    # Search options
    col1, col2 = st.columns(2)
    with col1:
        search_option = st.selectbox("Search By", ["Batch ID", "Certificate Number", "Farm/Producer", "Product Category"])
    
    with col2:
        if search_option == "Batch ID":
            search_value = st.text_input("Enter Batch ID", "BATCH-2025-04-0127", key="cert_batch_id")
        elif search_option == "Certificate Number":
            search_value = st.text_input("Enter Certificate Number", "SL-ORG-2025-782", key="cert_number")
        elif search_option == "Farm/Producer":
            search_value = st.text_input("Enter Farm/Producer Name", "Northern Rice Farm", key="cert_farm_name")
        else:  # Product Category
            search_value = st.selectbox("Select Product Category", ["Rice", "Tea", "Coconut", "Vegetables", "Fruits", "Spices"], key="cert_product_category")
    
    # Search button
    if st.button("Verify Certification"):
        if (search_option == "Batch ID" and search_value == "BATCH-2025-04-0127") or \
           (search_option == "Certificate Number" and search_value == "SL-ORG-2025-782") or \
           (search_option == "Farm/Producer" and search_value == "Northern Rice Farm"):
            render_sample_certification()
        else:
            st.info(f"Certification verification for {search_value} would be displayed here.")

def render_sample_certification():
    st.success("Certificate verification successful!")
    
    # Product and certificate overview
    st.write("### Certificate Overview")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.write("**Product:** Premium Basmati Rice")
        st.write("**Batch ID:** BATCH-2025-04-0127")
        st.write("**Producer:** Northern Rice Farm")
    with col2:
        st.write("**Certificate Type:** Organic")
        st.write("**Certificate Number:** SL-ORG-2025-782")
        st.write("**Certifying Body:** Sri Lanka Organic Certification Authority")
    with col3:
        st.write("**Issue Date:** January 15, 2025")
        st.write("**Expiry Date:** January 14, 2026")
        st.write("**Status:** Valid & Active")
    
    # Certificate details
    st.write("### Certificate Details")
    
    # Certificate verification on blockchain
    verification_data = {
        "certificate_hash": "8d7c6b5a4e3d2c1b0a9f8e7d6c5b4a3f2e1d0c9b8a7f6e5d4c3b2a1",
        "issuer_id": "SLOCA-AUTH-2025",
        "subject_id": "FARM-NP-1024",
        "timestamp": "2025-01-15 09:28:45",
        "valid_from": "2025-01-15",
        "valid_until": "2026-01-14",
        "certificate_type": "ORGANIC_PRODUCTION",
        "verification_count": 24,
        "last_verified": "2025-05-03 14:22:16",
        "blockchain_id": "0x7d8c6b5a4e3d2c1b0a9f8e7d6c5b4a3f2e1d0c9b8a7"
    }
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("#### Blockchain Verification")
        st.write(f"**Certificate Hash:** {verification_data['certificate_hash']}")
        st.write(f"**Blockchain ID:** {verification_data['blockchain_id']}")
        st.write(f"**Timestamp:** {verification_data['timestamp']}")
        st.write(f"**Verification Count:** {verification_data['verification_count']}")
        st.write(f"**Last Verified:** {verification_data['last_verified']}")
    
    with col2:
        st.write("#### Certificate Authenticity")
        st.success("✓ Certificate is authentic and valid")
        st.success("✓ Issuer is authorized and accredited")
        st.success("✓ Certificate has not been tampered with")
        st.success("✓ Certificate is not expired")
        
        if st.button("View Certificate Document"):
            st.info("Certificate document would be displayed here.")
    
    # Certification standards
    st.write("### Certification Standards & Requirements")
    
    standards = [
        {
            "standard": "Organic Farming Practices",
            "requirement": "No synthetic pesticides or fertilizers",
            "compliance": "Full Compliance",
            "verification_method": "Soil testing, site inspection"
        },
        {
            "standard": "GMO-Free Production",
            "requirement": "No genetically modified organisms",
            "compliance": "Full Compliance",
            "verification_method": "Seed verification, lab testing"
        },
        {
            "standard": "Sustainable Water Use",
            "requirement": "Responsible irrigation practices",
            "compliance": "Full Compliance",
            "verification_method": "Water usage monitoring, site inspection"
        },
        {
            "standard": "Biodiversity Preservation",
            "requirement": "Maintaining natural habitats and biodiversity",
            "compliance": "Full Compliance",
            "verification_method": "Ecological assessment, site inspection"
        },
        {
            "standard": "Soil Health Management",
            "requirement": "Practices to maintain and improve soil health",
            "compliance": "Full Compliance",
            "verification_method": "Soil testing, inspection of records"
        }
    ]
    
    # Create DataFrame
    standards_df = pd.DataFrame(standards)
    
    # Display table
    st.dataframe(standards_df)
    
    # Inspection history
    st.write("### Inspection & Audit History")
    
    inspections = [
        {
            "date": "2025-01-10",
            "inspector": "A. Perera (SLOCA)",
            "type": "Certification Inspection",
            "findings": "Full compliance with all standards",
            "outcome": "Certificate Issued"
        },
        {
            "date": "2024-09-15",
            "inspector": "S. Fernando (SLOCA)",
            "type": "Surprise Inspection",
            "findings": "No issues found",
            "outcome": "Continued Certification"
        },
        {
            "date": "2024-07-22",
            "inspector": "D. Silva (SLOCA)",
            "type": "Soil Testing",
            "findings": "Soil health within organic parameters",
            "outcome": "Continued Certification"
        },
        {
            "date": "2024-04-08",
            "inspector": "A. Perera (SLOCA)",
            "type": "Quarterly Inspection",
            "findings": "Minor documentation issues",
            "outcome": "Issues Resolved"
        },
        {
            "date": "2024-01-12",
            "inspector": "A. Perera (SLOCA)",
            "type": "Certification Inspection",
            "findings": "Full compliance with all standards",
            "outcome": "Certificate Renewed"
        }
    ]
    
    # Create DataFrame
    inspections_df = pd.DataFrame(inspections)
    
    # Display table
    st.dataframe(inspections_df)
    
    # Certification network visualization
    st.write("### Certification Network")
    
    st.info("Interactive network visualization would show relationships between certified entities, auditors, and certifying bodies.")
    
    # Certificate verification actions
    st.write("### Verification Actions")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("Verify on Blockchain"):
            st.success("Certificate authenticity verified on blockchain!")
    
    with col2:
        if st.button("Check Accreditation"):
            st.success("Sri Lanka Organic Certification Authority is an accredited certifier.")
    
    with col3:
        if st.button("Download Verification Report"):
            st.info("Verification report would be downloaded.")

def render_quality_checkpoints():
    st.subheader("Quality Assurance Checkpoints")
    
    st.write("""
    This module tracks quality assurance checkpoints throughout the agricultural supply chain.
    Each product batch is tested at critical points to ensure quality, safety, and compliance with standards.
    All test results are recorded on blockchain for complete transparency.
    """)
    
    # Product selection
    col1, col2 = st.columns(2)
    with col1:
        product_category = st.selectbox("Product Category", ["Rice", "Tea", "Coconut", "Vegetables", "Fruits", "Spices"], key='qa_cat')
    
    with col2:
        if product_category == "Rice":
            product = st.selectbox("Specific Product", ["Premium Basmati Rice", "White Rice", "Red Rice", "Samba Rice"], key='qa_prod')
        elif product_category == "Tea":
            product = st.selectbox("Specific Product", ["Premium Black Tea", "Green Tea", "White Tea", "Herbal Tea Mix"], key='qa_prod')
        elif product_category == "Coconut":
            product = st.selectbox("Specific Product", ["Fresh Coconuts", "Coconut Oil", "Desiccated Coconut", "Coconut Flour"], key='qa_prod')
        elif product_category == "Vegetables":
            product = st.selectbox("Specific Product", ["Organic Tomatoes", "Green Beans", "Carrots", "Mixed Vegetables"], key='qa_prod')
        elif product_category == "Fruits":
            product = st.selectbox("Specific Product", ["Mangoes", "Pineapples", "Bananas", "Papaya"], key='qa_prod')
        else:  # Spices
            product = st.selectbox("Specific Product", ["Ceylon Cinnamon", "Black Pepper", "Cardamom", "Cloves"], key='qa_prod')
    
    # Batch selection
    batch_id = st.text_input("Batch ID (optional)", "BATCH-2025-04-0127", key='qa_batch')
    
    # View quality checkpoints
    if st.button("View Quality Checkpoints"):
        if product == "Premium Basmati Rice" and batch_id == "BATCH-2025-04-0127":
            render_sample_quality_checkpoints()
        else:
            # Render a different sample
            st.info(f"Quality checkpoint data for {product} would be displayed here.")

def render_sample_quality_checkpoints():
    st.success("Quality data found for Premium Basmati Rice (BATCH-2025-04-0127)")
    
    # Product overview
    st.write("### Product Quality Overview")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.write("**Product:** Premium Basmati Rice")
        st.write("**Batch ID:** BATCH-2025-04-0127")
        st.write("**Producer:** Northern Rice Farm")
    with col2:
        st.write("**Quality Grade:** Premium")
        st.write("**Quality Score:** 92/100")
        st.write("**Checkpoints Passed:** 24/24")
    with col3:
        st.write("**Safety Testing:** Passed")
        st.write("**Shelf Life:** 24 months")
        st.write("**Last Updated:** May 3, 2025")
    
    # Quality checkpoints
    st.write("### Quality Checkpoint Timeline")
    
    # Sample quality checkpoint data
    checkpoints = [
        {
            "date": "2025-04-27 07:30:00",
            "stage": "Harvest",
            "location": "Northern Rice Farm",
            "test_type": "Initial Quality Assessment",
            "parameters": "Moisture, Maturity, Visual Inspection",
            "results": "Moisture: 24%, Maturity: Optimal, Visual: Good",
            "inspector": "K. Rajapaksa (Farmer)",
            "blockchain_id": "0x8f7d8c6b5a4e3d2c1b0a9f8e7d6c5b4a3f2e1d0c9"
        },
        {
            "date": "2025-04-28 10:30:00",
            "stage": "Transport",
            "location": "Logistics Vehicle",
            "test_type": "Transport Conditions",
            "parameters": "Temperature, Humidity, Container Integrity",
            "results": "Temp: 28°C, Humidity: 65%, Container: Sealed",
            "inspector": "P. Samarasinghe (NP Logistics)",
            "blockchain_id": "0x7c6b5a4e3d2c1b0a9f8e7d6c5b4a3f2e1d0c9b8a7"
        },
        {
            "date": "2025-04-29 09:00:00",
            "stage": "Processing Intake",
            "location": "Central Rice Mill",
            "test_type": "Pre-Processing Quality Check",
            "parameters": "Moisture, Impurities, Broken Grains, Color",
            "results": "Moisture: 24%, Impurities: 0.8%, Broken: 2.1%, Color: Consistent",
            "inspector": "A. Fernando (Quality Inspector)",
            "blockchain_id": "0x6b5a4e3d2c1b0a9f8e7d6c5b4a3f2e1d0c9b8a7f6"
        },
        {
            "date": "2025-04-29 14:00:00",
            "stage": "Drying",
            "location": "Central Rice Mill",
            "test_type": "Moisture Monitoring",
            "parameters": "Moisture Content, Drying Conditions",
            "results": "Initial: 24%, Final: 14%, Conditions: Optimal",
            "inspector": "B. Chandrasekara (Processing Technician)",
            "blockchain_id": "0x5a4e3d2c1b0a9f8e7d6c5b4a3f2e1d0c9b8a7f6e5"
        },
        {
            "date": "2025-04-30 08:30:00",
            "stage": "Milling",
            "location": "Central Rice Mill",
            "test_type": "Milling Quality",
            "parameters": "Broken Percentage, Head Rice Yield, Whiteness",
            "results": "Broken: 4.5%, Head Rice: 65%, Whiteness: 38 degree",
            "inspector": "B. Chandrasekara (Processing Technician)",
            "blockchain_id": "0x4e3d2c1b0a9f8e7d6c5b4a3f2e1d0c9b8a7f6e5d4"
        },
        {
            "date": "2025-04-30 14:20:00",
            "stage": "Quality Control",
            "location": "Central Rice Mill",
            "test_type": "Comprehensive Quality Analysis",
            "parameters": "Physical Properties, Chemical Analysis, Contaminants",
            "results": "Physical: Premium Grade, Chemical: Within standards, Contaminants: None detected",
            "inspector": "A. Silva (QC Inspector)",
            "blockchain_id": "0x3d2c1b0a9f8e7d6c5b4a3f2e1d0c9b8a7f6e5d4c3"
        },
        {
            "date": "2025-05-01 10:00:00",
            "stage": "Packaging",
            "location": "Central Rice Mill",
            "test_type": "Package Integrity & Labeling",
            "parameters": "Package Seal, Labeling Accuracy, Weight",
            "results": "Seal: Intact, Labeling: Accurate, Weight: 25kg ±0.1kg",
            "inspector": "M. Fernando (Packaging Supervisor)",
            "blockchain_id": "0x2c1b0a9f8e7d6c5b4a3f2e1d0c9b8a7f6e5d4c3b2"
        },
        {
            "date": "2025-05-02 13:00:00",
            "stage": "Transport",
            "location": "Logistics Vehicle",
            "test_type": "Transport Conditions",
            "parameters": "Temperature, Humidity, Container Integrity",
            "results": "Temp: 26°C, Humidity: 60%, Container: Sealed",
            "inspector": "R. Jayawardena (Central Logistics)",
            "blockchain_id": "0x1b0a9f8e7d6c5b4a3f2e1d0c9b8a7f6e5d4c3b2a1"
        },
        {
            "date": "2025-05-03 11:00:00",
            "stage": "Distribution Center",
            "location": "NorthEast Distribution Hub",
            "test_type": "Receiving Inspection",
            "parameters": "Package Integrity, Quantity, Documentation",
            "results": "Packages: Intact, Quantity: Verified, Documentation: Complete",
            "inspector": "T. Perera (Warehouse Manager)",
            "blockchain_id": "0x0a9f8e7d6c5b4a3f2e1d0c9b8a7f6e5d4c3b2a1f0"
        },
        {
            "date": "2025-05-05 09:00:00",
            "stage": "Retail",
            "location": "Northern Supermarket Chain",
            "test_type": "Retail Quality Check",
            "parameters": "Package Integrity, Visual Inspection, Shelf Life",
            "results": "Packages: Intact, Visual: Excellent, Shelf Life: Valid",
            "inspector": "S. Gunawardena (Retail Manager)",
            "blockchain_id": "0x9f8e7d6c5b4a3f2e1d0c9b8a7f6e5d4c3b2a1f0e9"
        }
    ]
    
    # Create DataFrame
    checkpoints_df = pd.DataFrame(checkpoints)
    
    # Format DataFrame
    formatted_checkpoints = checkpoints_df.copy()
    formatted_checkpoints["blockchain_id"] = formatted_checkpoints["blockchain_id"].apply(lambda x: x[:10] + "...")
    
    # Create timeline visualization
    fig = go.Figure()
    
    # Add events to timeline
    for i, checkpoint in enumerate(checkpoints):
        # Different colors for different stages
        if "Harvest" in checkpoint["stage"]:
            color = "green"
        elif "Transport" in checkpoint["stage"]:
            color = "blue"
        elif "Processing" in checkpoint["stage"] or "Milling" in checkpoint["stage"] or "Drying" in checkpoint["stage"]:
            color = "orange"
        elif "Quality" in checkpoint["stage"] or "Packaging" in checkpoint["stage"]:
            color = "purple"
        elif "Distribution" in checkpoint["stage"] or "Retail" in checkpoint["stage"]:
            color = "red"
        else:
            color = "gray"
        
        # Add checkpoint to timeline
        fig.add_trace(go.Scatter(
            x=[checkpoint["date"]],
            y=[0],
            mode="markers",
            marker=dict(
                size=20,
                color=color,
                symbol="circle"
            ),
            name=checkpoint["stage"],
            text=f"{checkpoint['stage']}: {checkpoint['test_type']}",
            hoverinfo="text"
        ))
    
    # Configure layout
    fig.update_layout(
        title="Quality Checkpoint Timeline",
        xaxis=dict(
            title="Date",
            type="date"
        ),
        yaxis=dict(
            visible=False
        ),
        showlegend=True,
        height=300
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Display checkpoints in expanders
    for i, checkpoint in enumerate(checkpoints):
        with st.expander(f"{checkpoint['date']} - {checkpoint['stage']}: {checkpoint['test_type']}"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.write(f"**Date:** {checkpoint['date']}")
                st.write(f"**Stage:** {checkpoint['stage']}")
                st.write(f"**Location:** {checkpoint['location']}")
                st.write(f"**Inspector:** {checkpoint['inspector']}")
            
            with col2:
                st.write(f"**Test Parameters:** {checkpoint['parameters']}")
                st.write(f"**Results:** {checkpoint['results']}")
                st.write(f"**Blockchain ID:** {checkpoint['blockchain_id']}")
                
                # Add verification button
                if st.button(f"Verify on Blockchain", key=f"verify_{i}"):
                    st.success("Checkpoint verification confirmed on blockchain!")
    
    # Quality metrics
    st.write("### Quality Metrics")
    
    # Sample quality metrics
    quality_metrics = {
        "Moisture Content": {"value": "14%", "standard": "≤ 14%", "status": "Pass"},
        "Broken Rice": {"value": "4.5%", "standard": "≤ 5%", "status": "Pass"},
        "Foreign Matter": {"value": "0.2%", "standard": "≤ 0.5%", "status": "Pass"},
        "Head Rice Yield": {"value": "65%", "standard": "≥ 60%", "status": "Pass"},
        "Whiteness": {"value": "38 degree", "standard": "35-40 degree", "status": "Pass"},
        "Grain Length": {"value": "7.2 mm", "standard": "≥ 6.8 mm", "status": "Pass"},
        "Aroma": {"value": "Strong", "standard": "Medium-Strong", "status": "Pass"},
        "Pesticide Residues": {"value": "None Detected", "standard": "Below limits", "status": "Pass"},
        "Heavy Metals": {"value": "None Detected", "standard": "Below limits", "status": "Pass"},
        "Microbial Analysis": {"value": "Within Standards", "standard": "Below limits", "status": "Pass"}
    }
    
    # Create DataFrame
    metrics_df = pd.DataFrame([
        {"Metric": k, "Value": v["value"], "Standard": v["standard"], "Status": v["status"]}
        for k, v in quality_metrics.items()
    ])
    
    # Display table
    st.dataframe(metrics_df)
    
    # Quality score visualization
    st.write("### Overall Quality Score")
    
    # Sample quality score breakdown
    quality_scores = {
        "Physical Properties": 92,
        "Chemical Properties": 94,
        "Safety Parameters": 98,
        "Sensory Evaluation": 90,
        "Processing Quality": 88
    }
    
    # Calculate overall score
    overall_score = sum(quality_scores.values()) / len(quality_scores)
    
    # Create gauge chart
    fig = go.Figure(go.Indicator(
        domain={'x': [0, 1], 'y': [0, 1]},
        value=overall_score,
        mode="gauge+number",
        title={'text': "Overall Quality Score"},
        gauge={
            'axis': {'range': [0, 100]},
            'bar': {'color': "green"},
            'steps': [
                {'range': [0, 60], 'color': "red"},
                {'range': [60, 80], 'color': "orange"},
                {'range': [80, 100], 'color': "lightgreen"}
            ],
            'threshold': {
                'line': {'color': "black", 'width': 4},
                'thickness': 0.75,
                'value': 90
            }
        }
    ))
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Score breakdown
    col1, col2 = st.columns(2)
    
    with col1:
        # Create radar chart
        categories = list(quality_scores.keys())
        values = list(quality_scores.values())
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatterpolar(
            r=values,
            theta=categories,
            fill='toself',
            name='Quality Score'
        ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 100]
                )),
            showlegend=False,
            title="Quality Score Breakdown"
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Bar chart for score breakdown
        fig = px.bar(
            x=list(quality_scores.keys()),
            y=list(quality_scores.values()),
            title="Quality Parameters Scores",
            labels={"x": "Parameter", "y": "Score"}
        )
        
        # Add target line
        fig.add_hline(y=90, line_dash="dash", line_color="green", annotation_text="Target")
        
        st.plotly_chart(fig, use_container_width=True)
    
    # Quality certification
    st.write("### Quality Certifications")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.success("✓ Premium Grade Certified")
        st.success("✓ Food Safety Certified")
        st.success("✓ HACCP Compliant")
    
    with col2:
        st.info("Quality certification badges would be displayed here.")
        
        if st.button("Verify Quality Claims"):
            st.success("All quality claims are verified and recorded on blockchain.")

def render_blockchain_analytics():
    st.subheader("Blockchain & Supply Chain Analytics")
    
    st.write("""
    This module provides analytics and insights based on blockchain-recorded supply chain data.
    Analyze transaction patterns, track supply chain efficiency, and identify opportunities
    for optimization and improvement.
    """)
    
    # Filter options
    col1, col2, col3 = st.columns(3)
    with col1:
        product_category = st.selectbox("Product Category", ["All Categories", "Rice", "Tea", "Coconut", "Vegetables", "Fruits", "Spices"], key="analytics_cat")
    with col2:
        time_period = st.selectbox("Time Period", ["Last Month", "Last 3 Months", "Last 6 Months", "Last Year"], key="analytics_time")
    with col3:
        analysis_type = st.selectbox("Analysis Type", ["Transaction Volume", "Supply Chain Efficiency", "Quality Metrics", "Sustainability Metrics"])
    
    # Analysis button
    if st.button("Generate Analytics"):
        if analysis_type == "Transaction Volume":
            render_transaction_volume_analytics(product_category, time_period)
        elif analysis_type == "Supply Chain Efficiency":
            render_supply_chain_efficiency_analytics(product_category, time_period)
        elif analysis_type == "Quality Metrics":
            render_quality_metrics_analytics(product_category, time_period)
        else:  # Sustainability Metrics
            render_sustainability_metrics_analytics(product_category, time_period)

def render_transaction_volume_analytics(product_category, time_period):
    st.write("### Blockchain Transaction Volume Analytics")
    
    # Generate sample dates
    if time_period == "Last Month":
        days = 30
    elif time_period == "Last 3 Months":
        days = 90
    elif time_period == "Last 6 Months":
        days = 180
    else:  # Last Year
        days = 365
    
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)
    
    # Generate dates
    if days <= 30:
        dates = pd.date_range(start=start_date, end=end_date, freq='D')
        date_format = '%Y-%m-%d'
    else:
        dates = pd.date_range(start=start_date, end=end_date, freq='W')
        date_format = '%Y-%m-%d'
    
    # Generate random transaction counts
    np.random.seed(42)
    base_transactions = 50 if product_category == "All Categories" else 25
    
    # Generate transactions with a pattern (increasing trend and weekly seasonality)
    trend_factor = np.linspace(1, 1.5, len(dates))
    if days <= 30:
        seasonality = 0.3 * np.sin(np.arange(len(dates)) * (2 * np.pi / 7))
    else:
        seasonality = 0.3 * np.sin(np.arange(len(dates)) * (2 * np.pi / 4))
    
    randomness = np.random.normal(0, 0.1, len(dates))
    transactions = base_transactions * (trend_factor + seasonality + randomness)
    transactions = np.maximum(transactions, 0)  # Ensure no negative values
    
    # Create DataFrame
    df = pd.DataFrame({
        'Date': dates,
        'Transactions': transactions
    })
    
    # Key metrics
    total_transactions = int(df['Transactions'].sum())
    avg_daily = df['Transactions'].mean()
    max_daily = df['Transactions'].max()
    growth_rate = ((df['Transactions'].iloc[-7:].mean() / df['Transactions'].iloc[:7].mean()) - 1) * 100
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Transactions", f"{total_transactions:,}")
    with col2:
        st.metric(f"Avg. {'Daily' if days <= 30 else 'Weekly'} Transactions", f"{avg_daily:.1f}")
    with col3:
        st.metric(f"Max {'Daily' if days <= 30 else 'Weekly'} Transactions", f"{max_daily:.1f}")
    with col4:
        st.metric("Growth Rate", f"{growth_rate:.1f}%", delta=f"{growth_rate:.1f}%")
    
    # Transaction volume chart
    fig = px.line(df, x='Date', y='Transactions',
                title=f"Blockchain Transaction Volume {'for ' + product_category if product_category != 'All Categories' else ''}",
                labels={"Date": "Date", "Transactions": "Number of Transactions"})
    
    # Add trend line
    df['Trend'] = df['Transactions'].rolling(window=7 if days <= 30 else 3).mean()
    fig.add_trace(go.Scatter(x=df['Date'], y=df['Trend'], mode='lines', name='Trend', line=dict(color='red', dash='dash')))
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Transaction by type
    st.write("### Transactions by Supply Chain Stage")
    
    # Sample data by supply chain stage
    stages = ["Harvest", "Transport", "Processing", "Quality Control", "Packaging", "Distribution", "Retail"]
    stage_percentages = [20, 15, 25, 10, 10, 10, 10]  # Percentages of total
    
    # Create sample data
    stage_data = pd.DataFrame({
        'Stage': stages,
        'Transactions': [int(total_transactions * p / 100) for p in stage_percentages]
    })
    
    # Create bar chart
    fig = px.bar(stage_data, x='Stage', y='Transactions',
               title="Transactions by Supply Chain Stage",
               labels={"Stage": "Supply Chain Stage", "Transactions": "Number of Transactions"},
               color='Stage')
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Transaction success rate
    st.write("### Transaction Success Rate")
    
    # Sample success rate data
    success_rate = 99.7
    error_rate = 0.3
    
    # Create pie chart
    success_data = pd.DataFrame({
        'Status': ['Successful', 'Failed'],
        'Percentage': [success_rate, error_rate]
    })
    
    fig = px.pie(success_data, values='Percentage', names='Status',
               title="Transaction Success Rate",
               color_discrete_map={'Successful': 'green', 'Failed': 'red'})
    
    st.plotly_chart(fig, use_container_width=True)
    
    # User analytics
    st.write("### Top Transaction Users")
    
    # Sample user data
    users = [
        "Central Rice Mill",
        "Northern Rice Farm",
        "NP Logistics",
        "Central Logistics Ltd",
        "NorthEast Distribution Hub",
        "Quality Control Lab",
        "Northern Supermarket Chain"
    ]
    
    user_counts = [int(total_transactions * p) for p in [0.25, 0.15, 0.12, 0.12, 0.10, 0.08, 0.18]]
    
    # Create DataFrame
    user_data = pd.DataFrame({
        'User': users,
        'Transactions': user_counts
    })
    
    # Sort by transaction count
    user_data = user_data.sort_values('Transactions', ascending=False)
    
    # Create bar chart
    fig = px.bar(user_data, x='User', y='Transactions',
               title="Top Transaction Participants",
               labels={"User": "Participant", "Transactions": "Number of Transactions"},
               color='Transactions')
    
    st.plotly_chart(fig, use_container_width=True)

def render_supply_chain_efficiency_analytics(product_category, time_period):
    st.write("### Supply Chain Efficiency Analytics")
    
    # Sample efficiency metrics
    metrics = {
        "Farm to Processing Time": {"current": 1.2, "previous": 1.8, "unit": "days", "target": 1.0},
        "Processing Duration": {"current": 2.5, "previous": 3.2, "unit": "days", "target": 2.0},
        "Distribution Time": {"current": 1.8, "previous": 2.3, "unit": "days", "target": 1.5},
        "Total Supply Chain Time": {"current": 5.5, "previous": 7.3, "unit": "days", "target": 4.5},
        "Quality Compliance Rate": {"current": 98.5, "previous": 97.2, "unit": "%", "target": 99.0},
        "Documentation Accuracy": {"current": 99.2, "previous": 98.5, "unit": "%", "target": 99.5},
        "Inventory Turnover": {"current": 12.5, "previous": 10.8, "unit": "times/year", "target": 15.0}
    }
    
    # Display key metrics
    cols = st.columns(4)
    for i, (metric, data) in enumerate(metrics.items()):
        with cols[i % 4]:
            if data["unit"] == "%":
                st.metric(metric, f"{data['current']}{data['unit']}", 
                         delta=f"{data['current'] - data['previous']:.1f}{data['unit']}")
            else:
                st.metric(metric, f"{data['current']} {data['unit']}", 
                         delta=f"{data['current'] - data['previous']:.1f} {data['unit']}")
    
    # Supply chain time breakdown
    st.write("### Supply Chain Time Analysis")
    
    # Sample time data for supply chain stages
    stages = ["Farm Operations", "Transport to Processing", "Processing", "Quality Control", "Packaging", "Transport to Distribution", "Distribution", "Transport to Retail"]
    current_times = [0.8, 0.4, 1.5, 0.5, 0.5, 0.5, 0.8, 0.5]  # in days
    previous_times = [1.0, 0.8, 2.0, 0.7, 0.5, 0.5, 1.3, 0.5]  # in days
    target_times = [0.7, 0.3, 1.2, 0.4, 0.4, 0.4, 0.7, 0.4]  # in days
    
    # Create DataFrame
    time_data = pd.DataFrame({
        'Stage': stages,
        'Current Time (days)': current_times,
        'Previous Time (days)': previous_times,
        'Target Time (days)': target_times
    })
    
    # Create grouped bar chart
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=time_data['Stage'],
        y=time_data['Current Time (days)'],
        name='Current'
    ))
    
    fig.add_trace(go.Bar(
        x=time_data['Stage'],
        y=time_data['Previous Time (days)'],
        name='Previous Period'
    ))
    
    fig.add_trace(go.Scatter(
        x=time_data['Stage'],
        y=time_data['Target Time (days)'],
        mode='markers+lines',
        name='Target',
        line=dict(color='green', dash='dash')
    ))
    
    fig.update_layout(
        title="Time Spent at Each Supply Chain Stage",
        xaxis_title="Supply Chain Stage",
        yaxis_title="Time (days)",
        barmode='group'
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Efficiency improvement over time
    st.write("### Efficiency Improvement Over Time")
    
    # Generate sample dates
    if time_period == "Last Month":
        months = 1
    elif time_period == "Last 3 Months":
        months = 3
    elif time_period == "Last 6 Months":
        months = 6
    else:  # Last Year
        months = 12
    
    end_date = datetime.now()
    start_date = end_date - timedelta(days=30*months)
    
    # Generate monthly dates
    dates = pd.date_range(start=start_date, end=end_date, freq='M')
    
    # Generate efficiency data with improving trend
    np.random.seed(43)
    initial_time = 8.5  # Starting total time in days
    final_time = 5.5    # Ending total time in days
    
    time_trend = np.linspace(initial_time, final_time, len(dates))
    noise = np.random.normal(0, 0.2, len(dates))
    total_times = time_trend + noise
    
    # Create DataFrame
    efficiency_df = pd.DataFrame({
        'Date': dates,
        'Total Time (days)': total_times
    })
    
    # Create line chart
    fig = px.line(efficiency_df, x='Date', y='Total Time (days)',
                title="Total Supply Chain Time Trend",
                labels={"Date": "Month", "Total Time (days)": "Total Supply Chain Time (days)"})
    
    # Add target line
    fig.add_hline(y=4.5, line_dash="dash", line_color="green", annotation_text="Target")
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Efficiency bottlenecks
    st.write("### Current Efficiency Bottlenecks")
    
    # Calculate percentage of total time and improvement potential
    time_data['Percentage of Total'] = time_data['Current Time (days)'] / time_data['Current Time (days)'].sum() * 100
    time_data['Improvement Potential'] = (time_data['Current Time (days)'] - time_data['Target Time (days)']) / time_data['Current Time (days)'] * 100
    
    # Sort by improvement potential
    bottlenecks = time_data.sort_values('Improvement Potential', ascending=False)
    
    # Display top bottlenecks
    st.dataframe(bottlenecks)
    
    # Recommendations for efficiency improvements
    st.write("### Efficiency Improvement Recommendations")
    
    recommendations = [
        "**Processing Optimization**: Implement automated sorting to reduce processing time by 20%",
        "**Transport Consolidation**: Consolidate shipments to reduce transport frequency and time",
        "**Digital Documentation**: Move to fully digital documentation to reduce administrative delay",
        "**Quality Control Integration**: Integrate quality control into processing line to reduce separate QC time",
        "**Predictive Maintenance**: Implement predictive maintenance to reduce processing downtime"
    ]
    
    for recommendation in recommendations:
        st.markdown(recommendation)

def render_quality_metrics_analytics(product_category, time_period):
    st.write("### Quality Metrics Analytics")
    
    # Key quality metrics
    metrics = {
        "Overall Quality Score": {"current": 92.5, "previous": 89.8, "unit": "/100", "target": 95.0},
        "Defect Rate": {"current": 2.8, "previous": 3.5, "unit": "%", "target": 2.0},
        "First-Pass Yield": {"current": 94.5, "previous": 92.1, "unit": "%", "target": 96.0},
        "Customer Satisfaction": {"current": 88.0, "previous": 85.5, "unit": "%", "target": 90.0},
        "Consistency Score": {"current": 91.2, "previous": 88.4, "unit": "/100", "target": 93.0}
    }
    
    # Display key metrics
    cols = st.columns(len(metrics))
    for i, (metric, data) in enumerate(metrics.items()):
        with cols[i]:
            if "%" in data["unit"]:
                delta_value = data['current'] - data['previous']
                st.metric(metric, f"{data['current']}{data['unit']}", delta=f"{delta_value:.1f}%")
            else:
                delta_value = data['current'] - data['previous']
                st.metric(metric, f"{data['current']}{data['unit']}", delta=f"{delta_value:.1f}")
    
    # Quality score trend over time
    st.write("### Quality Score Trends")
    
    # Generate sample dates
    if time_period == "Last Month":
        months = 1
        freq = 'D'  # Daily data
    elif time_period == "Last 3 Months":
        months = 3
        freq = 'W'  # Weekly data
    elif time_period == "Last 6 Months":
        months = 6
        freq = 'W'  # Weekly data
    else:  # Last Year
        months = 12
        freq = 'M'  # Monthly data
    
    end_date = datetime.now()
    start_date = end_date - timedelta(days=30*months)
    
    # Generate dates
    dates = pd.date_range(start=start_date, end=end_date, freq=freq)
    
    # Generate quality score data with improving trend
    np.random.seed(44)
    initial_score = 88.0  # Starting quality score
    final_score = 92.5    # Ending quality score
    
    score_trend = np.linspace(initial_score, final_score, len(dates))
    noise = np.random.normal(0, 1.0, len(dates))
    quality_scores = score_trend + noise
    quality_scores = np.clip(quality_scores, 80, 100)  # Ensure scores are between 80 and 100
    
    # Create DataFrame
    quality_df = pd.DataFrame({
        'Date': dates,
        'Quality Score': quality_scores
    })
    
    # Create line chart
    fig = px.line(quality_df, x='Date', y='Quality Score',
                title="Quality Score Trend",
                labels={"Date": "Date", "Quality Score": "Quality Score (/100)"})
    
    # Add target line
    fig.add_hline(y=95, line_dash="dash", line_color="green", annotation_text="Target")
    
    # Add rolling average
    quality_df['Rolling Average'] = quality_df['Quality Score'].rolling(window=5).mean()
    fig.add_trace(go.Scatter(x=quality_df['Date'], y=quality_df['Rolling Average'], 
                           mode='lines', name='Rolling Average',
                           line=dict(color='red', dash='dash')))
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Quality issues by type
    st.write("### Quality Issues by Type")
    
    # Sample quality issues data
    issue_types = ["Physical Defects", "Chemical Parameters", "Packaging Issues", "Labeling Errors", "Storage Conditions", "Contamination"]
    issue_counts = [45, 32, 28, 15, 12, 8]
    
    # Create DataFrame
    issues_df = pd.DataFrame({
        'Issue Type': issue_types,
        'Count': issue_counts
    })
    
    # Create Pareto chart
    issues_df = issues_df.sort_values('Count', ascending=False)
    issues_df['Cumulative Percentage'] = 100 * issues_df['Count'].cumsum() / issues_df['Count'].sum()
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=issues_df['Issue Type'],
        y=issues_df['Count'],
        name='Issue Count'
    ))
    
    fig.add_trace(go.Scatter(
        x=issues_df['Issue Type'],
        y=issues_df['Cumulative Percentage'],
        mode='lines+markers',
        name='Cumulative Percentage',
        line=dict(color='red'),
        yaxis='y2'
    ))
    
    fig.update_layout(
        title="Quality Issues Pareto Chart",
        xaxis_title="Issue Type",
        yaxis_title="Count",
        yaxis2=dict(
            title="Cumulative Percentage",
            titlefont=dict(color="red"),
            tickfont=dict(color="red"),
            overlaying="y",
            side="right",
            range=[0, 100]
        )
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Quality score by supply chain stage
    st.write("### Quality Score by Supply Chain Stage")
    
    # Sample quality scores by stage
    stages = ["Farming", "Post-Harvest", "Processing", "Packaging", "Distribution", "Retail"]
    current_scores = [94.5, 93.2, 91.8, 92.5, 90.8, 89.5]
    previous_scores = [92.1, 90.8, 88.5, 90.2, 88.6, 87.3]
    target_scores = [96.0, 95.0, 94.0, 94.0, 93.0, 92.0]
    
    # Create DataFrame
    stage_scores = pd.DataFrame({
        'Stage': stages,
        'Current Score': current_scores,
        'Previous Score': previous_scores,
        'Target Score': target_scores
    })
    
    # Create grouped bar chart
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=stage_scores['Stage'],
        y=stage_scores['Current Score'],
        name='Current Score'
    ))
    
    fig.add_trace(go.Bar(
        x=stage_scores['Stage'],
        y=stage_scores['Previous Score'],
        name='Previous Score'
    ))
    
    fig.add_trace(go.Scatter(
        x=stage_scores['Stage'],
        y=stage_scores['Target Score'],
        mode='markers+lines',
        name='Target Score',
        line=dict(color='green', dash='dash')
    ))
    
    fig.update_layout(
        title="Quality Score by Supply Chain Stage",
        xaxis_title="Supply Chain Stage",
        yaxis_title="Quality Score (/100)",
        barmode='group',
        yaxis=dict(range=[85, 100])
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Quality improvement recommendations
    st.write("### Quality Improvement Recommendations")
    
    recommendations = [
        "**Focus on Physical Defects**: Implement additional visual inspection to reduce physical defects by 20%",
        "**Chemical Parameter Control**: Enhance testing frequency for chemical parameters to ensure consistency",
        "**Packaging Quality**: Upgrade packaging materials and quality control for packaging processes",
        "**Staff Training**: Conduct refresher training on quality standards for all staff involved in production",
        "**Process Standardization**: Further standardize key processes to reduce variability in quality"
    ]
    
    for recommendation in recommendations:
        st.markdown(recommendation)

def render_sustainability_metrics_analytics(product_category, time_period):
    st.write("### Sustainability Metrics Analytics")
    
    # Key sustainability metrics
    metrics = {
        "Carbon Footprint": {"current": 1.24, "previous": 1.42, "unit": "kg CO₂e/kg", "target": 1.0},
        "Water Usage": {"current": 1850, "previous": 2150, "unit": "L/kg", "target": 1500},
        "Energy Efficiency": {"current": 82.5, "previous": 76.8, "unit": "%", "target": 90.0},
        "Waste Reduction": {"current": 15.2, "previous": 9.8, "unit": "%", "target": 20.0},
        "Sustainable Sourcing": {"current": 78.5, "previous": 68.2, "unit": "%", "target": 85.0}
    }
    
    # Display key metrics
    cols = st.columns(len(metrics))
    for i, (metric, data) in enumerate(metrics.items()):
        with cols[i]:
            if metric in ["Carbon Footprint", "Water Usage"]:
                delta_value = -(data['current'] - data['previous'])  # Negative is good for these
                delta_percent = (delta_value / data['previous']) * 100
                st.metric(metric, f"{data['current']} {data['unit']}", delta=f"{delta_percent:.1f}%")
            else:
                delta_value = data['current'] - data['previous']
                st.metric(metric, f"{data['current']}{data['unit']}", delta=f"{delta_value:.1f}%")
    
    # Carbon footprint trend over time
    st.write("### Carbon Footprint Reduction Trend")
    
    # Generate sample dates
    if time_period == "Last Month":
        months = 1
        freq = 'W'  # Weekly data
    elif time_period == "Last 3 Months":
        months = 3
        freq = 'W'  # Weekly data
    elif time_period == "Last 6 Months":
        months = 6
        freq = 'M'  # Monthly data
    else:  # Last Year
        months = 12
        freq = 'M'  # Monthly data
    
    end_date = datetime.now()
    start_date = end_date - timedelta(days=30*months)
    
    # Generate dates
    dates = pd.date_range(start=start_date, end=end_date, freq=freq)
    
    # Generate carbon footprint data with improving trend
    np.random.seed(45)
    initial_footprint = 1.42  # Starting carbon footprint
    final_footprint = 1.24    # Ending carbon footprint
    
    footprint_trend = np.linspace(initial_footprint, final_footprint, len(dates))
    noise = np.random.normal(0, 0.03, len(dates))
    carbon_footprints = footprint_trend + noise
    
    # Create DataFrame
    carbon_df = pd.DataFrame({
        'Date': dates,
        'Carbon Footprint': carbon_footprints
    })
    
    # Create line chart
    fig = px.line(carbon_df, x='Date', y='Carbon Footprint',
                title="Carbon Footprint Trend",
                labels={"Date": "Date", "Carbon Footprint": "Carbon Footprint (kg CO₂e/kg)"})
    
    # Add target line
    fig.add_hline(y=1.0, line_dash="dash", line_color="green", annotation_text="Target")
    
    # Add rolling average
    carbon_df['Rolling Average'] = carbon_df['Carbon Footprint'].rolling(window=3).mean()
    fig.add_trace(go.Scatter(x=carbon_df['Date'], y=carbon_df['Rolling Average'], 
                           mode='lines', name='Rolling Average',
                           line=dict(color='red', dash='dash')))
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Carbon footprint breakdown
    st.write("### Carbon Footprint Breakdown")
    
    # Sample carbon footprint breakdown
    stages = ["Farming", "Processing", "Packaging", "Transportation", "Retail"]
    current_values = [0.45, 0.32, 0.17, 0.25, 0.05]
    previous_values = [0.52, 0.38, 0.20, 0.27, 0.05]
    
    # Create DataFrame
    carbon_breakdown = pd.DataFrame({
        'Stage': stages,
        'Current Footprint': current_values,
        'Previous Footprint': previous_values
    })
    
    # Calculate reduction percentage
    carbon_breakdown['Reduction'] = ((carbon_breakdown['Previous Footprint'] - carbon_breakdown['Current Footprint']) / 
                                   carbon_breakdown['Previous Footprint']) * 100
    
    # Create grouped bar chart
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=carbon_breakdown['Stage'],
        y=carbon_breakdown['Current Footprint'],
        name='Current Footprint'
    ))
    
    fig.add_trace(go.Bar(
        x=carbon_breakdown['Stage'],
        y=carbon_breakdown['Previous Footprint'],
        name='Previous Footprint'
    ))
    
    fig.update_layout(
        title="Carbon Footprint by Supply Chain Stage",
        xaxis_title="Supply Chain Stage",
        yaxis_title="Carbon Footprint (kg CO₂e/kg)",
        barmode='group'
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Water usage trend
    st.write("### Water Usage Reduction Trend")
    
    # Generate water usage data with improving trend
    initial_water = 2150  # Starting water usage
    final_water = 1850    # Ending water usage
    
    water_trend = np.linspace(initial_water, final_water, len(dates))
    noise = np.random.normal(0, 30, len(dates))
    water_usage = water_trend + noise
    
    # Create DataFrame
    water_df = pd.DataFrame({
        'Date': dates,
        'Water Usage': water_usage
    })
    
    # Create line chart
    fig = px.line(water_df, x='Date', y='Water Usage',
                title="Water Usage Trend",
                labels={"Date": "Date", "Water Usage": "Water Usage (L/kg)"})
    
    # Add target line
    fig.add_hline(y=1500, line_dash="dash", line_color="green", annotation_text="Target")
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Sustainable practices adoption
    st.write("### Sustainable Practices Adoption")
    
    # Sample sustainable practices data
    practices = [
        "Organic Farming Methods",
        "Water Conservation",
        "Renewable Energy Use",
        "Sustainable Packaging",
        "Waste Reduction",
        "Biodiversity Protection",
        "Carbon Offset Programs"
    ]
    
    adoption_rates = [85, 72, 48, 65, 58, 42, 35]
    previous_rates = [75, 65, 35, 55, 48, 35, 25]
    
    # Create DataFrame
    practices_df = pd.DataFrame({
        'Practice': practices,
        'Current Adoption': adoption_rates,
        'Previous Adoption': previous_rates
    })
    
    # Calculate increase
    practices_df['Increase'] = practices_df['Current Adoption'] - practices_df['Previous Adoption']
    
    # Sort by current adoption
    practices_df = practices_df.sort_values('Current Adoption', ascending=False)
    
    # Create horizontal bar chart
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        y=practices_df['Practice'],
        x=practices_df['Current Adoption'],
        orientation='h',
        name='Current Adoption',
        marker_color='green'
    ))
    
    fig.add_trace(go.Bar(
        y=practices_df['Practice'],
        x=practices_df['Previous Adoption'],
        orientation='h',
        name='Previous Adoption',
        marker_color='lightgreen'
    ))
    
    fig.update_layout(
        title="Sustainable Practices Adoption Rate (%)",
        xaxis_title="Adoption Rate (%)",
        yaxis_title="Sustainable Practice",
        barmode='group',
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Sustainability improvement recommendations
    st.write("### Sustainability Improvement Recommendations")
    
    recommendations = [
        "**Expand Renewable Energy**: Increase solar power usage in processing facilities to reduce carbon footprint",
        "**Improve Water Management**: Implement advanced drip irrigation systems to further reduce water usage",
        "**Enhance Packaging Sustainability**: Transition to fully biodegradable packaging materials",
        "**Expand Carbon Offset Programs**: Partner with local reforestation initiatives for carbon offsetting",
        "**Optimize Transportation**: Further consolidate shipments and optimize routes to reduce transportation emissions"
    ]
    
    for recommendation in recommendations:
        st.markdown(recommendation)
    
    # Sustainability certifications
    st.write("### Sustainability Certifications")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.success("✓ Low Carbon Footprint Certified")
        st.success("✓ Water Stewardship Program Participant")
        st.success("✓ Sustainable Agriculture Certified")
    
    with col2:
        st.info("Sustainability certification badges would be displayed here.")
        
        if st.button("Verify Sustainability Claims"):
            st.success("All sustainability claims are verified and recorded on blockchain.")

if __name__ == "__main__":
    app()