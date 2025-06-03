import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import random

def app():
    # Check permission for this page
    if "authenticated" not in st.session_state or not st.session_state.authenticated:
        st.error("Please log in to access this page.")
        return
        
    st.title("Agricultural Marketplace")
    st.write("Connect with buyers and sellers across the agricultural supply chain.")
    
    # Marketplace navigation tabs
    tab1, tab2, tab3, tab4 = st.tabs(["Browse Market", "Price Analysis", "My Listings", "Transaction History"])
    
    with tab1:
        render_marketplace_browse()
    
    with tab2:
        render_price_analysis()
    
    with tab3:
        render_my_listings()
    
    with tab4:
        render_transaction_history()

def render_marketplace_browse():
    st.subheader("Browse Agricultural Products")
    
    # Filter options
    col1, col2, col3 = st.columns(3)
    with col1:
        category_filter = st.selectbox(
            "Product Category", 
            ["All", "Grains", "Vegetables", "Fruits", "Spices", "Fertilizers", "Equipment", "Seeds"]
        )
    with col2:
        location_filter = st.selectbox(
            "Location",
            ["All", "Northern Province", "Eastern Province", "Western Province", "Southern Province", "Central Province"]
        )
    with col3:
        sort_by = st.selectbox(
            "Sort By",
            ["Price: Low to High", "Price: High to Low", "Newest First", "Rating"]
        )
    
    # Search bar
    search = st.text_input("Search Products", placeholder="Enter keywords...")
    
    # Sample marketplace data
    marketplace_data = [
        {
            "id": "P001",
            "name": "Premium Basmati Rice", 
            "category": "Grains", 
            "price": 65.50, 
            "unit": "per 50kg",
            "quantity": 1500,
            "location": "Northern Province",
            "seller": "Northern Rice Cooperative",
            "rating": 4.7,
            "listed_date": "2025-04-25",
            "description": "High-quality basmati rice direct from farmers with organic certification.",
            "image": "rice.jpg"
        },
        {
            "id": "P002",
            "name": "Organic Vegetables Pack", 
            "category": "Vegetables", 
            "price": 35.75, 
            "unit": "per 10kg",
            "quantity": 250,
            "location": "Western Province",
            "seller": "Green Earth Farms",
            "rating": 4.5,
            "listed_date": "2025-04-27",
            "description": "Mixed seasonal vegetables grown without pesticides.",
            "image": "vegetables.jpg"
        },
        {
            "id": "P003",
            "name": "Mango Harvest (Karthakolomban)", 
            "category": "Fruits", 
            "price": 120.00, 
            "unit": "per 25kg",
            "quantity": 375,
            "location": "Southern Province",
            "seller": "Tropical Fruits Ltd",
            "rating": 4.8,
            "listed_date": "2025-04-26",
            "description": "Sweet and ripe mangoes ready for market or processing.",
            "image": "mangoes.jpg"
        },
        {
            "id": "P004",
            "name": "Ceylon Cinnamon", 
            "category": "Spices", 
            "price": 850.00, 
            "unit": "per kg",
            "quantity": 75,
            "location": "Central Province",
            "seller": "Highland Spice Traders",
            "rating": 4.9,
            "listed_date": "2025-04-28",
            "description": "Premium grade Ceylon cinnamon sticks, excellent for export.",
            "image": "cinnamon.jpg"
        },
        {
            "id": "P005",
            "name": "Organic NPK Fertilizer", 
            "category": "Fertilizers", 
            "price": 28.50, 
            "unit": "per 5kg",
            "quantity": 850,
            "location": "Eastern Province",
            "seller": "Eco Nutrients Ltd",
            "rating": 4.3,
            "listed_date": "2025-04-24",
            "description": "Balanced organic fertilizer ideal for vegetable cultivation.",
            "image": "fertilizer.jpg"
        },
        {
            "id": "P006",
            "name": "Hand Tractor", 
            "category": "Equipment", 
            "price": 125000.00, 
            "unit": "each",
            "quantity": 5,
            "location": "Northern Province",
            "seller": "Modern Farm Machinery",
            "rating": 4.6,
            "listed_date": "2025-04-20",
            "description": "Compact, efficient hand tractor suitable for small to medium farms.",
            "image": "tractor.jpg"
        },
        {
            "id": "P007",
            "name": "Hybrid Tomato Seeds", 
            "category": "Seeds", 
            "price": 450.00, 
            "unit": "per 100g",
            "quantity": 120,
            "location": "Central Province",
            "seller": "Superior Seeds Co.",
            "rating": 4.4,
            "listed_date": "2025-04-23",
            "description": "High-yield, disease-resistant tomato seeds for commercial cultivation.",
            "image": "seeds.jpg"
        },
        {
            "id": "P008",
            "name": "Fresh Coconuts", 
            "category": "Fruits", 
            "price": 75.00, 
            "unit": "per dozen",
            "quantity": 1200,
            "location": "Southern Province",
            "seller": "Coastal Coconut Farms",
            "rating": 4.7,
            "listed_date": "2025-04-29",
            "description": "Fresh, young coconuts excellent for water and flesh consumption.",
            "image": "coconuts.jpg"
        }
    ]
    
    # Apply filters
    filtered_data = marketplace_data
    if category_filter != "All":
        filtered_data = [p for p in filtered_data if p["category"] == category_filter]
    if location_filter != "All":
        filtered_data = [p for p in filtered_data if p["location"] == location_filter]
    if search:
        filtered_data = [p for p in filtered_data if search.lower() in p["name"].lower() or search.lower() in p["description"].lower()]
    
    # Apply sorting
    if sort_by == "Price: Low to High":
        filtered_data = sorted(filtered_data, key=lambda x: x["price"])
    elif sort_by == "Price: High to Low":
        filtered_data = sorted(filtered_data, key=lambda x: x["price"], reverse=True)
    elif sort_by == "Newest First":
        filtered_data = sorted(filtered_data, key=lambda x: x["listed_date"], reverse=True)
    elif sort_by == "Rating":
        filtered_data = sorted(filtered_data, key=lambda x: x["rating"], reverse=True)
    
    # Display marketplace items
    if not filtered_data:
        st.info("No products match your search criteria.")
    else:
        st.write(f"{len(filtered_data)} products found")
        
        # Display in a grid layout (3 columns)
        cols = st.columns(3)
        for i, product in enumerate(filtered_data):
            with cols[i % 3]:
                st.markdown(f"### {product['name']}")
                
                # Display image if available (in a real app)
                st.info(f"[Product Image: {product['image']}]")
                
                st.write(f"**Price:** Rs. {product['price']} {product['unit']}")
                st.write(f"**Seller:** {product['seller']}")
                st.write(f"**Location:** {product['location']}")
                st.write(f"**Available:** {product['quantity']} units")
                st.write(f"**Rating:** {'⭐' * int(product['rating'])}")
                
                st.write(product['description'])
                
                # Action buttons
                col1, col2 = st.columns(2)
                with col1:
                    if st.button(f"Contact Seller", key=f"contact_{product['id']}"):
                        st.info(f"Contact information for {product['seller']} would be displayed here.")
                with col2:
                    if st.button(f"Purchase", key=f"buy_{product['id']}"):
                        st.success(f"Purchase process initiated for {product['name']}.")
                
                st.markdown("---")

def render_price_analysis():
    st.subheader("Agricultural Price Analysis")
    st.write("Track trends and forecast future prices to make informed decisions.")
    
    # Product category selection
    category = st.selectbox(
        "Select Product Category",
        ["Rice", "Vegetables", "Fruits", "Spices", "Coconut", "Tea"]
    )
    
    # Time period selection
    time_period = st.radio(
        "Select Time Period",
        ["1 Month", "3 Months", "6 Months", "1 Year"]
    )
    
    # Sample price data generation
    days = 365
    if time_period == "1 Month":
        days = 30
    elif time_period == "3 Months":
        days = 90
    elif time_period == "6 Months":
        days = 180
    
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)
    date_range = pd.date_range(start=start_date, end=end_date, freq='D')
    
    # Create sample price data with realistic patterns
    np.random.seed(42)  # for reproducibility
    
    if category == "Rice":
        base_price = 75.0
        volatility = 0.05
    elif category == "Vegetables":
        base_price = 45.0
        volatility = 0.15
    elif category == "Fruits":
        base_price = 120.0
        volatility = 0.10
    elif category == "Spices":
        base_price = 350.0
        volatility = 0.08
    elif category == "Coconut":
        base_price = 65.0
        volatility = 0.12
    elif category == "Tea":
        base_price = 550.0
        volatility = 0.05
    
    # Generate price time series with trend and seasonality
    trend = np.linspace(0, 0.2, len(date_range))  # slight upward trend
    seasonality = 0.1 * np.sin(np.linspace(0, 6*np.pi, len(date_range)))  # seasonal pattern
    noise = np.random.normal(0, volatility, len(date_range))
    
    prices = base_price * (1 + trend + seasonality + noise)
    
    # Create DataFrame
    price_data = pd.DataFrame({
        'Date': date_range,
        'Price': prices
    })
    
    # Generate forecast data (next 30 days)
    forecast_dates = pd.date_range(start=end_date + timedelta(days=1), periods=30, freq='D')
    forecast_trend = np.linspace(trend[-1], trend[-1] + 0.05, 30)
    forecast_seasonality = 0.1 * np.sin(np.linspace(6*np.pi, 7*np.pi, 30))  # continue seasonal pattern
    forecast_noise = np.random.normal(0, volatility/2, 30)  # reduced noise for forecast
    
    forecast_prices = base_price * (1 + forecast_trend + forecast_seasonality + forecast_noise)
    
    forecast_data = pd.DataFrame({
        'Date': forecast_dates,
        'Price': forecast_prices
    })
    
    # Plot historical prices and forecast
    st.subheader(f"Price Trends for {category}")
    
    fig = go.Figure()
    
    # Add historical price line
    fig.add_trace(go.Scatter(
        x=price_data['Date'], 
        y=price_data['Price'],
        mode='lines',
        name='Historical Prices',
        line=dict(color='blue')
    ))
    
    # Add forecast line
    fig.add_trace(go.Scatter(
        x=forecast_data['Date'], 
        y=forecast_data['Price'],
        mode='lines',
        name='Price Forecast',
        line=dict(color='red', dash='dash')
    ))
    
    # Layout improvements
    fig.update_layout(
        title=f'{category} Price Analysis and Forecast',
        xaxis_title='Date',
        yaxis_title='Price (LKR)',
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
    
    # Price statistics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        current_price = price_data['Price'].iloc[-1]
        st.metric("Current Price", f"Rs. {current_price:.2f}")
    with col2:
        avg_price = price_data['Price'].mean()
        st.metric("Average Price", f"Rs. {avg_price:.2f}")
    with col3:
        price_change = ((price_data['Price'].iloc[-1] - price_data['Price'].iloc[0]) / price_data['Price'].iloc[0]) * 100
        st.metric("Price Change", f"{price_change:.1f}%", delta=f"{price_change:.1f}%")
    with col4:
        forecast_change = ((forecast_data['Price'].iloc[-1] - price_data['Price'].iloc[-1]) / price_data['Price'].iloc[-1]) * 100
        st.metric("30-Day Forecast", f"Rs. {forecast_data['Price'].iloc[-1]:.2f}", delta=f"{forecast_change:.1f}%")
    
    # Price recommendations
    st.subheader("Market Insights")
    
    if forecast_change > 5:
        st.success(f"✅ Recommended Action: Consider holding {category} for sale in the coming weeks as prices are expected to rise.")
    elif forecast_change < -5:
        st.warning(f"⚠️ Recommended Action: Consider selling {category} soon as prices are expected to decline.")
    else:
        st.info(f"ℹ️ Recommended Action: Price stability expected for {category}. Sell based on your regular schedule.")
    
    # Historical context
    st.write("### Historical Context")
    st.write(f"Compared to last year, current {category} prices are " + 
             ("higher than" if price_change > 0 else "lower than") + 
             f" the same period. The {price_change:.1f}% change indicates " +
             ("strengthening" if price_change > 0 else "weakening") + 
             " market conditions.")

def render_my_listings():
    st.subheader("My Product Listings")
    
    # Check if user is allowed to list products
    allowed_roles = ["Land Owner/Farmer", "Materials Manufacturer", "Value Addition Facility", "Storage Facility Provider", "Exporter"]
    
    if st.session_state.user_role not in allowed_roles:
        st.warning(f"Your role ({st.session_state.user_role}) doesn't have permission to list products on the marketplace.")
        return
    
    # Sample user listings based on role
    if st.session_state.user_role == "Land Owner/Farmer":
        user_listings = [
            {"id": "L001", "name": "Fresh Rice Harvest", "category": "Grains", "price": 72.50, "quantity": 500, "listed_date": "2025-04-20", "status": "Active"},
            {"id": "L002", "name": "Green Chili Peppers", "category": "Vegetables", "price": 120.00, "quantity": 75, "listed_date": "2025-04-25", "status": "Active"}
        ]
    elif st.session_state.user_role == "Value Addition Facility":
        user_listings = [
            {"id": "L003", "name": "Processed Rice Flour", "category": "Grains", "price": 95.00, "quantity": 350, "listed_date": "2025-04-22", "status": "Active"},
            {"id": "L004", "name": "Dried Fruit Mix", "category": "Fruits", "price": 280.00, "quantity": 120, "listed_date": "2025-04-26", "status": "Active"}
        ]
    elif st.session_state.user_role == "Materials Manufacturer":
        user_listings = [
            {"id": "L005", "name": "Organic Fertilizer Mix", "category": "Fertilizers", "price": 32.50, "quantity": 1200, "listed_date": "2025-04-18", "status": "Active"},
            {"id": "L006", "name": "Irrigation Pipes (50mm)", "category": "Equipment", "price": 1250.00, "quantity": 85, "listed_date": "2025-04-23", "status": "Active"}
        ]
    elif st.session_state.user_role == "Exporter":
        user_listings = [
            {"id": "L007", "name": "Export-Grade Rice", "category": "Grains", "price": 85.00, "quantity": 2500, "listed_date": "2025-04-15", "status": "Active"},
            {"id": "L008", "name": "Premium Ceylon Cinnamon", "category": "Spices", "price": 950.00, "quantity": 180, "listed_date": "2025-04-21", "status": "Active"}
        ]
    else:  # Storage Facility Provider or any other allowed role
        user_listings = [
            {"id": "L009", "name": "Stored Rice (3 months)", "category": "Grains", "price": 78.50, "quantity": 1800, "listed_date": "2025-04-17", "status": "Active"},
            {"id": "L010", "name": "Cold Storage Apples", "category": "Fruits", "price": 175.00, "quantity": 350, "listed_date": "2025-04-24", "status": "Active"}
        ]
    
    # Display user's current listings
    if user_listings:
        st.write(f"You have {len(user_listings)} active listings")
        
        # Convert to DataFrame for easier display
        listings_df = pd.DataFrame(user_listings)
        st.dataframe(listings_df)
        
        # Management options
        st.subheader("Manage Listings")
        
        # Select listing to manage
        selected_listing = st.selectbox("Select a listing to manage", 
                                      [f"{listing['id']} - {listing['name']}" for listing in user_listings])
        
        st.write("### Listing Actions")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("Edit Listing"):
                st.session_state.edit_listing = True
        with col2:
            if st.button("Mark as Sold"):
                st.success(f"Listing {selected_listing.split(' - ')[0]} has been marked as sold.")
        with col3:
            if st.button("Remove Listing"):
                st.warning(f"Are you sure you want to remove {selected_listing.split(' - ')[1]}?")
                if st.button("Yes, Remove"):
                    st.success(f"Listing {selected_listing.split(' - ')[0]} has been removed.")
        
        # Edit form (conditionally displayed)
        if st.session_state.get("edit_listing", False):
            st.subheader("Edit Listing")
            
            # Extract the selected listing ID
            selected_id = selected_listing.split(" - ")[0]
            selected_product = next((item for item in user_listings if item["id"] == selected_id), None)
            
            if selected_product:
                with st.form("edit_listing_form"):
                    name = st.text_input("Product Name", value=selected_product["name"])
                    category = st.selectbox("Category", 
                                          ["Grains", "Vegetables", "Fruits", "Spices", "Fertilizers", "Equipment", "Seeds"],
                                          index=["Grains", "Vegetables", "Fruits", "Spices", "Fertilizers", "Equipment", "Seeds"].index(selected_product["category"]))
                    price = st.number_input("Price (LKR)", value=selected_product["price"], min_value=0.0)
                    quantity = st.number_input("Quantity", value=selected_product["quantity"], min_value=1)
                    description = st.text_area("Description", value="Product description...")
                    
                    submitted = st.form_submit_button("Update Listing")
                    
                    if submitted:
                        st.success(f"Listing {selected_id} updated successfully!")
                        st.session_state.edit_listing = False
    else:
        st.info("You don't have any active listings yet.")
    
    # Add new listing
    st.subheader("Add New Listing")
    
    with st.form("new_listing_form"):
        name = st.text_input("Product Name")
        category = st.selectbox("Category", 
                              ["Grains", "Vegetables", "Fruits", "Spices", "Fertilizers", "Equipment", "Seeds"])
        price = st.number_input("Price (LKR)", min_value=0.0)
        unit = st.selectbox("Unit", ["per kg", "per ton", "per dozen", "per 50kg bag", "each", "per liter"])
        quantity = st.number_input("Available Quantity", min_value=1)
        description = st.text_area("Product Description")
        
        # Image upload would be handled here in a real application
        st.info("Image upload feature would be available here.")
        
        submitted = st.form_submit_button("Add Listing")
        
        if submitted:
            if name and price > 0 and quantity > 0:
                st.success(f"Your product '{name}' has been listed successfully!")
            else:
                st.error("Please fill in all required fields.")

def render_transaction_history():
    st.subheader("Transaction History")
    
    # Tabs for purchases and sales
    tab1, tab2 = st.tabs(["My Purchases", "My Sales"])
    
    with tab1:
        render_purchase_history()
    
    with tab2:
        render_sales_history()

def render_purchase_history():
    st.write("Your purchase history and order tracking")
    
    # Generate sample purchase history
    np.random.seed(43)  # for reproducibility
    
    # Sample sellers
    sellers = ["Northern Rice Cooperative", "Green Earth Farms", "Tropical Fruits Ltd", 
              "Highland Spice Traders", "Eco Nutrients Ltd", "Modern Farm Machinery"]
    
    # Sample products based on user role
    if st.session_state.user_role == "Land Owner/Farmer":
        products = ["Organic NPK Fertilizer", "Hybrid Seeds Mix", "Irrigation Equipment", "Pesticide Sprayer"]
    elif st.session_state.user_role == "Materials Manufacturer":
        products = ["Raw Rice Stock", "Wheat Grain Bulk", "Processing Equipment", "Packaging Materials"]
    else:
        products = ["Premium Basmati Rice", "Organic Vegetables Pack", "Mango Harvest", "Ceylon Cinnamon", 
                  "Organic NPK Fertilizer", "Hybrid Tomato Seeds"]
    
    # Generate random dates within the past 3 months
    end_date = datetime.now()
    start_date = end_date - timedelta(days=90)
    
    purchase_history = []
    
    for i in range(5):  # Generate 5 random purchases
        purchase_date = start_date + timedelta(days=random.randint(0, 90))
        
        status_options = ["Delivered", "In Transit", "Processing", "Completed"]
        status_weights = [0.5, 0.2, 0.1, 0.2]  # More likely to be delivered
        
        purchase_history.append({
            "order_id": f"ORD-{2025}{random.randint(1000, 9999)}",
            "date": purchase_date.strftime("%Y-%m-%d"),
            "product": random.choice(products),
            "seller": random.choice(sellers),
            "amount": round(random.uniform(500, 15000), 2),
            "status": np.random.choice(status_options, p=status_weights)
        })
    
    # Sort by date (newest first)
    purchase_history = sorted(purchase_history, key=lambda x: x["date"], reverse=True)
    
    # Display purchases
    if purchase_history:
        purchases_df = pd.DataFrame(purchase_history)
        st.dataframe(purchases_df)
        
        # Order details
        st.subheader("Order Details")
        
        selected_order = st.selectbox("Select an order to view details", 
                                     [f"{order['order_id']} - {order['product']} ({order['date']})" for order in purchase_history])
        
        # Get the selected order ID
        selected_id = selected_order.split(" - ")[0]
        order_details = next((item for item in purchase_history if item["order_id"] == selected_id), None)
        
        if order_details:
            col1, col2 = st.columns(2)
            
            with col1:
                st.write(f"**Order ID:** {order_details['order_id']}")
                st.write(f"**Date:** {order_details['date']}")
                st.write(f"**Product:** {order_details['product']}")
            
            with col2:
                st.write(f"**Seller:** {order_details['seller']}")
                st.write(f"**Amount:** Rs. {order_details['amount']}")
                
                # Display different status indicators based on status
                if order_details['status'] == "Delivered":
                    st.success(f"**Status:** {order_details['status']}")
                elif order_details['status'] == "In Transit":
                    st.info(f"**Status:** {order_details['status']}")
                elif order_details['status'] == "Processing":
                    st.warning(f"**Status:** {order_details['status']}")
                else:
                    st.write(f"**Status:** {order_details['status']}")
            
            # Order actions
            st.subheader("Order Actions")
            
            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("Contact Seller"):
                    st.info(f"Contact information for {order_details['seller']} would be shown here.")
            with col2:
                if order_details['status'] == "Delivered":
                    if st.button("Submit Review"):
                        st.session_state.show_review_form = True
            with col3:
                if order_details['status'] != "Completed":
                    if st.button("Track Order"):
                        st.info("Order tracking information would be shown here.")
            
            # Review form (conditionally displayed)
            if st.session_state.get("show_review_form", False):
                st.subheader("Submit Product Review")
                
                with st.form("review_form"):
                    rating = st.slider("Rating", 1, 5, 4)
                    review_text = st.text_area("Your Review")
                    
                    submitted = st.form_submit_button("Submit Review")
                    
                    if submitted:
                        st.success("Thank you for your review!")
                        st.session_state.show_review_form = False
    else:
        st.info("You don't have any purchase history yet.")
        
def render_sales_history():
    # Only show sales history for roles that can sell
    allowed_roles = ["Land Owner/Farmer", "Materials Manufacturer", "Value Addition Facility", "Storage Facility Provider", "Exporter"]
    
    if st.session_state.user_role not in allowed_roles:
        st.warning(f"Your role ({st.session_state.user_role}) doesn't have sales history in the marketplace.")
        return
    
    st.write("Your sales history and revenue tracking")
    
    # Generate sample sales history
    np.random.seed(44)  # for reproducibility
    
    # Sample buyers
    buyers = ["Central Processing Ltd", "Eastern Exports Co", "Northern Food Chain", 
             "Western Distribution", "Southern Markets", "Lanka Food Products"]
    
    # Sample products based on user role
    if st.session_state.user_role == "Land Owner/Farmer":
        products = ["Rice Harvest", "Fresh Vegetables", "Coconuts", "Spices"]
    elif st.session_state.user_role == "Value Addition Facility":
        products = ["Processed Rice Flour", "Dried Fruit Mix", "Packaged Spices", "Rice Noodles"]
    elif st.session_state.user_role == "Materials Manufacturer":
        products = ["Organic Fertilizer", "Irrigation Equipment", "Harvesting Tools", "Farm Machinery"]
    elif st.session_state.user_role == "Exporter":
        products = ["Export-Grade Rice", "Premium Spices", "Organic Coconut Products", "Ceylon Tea"]
    else:  # Storage Facility Provider or any other allowed role
        products = ["Stored Rice", "Cold Storage Fruits", "Preserved Spices", "Aged Grains"]
    
    # Generate random dates within the past 3 months
    end_date = datetime.now()
    start_date = end_date - timedelta(days=90)
    
    sales_history = []
    
    for i in range(7):  # Generate 7 random sales
        sale_date = start_date + timedelta(days=random.randint(0, 90))
        
        status_options = ["Completed", "Shipped", "Processing", "Payment Received"]
        status_weights = [0.6, 0.2, 0.1, 0.1]  # More likely to be completed
        
        quantity = random.randint(10, 500)
        unit_price = round(random.uniform(50, 500), 2)
        
        sales_history.append({
            "order_id": f"SALE-{2025}{random.randint(1000, 9999)}",
            "date": sale_date.strftime("%Y-%m-%d"),
            "product": random.choice(products),
            "buyer": random.choice(buyers),
            "quantity": quantity,
            "unit_price": unit_price,
            "total_amount": round(quantity * unit_price, 2),
            "status": np.random.choice(status_options, p=status_weights)
        })
    
    # Sort by date (newest first)
    sales_history = sorted(sales_history, key=lambda x: x["date"], reverse=True)
    
    # Display sales
    if sales_history:
        # Create summary metrics
        total_revenue = sum(sale["total_amount"] for sale in sales_history)
        avg_order_value = total_revenue / len(sales_history)
        total_units_sold = sum(sale["quantity"] for sale in sales_history)
        
        # Display metrics
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Sales", f"Rs. {total_revenue:,.2f}")
        with col2:
            st.metric("Orders", f"{len(sales_history)}")
        with col3:
            st.metric("Avg. Order Value", f"Rs. {avg_order_value:,.2f}")
        with col4:
            st.metric("Units Sold", f"{total_units_sold:,}")
        
        # Sales table
        sales_df = pd.DataFrame(sales_history)
        st.dataframe(sales_df)
        
        # Sales visualization
        st.subheader("Sales Trends")
        
        # Convert date strings to datetime
        sales_df['date'] = pd.to_datetime(sales_df['date'])
        
        # Group by date and sum total_amount
        daily_sales = sales_df.groupby('date')['total_amount'].sum().reset_index()
        
        # Create line chart
        fig = px.line(daily_sales, x='date', y='total_amount', 
                     title='Daily Sales Revenue',
                     labels={'date': 'Date', 'total_amount': 'Revenue (LKR)'})
        st.plotly_chart(fig, use_container_width=True)
        
        # Order details
        st.subheader("Sale Details")
        
        selected_sale = st.selectbox("Select a sale to view details", 
                                    [f"{sale['order_id']} - {sale['product']} ({sale['date']})" for sale in sales_history])
        
        # Get the selected sale ID
        selected_id = selected_sale.split(" - ")[0]
        sale_details = next((item for item in sales_history if item["order_id"] == selected_id), None)
        
        if sale_details:
            col1, col2 = st.columns(2)
            
            with col1:
                st.write(f"**Order ID:** {sale_details['order_id']}")
                st.write(f"**Date:** {sale_details['date']}")
                st.write(f"**Product:** {sale_details['product']}")
                st.write(f"**Quantity:** {sale_details['quantity']}")
            
            with col2:
                st.write(f"**Buyer:** {sale_details['buyer']}")
                st.write(f"**Unit Price:** Rs. {sale_details['unit_price']}")
                st.write(f"**Total Amount:** Rs. {sale_details['total_amount']}")
                
                # Display different status indicators based on status
                if sale_details['status'] == "Completed":
                    st.success(f"**Status:** {sale_details['status']}")
                elif sale_details['status'] == "Shipped":
                    st.info(f"**Status:** {sale_details['status']}")
                elif sale_details['status'] == "Processing":
                    st.warning(f"**Status:** {sale_details['status']}")
                else:
                    st.write(f"**Status:** {sale_details['status']}")
            
            # Order actions
            st.subheader("Sale Actions")
            
            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("Contact Buyer"):
                    st.info(f"Contact information for {sale_details['buyer']} would be shown here.")
            with col2:
                if sale_details['status'] == "Payment Received":
                    if st.button("Mark as Shipped"):
                        st.success(f"Order {selected_id} has been marked as shipped.")
            with col3:
                if st.button("Print Invoice"):
                    st.info("Invoice would be generated for printing.")
    else:
        st.info("You don't have any sales history yet.")