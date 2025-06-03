import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import random
import folium
from streamlit_folium import folium_static

def app():
    # Check permission for this page
    if "authenticated" not in st.session_state or not st.session_state.authenticated:
        st.error("Please log in to access this page.")
        return

    st.title("Advanced Analytics & Reporting")
    st.write("Comprehensive data analysis and visualization tools for agricultural insights")
    
    # Analytics navigation
    tabs = st.tabs(["Production Analytics", "Market Trends", "Regional Comparisons", "Custom Reports", "Export Options"])
    
    with tabs[0]:
        render_production_analytics()
    
    with tabs[1]:
        render_market_trends()
    
    with tabs[2]:
        render_regional_comparisons()
    
    with tabs[3]:
        render_custom_reports()
    
    with tabs[4]:
        render_export_options()

def render_production_analytics():
    st.subheader("Production Analytics")
    
    # Filters for production data
    col1, col2, col3 = st.columns(3)
    with col1:
        crop_type = st.selectbox("Crop Type", ["All Crops", "Rice", "Tea", "Coconut", "Vegetables", "Fruits", "Spices"])
    with col2:
        time_period = st.selectbox("Time Period", ["Last 5 Years", "Last 3 Years", "Last Year", "Last 6 Months"])
    with col3:
        region = st.selectbox("Region", ["All Regions", "Northern Province", "Eastern Province", "Southern Province", 
                                      "Western Province", "Central Province", "North Western Province", 
                                      "North Central Province", "Uva Province", "Sabaragamuwa Province"])
    
    # Sample data generation based on filters
    def generate_production_data(crop, period, region_filter):
        years = []
        if period == "Last 5 Years":
            years = list(range(2020, 2026))
        elif period == "Last 3 Years":
            years = list(range(2022, 2026))
        elif period == "Last Year":
            years = [2024, 2025]
        else:  # Last 6 Months
            years = [2025]
            
        # Regions to include
        regions = ["Northern Province", "Eastern Province", "Southern Province", 
                  "Western Province", "Central Province", "North Western Province", 
                  "North Central Province", "Uva Province", "Sabaragamuwa Province"]
        
        if region_filter != "All Regions":
            regions = [region_filter]
        
        # Crops to include
        crops = ["Rice", "Tea", "Coconut", "Vegetables", "Fruits", "Spices"]
        if crop != "All Crops":
            crops = [crop]
        
        # Generate data
        data = []
        np.random.seed(42)  # For reproducibility
        
        for year in years:
            for region_name in regions:
                for crop_name in crops:
                    # Base values for different crops (tons per hectare)
                    if crop_name == "Rice":
                        base_yield = 4.5
                    elif crop_name == "Tea":
                        base_yield = 2.0
                    elif crop_name == "Coconut":
                        base_yield = 6.0  # in thousands of nuts per hectare
                    elif crop_name == "Vegetables":
                        base_yield = 15.0
                    elif crop_name == "Fruits":
                        base_yield = 12.0
                    else:  # Spices
                        base_yield = 3.5
                    
                    # Regional factors
                    if crop_name == "Rice" and region_name in ["Northern Province", "North Central Province"]:
                        region_factor = 1.2
                    elif crop_name == "Tea" and region_name in ["Central Province", "Uva Province"]:
                        region_factor = 1.3
                    elif crop_name == "Coconut" and region_name in ["North Western Province", "Western Province"]:
                        region_factor = 1.25
                    elif crop_name == "Vegetables" and region_name in ["Central Province", "Uva Province"]:
                        region_factor = 1.15
                    elif crop_name == "Fruits" and region_name in ["Eastern Province", "Southern Province"]:
                        region_factor = 1.2
                    elif crop_name == "Spices" and region_name in ["Western Province", "Sabaragamuwa Province"]:
                        region_factor = 1.3
                    else:
                        region_factor = 1.0
                    
                    # Year-over-year improvement (small increase each year)
                    year_factor = 1.0 + (year - 2020) * 0.02
                    
                    # Base cultivated area (hectares)
                    if crop_name == "Rice":
                        base_area = 8000
                    elif crop_name == "Tea":
                        base_area = 5000
                    elif crop_name == "Coconut":
                        base_area = 6000
                    elif crop_name == "Vegetables":
                        base_area = 3000
                    elif crop_name == "Fruits":
                        base_area = 4000
                    else:  # Spices
                        base_area = 2000
                    
                    # Regional area adjustment
                    if (crop_name == "Rice" and region_name in ["Northern Province", "North Central Province"]) or \
                       (crop_name == "Tea" and region_name in ["Central Province", "Uva Province"]) or \
                       (crop_name == "Coconut" and region_name in ["North Western Province", "Western Province"]):
                        area_factor = 1.5
                    else:
                        area_factor = 0.8 + np.random.random() * 0.4  # 0.8 to 1.2
                    
                    area = base_area * area_factor
                    
                    # Add some randomness
                    random_factor = 0.9 + np.random.random() * 0.2  # 0.9 to 1.1
                    
                    # Calculate final yield
                    yield_value = base_yield * region_factor * year_factor * random_factor
                    
                    # Calculate production
                    production = yield_value * area
                    
                    # For monthly data in last 6 months
                    if period == "Last 6 Months":
                        for month in range(7, 13):  # July to December
                            # Monthly variation
                            month_factor = 0.8 + 0.4 * np.sin(month * np.pi / 6)
                            
                            monthly_yield = yield_value * month_factor
                            monthly_production = monthly_yield * area
                            
                            data.append({
                                "Year": year,
                                "Month": month,
                                "Period": f"{year}-{month:02d}",
                                "Region": region_name,
                                "Crop": crop_name,
                                "Area (ha)": area,
                                "Yield (tons/ha)": monthly_yield,
                                "Production (tons)": monthly_production
                            })
                    else:
                        data.append({
                            "Year": year,
                            "Period": str(year),
                            "Region": region_name,
                            "Crop": crop_name,
                            "Area (ha)": area,
                            "Yield (tons/ha)": yield_value,
                            "Production (tons)": production
                        })
        
        return pd.DataFrame(data)
    
    # Get data based on filters
    production_data = generate_production_data(crop_type, time_period, region)
    
    # Display production metrics
    st.write("### Production Overview")
    
    # Key metrics
    total_production = production_data["Production (tons)"].sum()
    avg_yield = production_data["Yield (tons/ha)"].mean()
    total_area = production_data["Area (ha)"].sum()
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Production", f"{total_production:,.0f} tons")
    with col2:
        st.metric("Average Yield", f"{avg_yield:.2f} tons/ha")
    with col3:
        st.metric("Total Cultivated Area", f"{total_area:,.0f} ha")
    
    # Production trends
    st.write("### Production Trends")
    
    # Group by period and crop
    if crop_type == "All Crops":
        trend_data = production_data.groupby(["Period", "Crop"]).agg({
            "Production (tons)": "sum"
        }).reset_index()
        
        # Create line chart
        fig = px.line(trend_data, x="Period", y="Production (tons)", color="Crop",
                    title="Production Trends by Crop",
                    labels={"Period": "Time Period", "Production (tons)": "Production (tons)"})
    else:
        trend_data = production_data.groupby(["Period", "Region"]).agg({
            "Production (tons)": "sum"
        }).reset_index()
        
        # Create line chart
        fig = px.line(trend_data, x="Period", y="Production (tons)", color="Region",
                    title=f"{crop_type} Production Trends by Region",
                    labels={"Period": "Time Period", "Production (tons)": "Production (tons)"})
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Yield comparison
    st.write("### Yield Comparison")
    
    if crop_type == "All Crops":
        # Box plot of yields by crop
        fig = px.box(production_data, x="Crop", y="Yield (tons/ha)",
                   title="Yield Distribution by Crop",
                   labels={"Crop": "Crop Type", "Yield (tons/ha)": "Yield (tons/ha)"})
    else:
        # Box plot of yields by region for selected crop
        fig = px.box(production_data, x="Region", y="Yield (tons/ha)",
                   title=f"{crop_type} Yield Distribution by Region",
                   labels={"Region": "Region", "Yield (tons/ha)": "Yield (tons/ha)"})
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Production by region map
    st.write("### Regional Production Map")
    
    # Aggregate data by region
    map_data = production_data.groupby("Region").agg({
        "Production (tons)": "sum"
    }).reset_index()
    
    # Sri Lanka regions with approximate coordinates
    region_coordinates = {
        "Northern Province": [9.6583, 80.0250],
        "Eastern Province": [7.8731, 81.5000],
        "Southern Province": [6.0535, 80.2210],
        "Western Province": [6.9271, 79.8612],
        "Central Province": [7.2906, 80.6337],
        "North Western Province": [7.7500, 80.0000],
        "North Central Province": [8.3350, 80.5000],
        "Uva Province": [6.8433, 81.0333],
        "Sabaragamuwa Province": [6.7056, 80.3847]
    }
    
    # Create a map centered on Sri Lanka
    m = folium.Map(location=[7.8731, 80.7718], zoom_start=8)
    
    # Add production data as circles on the map
    for _, row in map_data.iterrows():
        region = row["Region"]
        production = row["Production (tons)"]
        
        if region in region_coordinates:
            # Scale circle size based on production
            radius = np.sqrt(production) / 10
            
            folium.Circle(
                location=region_coordinates[region],
                radius=radius,
                popup=f"{region}<br>Production: {production:,.0f} tons",
                color="green",
                fill=True,
                fill_color="green"
            ).add_to(m)
            
            folium.Marker(
                location=region_coordinates[region],
                popup=f"{region}<br>Production: {production:,.0f} tons",
                icon=folium.DivIcon(html=f"""
                    <div style="font-family: Arial; color: black; font-weight: bold; font-size: 12px;">
                        {region.split(' ')[0]}
                    </div>
                """)
            ).add_to(m)
    
    # Display the map
    folium_static(m)
    
    # Production breakdown
    st.write("### Production Breakdown")
    
    if crop_type == "All Crops":
        # Pie chart of production by crop
        pie_data = production_data.groupby("Crop").agg({
            "Production (tons)": "sum"
        }).reset_index()
        
        fig = px.pie(pie_data, values="Production (tons)", names="Crop",
                   title="Production Distribution by Crop",
                   color_discrete_sequence=px.colors.qualitative.Set3)
    else:
        # Pie chart of production by region for selected crop
        pie_data = production_data.groupby("Region").agg({
            "Production (tons)": "sum"
        }).reset_index()
        
        fig = px.pie(pie_data, values="Production (tons)", names="Region",
                   title=f"{crop_type} Production Distribution by Region",
                   color_discrete_sequence=px.colors.qualitative.Set3)
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Growth analysis
    if time_period in ["Last 5 Years", "Last 3 Years"]:
        st.write("### Growth Analysis")
        
        # Calculate year-over-year growth
        if crop_type == "All Crops":
            growth_data = production_data.groupby(["Year", "Crop"]).agg({
                "Production (tons)": "sum"
            }).reset_index()
            
            # Calculate growth rate
            growth_data = growth_data.sort_values(["Crop", "Year"])
            growth_data["Previous Year"] = growth_data.groupby("Crop")["Production (tons)"].shift(1)
            growth_data["Growth Rate (%)"] = (growth_data["Production (tons)"] / growth_data["Previous Year"] - 1) * 100
            growth_data = growth_data.dropna()
            
            # Create bar chart
            fig = px.bar(growth_data, x="Year", y="Growth Rate (%)", color="Crop", barmode="group",
                       title="Year-over-Year Production Growth Rate by Crop",
                       labels={"Year": "Year", "Growth Rate (%)": "Growth Rate (%)"})
        else:
            growth_data = production_data.groupby(["Year", "Region"]).agg({
                "Production (tons)": "sum"
            }).reset_index()
            
            # Calculate growth rate
            growth_data = growth_data.sort_values(["Region", "Year"])
            growth_data["Previous Year"] = growth_data.groupby("Region")["Production (tons)"].shift(1)
            growth_data["Growth Rate (%)"] = (growth_data["Production (tons)"] / growth_data["Previous Year"] - 1) * 100
            growth_data = growth_data.dropna()
            
            # Create bar chart
            fig = px.bar(growth_data, x="Year", y="Growth Rate (%)", color="Region", barmode="group",
                       title=f"Year-over-Year {crop_type} Production Growth Rate by Region",
                       labels={"Year": "Year", "Growth Rate (%)": "Growth Rate (%)"})
        
        fig.update_layout(yaxis=dict(ticksuffix="%"))
        st.plotly_chart(fig, use_container_width=True)

def render_market_trends():
    st.subheader("Market Trends Analysis")
    
    # Filter options
    col1, col2, col3 = st.columns(3)
    with col1:
        product_type = st.selectbox("Product Type", ["Rice", "Tea", "Coconut", "Vegetables", "Fruits", "Spices"])
    with col2:
        time_period = st.selectbox("Time Period", ["5 Years", "3 Years", "1 Year", "6 Months"], key="market_time")
    with col3:
        market_type = st.selectbox("Market Type", ["Domestic", "Export", "Both"])
    
    # Sample data generation based on filters
    def generate_market_data(product, period, market):
        # Define time periods
        end_date = datetime.now()
        
        if period == "5 Years":
            start_date = end_date - timedelta(days=5*365)
            freq = "M"  # Monthly data
        elif period == "3 Years":
            start_date = end_date - timedelta(days=3*365)
            freq = "M"  # Monthly data
        elif period == "1 Year":
            start_date = end_date - timedelta(days=365)
            freq = "M"  # Monthly data
        else:  # 6 Months
            start_date = end_date - timedelta(days=180)
            freq = "W"  # Weekly data
        
        # Generate date range
        date_range = pd.date_range(start=start_date, end=end_date, freq=freq)
        
        # Base prices and patterns for different products and markets
        if product == "Rice":
            domestic_base = 85  # LKR per kg
            export_base = 1.2   # USD per kg
            seasonality = 0.15  # Seasonality factor
            trend = 0.07        # Annual upward trend
            volatility = 0.05   # Price volatility
        elif product == "Tea":
            domestic_base = 950  # LKR per kg
            export_base = 5.5    # USD per kg
            seasonality = 0.10   # Seasonality factor
            trend = 0.05         # Annual upward trend
            volatility = 0.07    # Price volatility
        elif product == "Coconut":
            domestic_base = 70   # LKR per nut
            export_base = 1.0    # USD per nut
            seasonality = 0.20   # Seasonality factor
            trend = 0.06         # Annual upward trend
            volatility = 0.08    # Price volatility
        elif product == "Vegetables":
            domestic_base = 120  # LKR per kg
            export_base = 1.8    # USD per kg
            seasonality = 0.25   # Seasonality factor
            trend = 0.04         # Annual upward trend
            volatility = 0.12    # Price volatility
        elif product == "Fruits":
            domestic_base = 180  # LKR per kg
            export_base = 2.5    # USD per kg
            seasonality = 0.30   # Seasonality factor
            trend = 0.05         # Annual upward trend
            volatility = 0.10    # Price volatility
        else:  # Spices
            domestic_base = 850  # LKR per kg
            export_base = 12.0   # USD per kg
            seasonality = 0.08   # Seasonality factor
            trend = 0.06         # Annual upward trend
            volatility = 0.06    # Price volatility
        
        # Generate price data
        data = []
        
        for date in date_range:
            # Time factors
            years_passed = (date - start_date).days / 365
            season_factor = 1 + seasonality * np.sin(date.month * np.pi / 6)
            trend_factor = 1 + trend * years_passed
            
            # Add some randomness
            random_factor = 1 + np.random.normal(0, volatility)
            
            # Calculate prices
            domestic_price = domestic_base * season_factor * trend_factor * random_factor
            export_price = export_base * season_factor * trend_factor * random_factor
            
            # USD to LKR exchange rate (simplified)
            exchange_rate = 200 + np.random.normal(0, 5) + years_passed * 10
            export_price_lkr = export_price * exchange_rate
            
            # Generate volume data
            if product == "Rice":
                base_volume = 50000  # tons per month
            elif product == "Tea":
                base_volume = 25000  # tons per month
            elif product == "Coconut":
                base_volume = 80000  # tons per month
            elif product == "Vegetables":
                base_volume = 35000  # tons per month
            elif product == "Fruits":
                base_volume = 30000  # tons per month
            else:  # Spices
                base_volume = 8000   # tons per month
            
            # Adjust for frequency
            if freq == "W":
                base_volume /= 4.33  # Convert monthly to weekly
            
            # Volume has its own seasonality
            volume_season = 1 + 0.2 * np.sin(date.month * np.pi / 6 + np.pi/2)  # Shifted from price seasonality
            volume = base_volume * volume_season * random_factor * 0.9
            
            # Domestic vs Export split
            domestic_volume = volume * 0.65  # 65% domestic
            export_volume = volume * 0.35   # 35% export
            
            if market == "Domestic":
                data.append({
                    "Date": date,
                    "Product": product,
                    "Market": "Domestic",
                    "Price (LKR/kg)": domestic_price,
                    "Volume (tons)": domestic_volume,
                    "Total Value (LKR)": domestic_price * domestic_volume * 1000  # tons to kg
                })
            elif market == "Export":
                data.append({
                    "Date": date,
                    "Product": product,
                    "Market": "Export",
                    "Price (LKR/kg)": export_price_lkr,
                    "Price (USD/kg)": export_price,
                    "Exchange Rate": exchange_rate,
                    "Volume (tons)": export_volume,
                    "Total Value (LKR)": export_price_lkr * export_volume * 1000,  # tons to kg
                    "Total Value (USD)": export_price * export_volume * 1000  # tons to kg
                })
            else:  # Both
                data.append({
                    "Date": date,
                    "Product": product,
                    "Market": "Domestic",
                    "Price (LKR/kg)": domestic_price,
                    "Volume (tons)": domestic_volume,
                    "Total Value (LKR)": domestic_price * domestic_volume * 1000  # tons to kg
                })
                
                data.append({
                    "Date": date,
                    "Product": product,
                    "Market": "Export",
                    "Price (LKR/kg)": export_price_lkr,
                    "Price (USD/kg)": export_price,
                    "Exchange Rate": exchange_rate,
                    "Volume (tons)": export_volume,
                    "Total Value (LKR)": export_price_lkr * export_volume * 1000,  # tons to kg
                    "Total Value (USD)": export_price * export_volume * 1000  # tons to kg
                })
        
        return pd.DataFrame(data)
    
    # Get market data based on filters
    market_data = generate_market_data(product_type, time_period, market_type)
    
    # Overview
    st.write("### Market Overview")
    
    # Calculate key metrics
    avg_price = market_data["Price (LKR/kg)"].mean()
    total_volume = market_data["Volume (tons)"].sum()
    total_value = market_data["Total Value (LKR)"].sum() / 1_000_000  # Convert to millions
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Average Price", f"Rs. {avg_price:.2f}/kg")
    with col2:
        st.metric("Total Volume", f"{total_volume:,.0f} tons")
    with col3:
        st.metric("Total Value", f"Rs. {total_value:,.0f} million")
    
    # Price trends
    st.write("### Price Trends")
    
    # Create price trend line chart
    if market_type == "Both":
        fig = px.line(market_data, x="Date", y="Price (LKR/kg)", color="Market",
                    title=f"{product_type} Price Trends",
                    labels={"Date": "Date", "Price (LKR/kg)": "Price (LKR/kg)"})
    else:
        fig = px.line(market_data, x="Date", y="Price (LKR/kg)",
                    title=f"{product_type} Price Trends ({market_type} Market)",
                    labels={"Date": "Date", "Price (LKR/kg)": "Price (LKR/kg)"})
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Volume trends
    st.write("### Volume Trends")
    
    # Create volume trend line chart
    if market_type == "Both":
        fig = px.line(market_data, x="Date", y="Volume (tons)", color="Market",
                    title=f"{product_type} Volume Trends",
                    labels={"Date": "Date", "Volume (tons)": "Volume (tons)"})
    else:
        fig = px.line(market_data, x="Date", y="Volume (tons)",
                    title=f"{product_type} Volume Trends ({market_type} Market)",
                    labels={"Date": "Date", "Volume (tons)": "Volume (tons)"})
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Seasonal patterns
    st.write("### Seasonal Price Patterns")
    
    # Group by month to see seasonal patterns
    market_data["Month"] = market_data["Date"].dt.month
    monthly_data = market_data.groupby(["Month", "Market"])["Price (LKR/kg)"].mean().reset_index()
    
    # Map month numbers to names
    month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    monthly_data["Month Name"] = monthly_data["Month"].apply(lambda x: month_names[x-1])
    
    # Create seasonal pattern chart
    if market_type == "Both":
        fig = px.line(monthly_data, x="Month Name", y="Price (LKR/kg)", color="Market",
                    title=f"{product_type} Seasonal Price Patterns",
                    labels={"Month Name": "Month", "Price (LKR/kg)": "Average Price (LKR/kg)"})
    else:
        monthly_data_single = monthly_data[monthly_data["Market"] == market_type]
        fig = px.line(monthly_data_single, x="Month Name", y="Price (LKR/kg)",
                    title=f"{product_type} Seasonal Price Patterns ({market_type} Market)",
                    labels={"Month Name": "Month", "Price (LKR/kg)": "Average Price (LKR/kg)"})
    
    # Update x-axis to show all month names in correct order
    fig.update_xaxes(categoryorder="array", categoryarray=month_names)
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Price-Volume Relationship
    st.write("### Price-Volume Relationship")
    
    # Create scatter plot of price vs. volume
    if market_type == "Both":
        fig = px.scatter(market_data, x="Volume (tons)", y="Price (LKR/kg)", color="Market",
                       title=f"{product_type} Price-Volume Relationship",
                       labels={"Volume (tons)": "Volume (tons)", "Price (LKR/kg)": "Price (LKR/kg)"},
                       trendline="ols")  # Add trendline
    else:
        fig = px.scatter(market_data, x="Volume (tons)", y="Price (LKR/kg)",
                       title=f"{product_type} Price-Volume Relationship ({market_type} Market)",
                       labels={"Volume (tons)": "Volume (tons)", "Price (LKR/kg)": "Price (LKR/kg)"},
                       trendline="ols")  # Add trendline
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Market Value Analysis
    st.write("### Market Value Analysis")
    
    # Group by date and market type for value analysis
    value_data = market_data.groupby(["Date", "Market"]).agg({
        "Total Value (LKR)": "sum"
    }).reset_index()
    
    # Convert to millions for better visualization
    value_data["Value (LKR millions)"] = value_data["Total Value (LKR)"] / 1_000_000
    
    # Create area chart showing market value over time
    if market_type == "Both":
        fig = px.area(value_data, x="Date", y="Value (LKR millions)", color="Market",
                    title=f"{product_type} Market Value Trends",
                    labels={"Date": "Date", "Value (LKR millions)": "Value (LKR millions)"})
    else:
        fig = px.area(value_data, x="Date", y="Value (LKR millions)",
                    title=f"{product_type} Market Value Trends ({market_type} Market)",
                    labels={"Date": "Date", "Value (LKR millions)": "Value (LKR millions)"})
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Additional export-specific analysis
    if market_type in ["Export", "Both"]:
        st.write("### Export Market Analysis")
        
        export_data = market_data[market_data["Market"] == "Export"]
        
        # Exchange rate impact
        if not export_data.empty:
            col1, col2 = st.columns(2)
            
            with col1:
                # Exchange rate trend
                fig = px.line(export_data, x="Date", y="Exchange Rate",
                            title="USD/LKR Exchange Rate Trend",
                            labels={"Date": "Date", "Exchange Rate": "Exchange Rate (LKR per USD)"})
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                # USD price trend
                fig = px.line(export_data, x="Date", y="Price (USD/kg)",
                            title=f"{product_type} Export Price (USD/kg)",
                            labels={"Date": "Date", "Price (USD/kg)": "Price (USD/kg)"})
                st.plotly_chart(fig, use_container_width=True)
            
            # Export value in USD
            export_value_usd = export_data["Total Value (USD)"].sum() / 1_000_000  # Convert to millions
            st.metric("Total Export Value", f"${export_value_usd:,.2f} million USD")

def render_regional_comparisons():
    st.subheader("Regional Comparative Analysis")
    
    # Filter options
    col1, col2, col3 = st.columns(3)
    with col1:
        metric_type = st.selectbox("Analysis Metric", ["Yield", "Production", "Area", "Value", "Growth Rate"])
    with col2:
        crop_selection = st.selectbox("Crop Type", ["Rice", "Tea", "Coconut", "Vegetables", "Fruits", "Spices"])
    with col3:
        year = st.selectbox("Reference Year", [2025, 2024, 2023, 2022, 2021, 2020])
    
    # Generate sample regional comparison data
    def generate_regional_data(metric, crop, ref_year):
        # Regions in Sri Lanka
        regions = ["Northern Province", "Eastern Province", "Southern Province", 
                  "Western Province", "Central Province", "North Western Province", 
                  "North Central Province", "Uva Province", "Sabaragamuwa Province"]
        
        # Base values for different metrics and crops
        if crop == "Rice":
            base_yield = 4.5       # tons per hectare
            base_area = 80000      # hectares
            base_price = 85000     # LKR per ton
        elif crop == "Tea":
            base_yield = 2.0       # tons per hectare
            base_area = 50000      # hectares
            base_price = 950000    # LKR per ton
        elif crop == "Coconut":
            base_yield = 6.0       # tons per hectare
            base_area = 60000      # hectares
            base_price = 70000     # LKR per ton
        elif crop == "Vegetables":
            base_yield = 15.0      # tons per hectare
            base_area = 30000      # hectares
            base_price = 120000    # LKR per ton
        elif crop == "Fruits":
            base_yield = 12.0      # tons per hectare
            base_area = 40000      # hectares
            base_price = 180000    # LKR per ton
        else:  # Spices
            base_yield = 3.5       # tons per hectare
            base_area = 20000      # hectares
            base_price = 850000    # LKR per ton
        
        # Regional specialties (regions with better suitability)
        if crop == "Rice":
            specialty_regions = ["Northern Province", "North Central Province", "Eastern Province"]
        elif crop == "Tea":
            specialty_regions = ["Central Province", "Uva Province", "Southern Province"]
        elif crop == "Coconut":
            specialty_regions = ["North Western Province", "Western Province", "Southern Province"]
        elif crop == "Vegetables":
            specialty_regions = ["Central Province", "Uva Province", "Western Province"]
        elif crop == "Fruits":
            specialty_regions = ["Eastern Province", "Southern Province", "Sabaragamuwa Province"]
        else:  # Spices
            specialty_regions = ["Western Province", "Sabaragamuwa Province", "Central Province"]
        
        # Generate data
        data = []
        np.random.seed(42)  # For reproducibility
        
        for region in regions:
            # Specialty region bonus
            specialty_factor = 1.3 if region in specialty_regions else 1.0
            
            # Regional factors
            region_yield_factor = specialty_factor * (0.85 + np.random.random() * 0.3)  # 0.85 to 1.15 non-specialty, 1.1 to 1.5 specialty
            region_area_factor = specialty_factor * (0.7 + np.random.random() * 0.6)    # 0.7 to 1.3 non-specialty, 0.9 to 1.7 specialty
            
            # Calculate metric values
            yield_value = base_yield * region_yield_factor
            area = base_area * region_area_factor
            production = yield_value * area
            value = production * base_price
            
            # Previous year values (for growth rate)
            prev_yield = yield_value * (0.92 + np.random.random() * 0.08)  # 0.92 to 1.0 of current
            prev_area = area * (0.94 + np.random.random() * 0.08)          # 0.94 to 1.02 of current
            prev_production = prev_yield * prev_area
            prev_value = prev_production * (base_price * 0.95)             # 0.95 of current price
            
            # Calculate growth rates
            yield_growth = ((yield_value / prev_yield) - 1) * 100
            area_growth = ((area / prev_area) - 1) * 100
            production_growth = ((production / prev_production) - 1) * 100
            value_growth = ((value / prev_value) - 1) * 100
            
            # Add to dataset
            data.append({
                "Region": region,
                "Crop": crop,
                "Year": ref_year,
                "Yield (tons/ha)": yield_value,
                "Area (ha)": area,
                "Production (tons)": production,
                "Value (LKR)": value,
                "Yield Growth (%)": yield_growth,
                "Area Growth (%)": area_growth,
                "Production Growth (%)": production_growth,
                "Value Growth (%)": value_growth
            })
        
        return pd.DataFrame(data)
    
    # Get data based on filters
    regional_data = generate_regional_data(metric_type, crop_selection, year)
    
    # Select the relevant metric based on user choice
    if metric_type == "Yield":
        metric_column = "Yield (tons/ha)"
        y_label = "Yield (tons/ha)"
        title_metric = "Yield"
    elif metric_type == "Production":
        metric_column = "Production (tons)"
        y_label = "Production (tons)"
        title_metric = "Production"
    elif metric_type == "Area":
        metric_column = "Area (ha)"
        y_label = "Area (hectares)"
        title_metric = "Cultivated Area"
    elif metric_type == "Value":
        metric_column = "Value (LKR)"
        y_label = "Value (LKR)"
        title_metric = "Market Value"
    else:  # Growth Rate
        metric_column = "Production Growth (%)"
        y_label = "Growth Rate (%)"
        title_metric = "Production Growth Rate"
    
    # Sort data by the selected metric
    sorted_data = regional_data.sort_values(by=metric_column, ascending=False)
    
    # Display regional comparison chart
    st.write(f"### Regional {title_metric} Comparison for {crop_selection} ({year})")
    
    fig = px.bar(sorted_data, x="Region", y=metric_column,
               title=f"{crop_selection} {title_metric} by Region ({year})",
               labels={"Region": "Region", metric_column: y_label},
               color=metric_column,
               color_continuous_scale=px.colors.sequential.Viridis)
    
    # Add average line
    avg_value = sorted_data[metric_column].mean()
    fig.add_hline(y=avg_value, line_dash="dash", annotation_text=f"Average: {avg_value:.2f}")
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Regional map visualization
    st.write(f"### Regional {title_metric} Map")
    
    # Sri Lanka regions with approximate coordinates
    region_coordinates = {
        "Northern Province": [9.6583, 80.0250],
        "Eastern Province": [7.8731, 81.5000],
        "Southern Province": [6.0535, 80.2210],
        "Western Province": [6.9271, 79.8612],
        "Central Province": [7.2906, 80.6337],
        "North Western Province": [7.7500, 80.0000],
        "North Central Province": [8.3350, 80.5000],
        "Uva Province": [6.8433, 81.0333],
        "Sabaragamuwa Province": [6.7056, 80.3847]
    }
    
    # Create a map centered on Sri Lanka
    m = folium.Map(location=[7.8731, 80.7718], zoom_start=8)
    
    # Calculate scaling factor for bubbles based on the metric
    max_value = regional_data[metric_column].max()
    min_value = regional_data[metric_column].min()
    
    # Define color scale based on metric values
    def get_color(value):
        # Normalize value between 0 and 1
        norm_value = (value - min_value) / (max_value - min_value) if max_value > min_value else 0.5
        
        # Create color gradient (green to red)
        if norm_value < 0.25:
            return '#d73027'  # Red
        elif norm_value < 0.5:
            return '#fc8d59'  # Orange
        elif norm_value < 0.75:
            return '#fee08b'  # Yellow
        else:
            return '#1a9850'  # Green
    
    # Add data markers
    for _, row in regional_data.iterrows():
        region = row["Region"]
        value = row[metric_column]
        
        if region in region_coordinates:
            # Scale radius based on value (normalized to make it visually appealing)
            radius = 20000 * np.sqrt((value - min_value) / (max_value - min_value)) if max_value > min_value else 10000
            
            # In case of growth rate, handle negative values
            if metric_type == "Growth Rate":
                color = '#d73027' if value < 0 else '#1a9850'  # Red for negative, green for positive
            else:
                color = get_color(value)
            
            # Create circle marker
            folium.Circle(
                location=region_coordinates[region],
                radius=radius,
                popup=f"{region}<br>{title_metric}: {value:,.2f}",
                color=color,
                fill=True,
                fill_color=color,
                fill_opacity=0.6
            ).add_to(m)
            
            # Add region labels
            folium.Marker(
                location=region_coordinates[region],
                popup=f"{region}<br>{title_metric}: {value:,.2f}",
                icon=folium.DivIcon(html=f"""
                    <div style="font-family: Arial; color: black; font-weight: bold; font-size: 12px;">
                        {region.split(' ')[0]}: {value:.1f}
                    </div>
                """)
            ).add_to(m)
    
    # Display the map
    folium_static(m)
    
    # Regional performance analysis
    st.write("### Regional Performance Analysis")
    
    # Create a radar chart for top 5 regions
    top_regions = sorted_data.head(5)
    
    # Prepare data for radar chart
    categories = ["Yield (tons/ha)", "Production (tons)", "Area (ha)", "Value (LKR)"]
    
    # Normalize values for radar chart
    radar_data = pd.DataFrame({
        "Region": top_regions["Region"],
        "Normalized Yield": top_regions["Yield (tons/ha)"] / regional_data["Yield (tons/ha)"].max(),
        "Normalized Production": top_regions["Production (tons)"] / regional_data["Production (tons)"].max(),
        "Normalized Area": top_regions["Area (ha)"] / regional_data["Area (ha)"].max(),
        "Normalized Value": top_regions["Value (LKR)"] / regional_data["Value (LKR)"].max()
    })
    
    # Create radar chart
    fig = go.Figure()
    
    for _, row in radar_data.iterrows():
        fig.add_trace(go.Scatterpolar(
            r=[row["Normalized Yield"], row["Normalized Production"], 
               row["Normalized Area"], row["Normalized Value"]],
            theta=categories,
            fill='toself',
            name=row["Region"]
        ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 1]
            )),
        showlegend=True,
        title=f"Top 5 Regions Performance Comparison for {crop_selection}"
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Detailed performance table
    st.write("### Detailed Regional Performance Data")
    
    # Format data for display
    display_data = regional_data.copy()
    display_data["Value (LKR millions)"] = display_data["Value (LKR)"] / 1_000_000
    
    # Select relevant columns for display
    display_cols = ["Region", "Yield (tons/ha)", "Area (ha)", "Production (tons)", 
                   "Value (LKR millions)", "Production Growth (%)"]
    
    # Format columns
    formatted_data = display_data[display_cols].copy()
    formatted_data["Yield (tons/ha)"] = formatted_data["Yield (tons/ha)"].map("{:.2f}".format)
    formatted_data["Area (ha)"] = formatted_data["Area (ha)"].map("{:,.0f}".format)
    formatted_data["Production (tons)"] = formatted_data["Production (tons)"].map("{:,.0f}".format)
    formatted_data["Value (LKR millions)"] = formatted_data["Value (LKR millions)"].map("{:,.2f}".format)
    formatted_data["Production Growth (%)"] = formatted_data["Production Growth (%)"].map("{:+.2f}%".format)
    
    # Display table
    st.dataframe(formatted_data.sort_values(by=metric_column, ascending=False))

def render_custom_reports():
    st.subheader("Custom Report Generator")
    
    st.write("Create customized reports by selecting data elements and visualization options.")
    
    # Report type
    report_type = st.selectbox("Report Type", [
        "Crop Performance Report",
        "Regional Comparison Report",
        "Market Analysis Report",
        "Year-over-Year Comparison",
        "Seasonal Patterns Report"
    ], key="custom_report_type")
    
    # Report configuration
    st.write("### Report Configuration")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Common parameters
        crop = st.selectbox("Crop Type", ["Rice", "Tea", "Coconut", "Vegetables", "Fruits", "Spices"], key="report_crop_type")
        time_period = st.selectbox("Time Period", ["Last 5 Years", "Last 3 Years", "Last Year", "Last 6 Months"], key="report_time_period")
        
        # Report-specific parameters
        if report_type == "Crop Performance Report":
            metrics = st.multiselect("Performance Metrics", 
                                   ["Yield", "Production", "Area", "Value", "Growth Rate"],
                                   default=["Yield", "Production"],
                                   key="performance_metrics")
        
        elif report_type == "Regional Comparison Report":
            regions = st.multiselect("Regions to Compare", 
                                   ["Northern Province", "Eastern Province", "Southern Province", 
                                    "Western Province", "Central Province", "North Western Province", 
                                    "North Central Province", "Uva Province", "Sabaragamuwa Province"],
                                   default=["Northern Province", "Eastern Province", "Southern Province"],
                                   key="regions_to_compare")
        
        elif report_type == "Market Analysis Report":
            market_type = st.selectbox("Market Type", ["Domestic", "Export", "Both"], key="report_market_type")
            price_metrics = st.multiselect("Price Metrics", 
                                         ["Average Price", "Price Trends", "Price Volatility", "Price-Volume Relationship"],
                                         default=["Average Price", "Price Trends"],
                                         key="price_metrics")
        
        elif report_type == "Year-over-Year Comparison":
            base_year = st.selectbox("Base Year", [2025, 2024, 2023, 2022, 2021], key="report_base_year")
            comparison_year = st.selectbox("Comparison Year", [2024, 2023, 2022, 2021, 2020], key="report_comparison_year")
            
        elif report_type == "Seasonal Patterns Report":
            seasons = st.multiselect("Seasons to Analyze", 
                                   ["Growing Season", "Harvest Season", "Marketing Season", "All Seasons"],
                                   default=["All Seasons"],
                                   key="seasons_to_analyze")
    
    with col2:
        # Visualization options
        st.write("Visualization Options")
        chart_types = st.multiselect("Chart Types",
                                  ["Bar Charts", "Line Charts", "Pie Charts", "Maps", "Radar Charts", "Tables"],
                                  default=["Bar Charts", "Line Charts"],
                                  key="chart_types")
        
        include_summary = st.checkbox("Include Executive Summary", value=True, key="include_summary")
        include_tables = st.checkbox("Include Data Tables", value=True, key="include_tables")
        include_recommendations = st.checkbox("Include Recommendations", value=True, key="include_recommendations")
        
        # Export format
        export_format = st.selectbox("Export Format", ["PDF", "Excel", "CSV", "Interactive HTML"], key="report_export_format")
    
    # Report preview
    st.write("### Report Preview")
    
    # Generate a sample preview based on the report type
    if report_type == "Crop Performance Report":
        st.write(f"#### {crop} Performance Report")
        
        # Sample visualizations
        if "Bar Charts" in chart_types:
            # Create sample bar chart
            years = ["2020", "2021", "2022", "2023", "2024", "2025"]
            if time_period == "Last 3 Years":
                years = years[-3:]
            elif time_period == "Last Year":
                years = years[-1:]
            
            fig = go.Figure()
            if "Yield" in metrics:
                fig.add_trace(go.Bar(
                    x=years,
                    y=[4.2, 4.3, 4.5, 4.7, 4.9, 5.1][-len(years):],
                    name="Yield (tons/ha)"
                ))
            
            if "Production" in metrics:
                fig.add_trace(go.Bar(
                    x=years,
                    y=[420000, 450000, 480000, 510000, 540000, 570000][-len(years):],
                    name="Production (tons)"
                ))
                
            fig.update_layout(title=f"{crop} Performance Over Time", barmode='group')
            st.plotly_chart(fig, use_container_width=True)
        
        # Sample executive summary
        if include_summary:
            st.write("#### Executive Summary")
            st.write(f"""
            This report presents a comprehensive analysis of {crop} performance over the {time_period.lower()}. 
            Overall, {crop} production has shown a steady increase with an average annual growth rate of 6.5%. 
            Yield improvements have been the primary driver of increased production, with technological 
            improvements and better farm management practices contributing significantly.
            """)
        
        # Sample recommendations
        if include_recommendations:
            st.write("#### Recommendations")
            st.write("""
            1. **Continue yield improvement initiatives**: The data shows yield improvements are driving production growth.
            2. **Focus on high-performing regions**: Allocate resources to regions showing the highest productivity.
            3. **Improve market access**: Despite production increases, some regions show limited market connectivity.
            4. **Invest in storage facilities**: To handle increased production and reduce post-harvest losses.
            5. **Enhance quality standards**: To maintain premium pricing and access export markets.
            """)
    
    elif report_type == "Regional Comparison Report":
        st.write(f"#### Regional Comparison Report: {crop}")
        
        # Sample map visualization
        if "Maps" in chart_types:
            st.info("Regional performance map would be displayed here.")
        
        # Sample bar chart
        if "Bar Charts" in chart_types:
            fig = px.bar(
                x=regions,
                y=[4.8, 3.9, 5.2][:len(regions)],
                title=f"{crop} Yield by Region",
                labels={"x": "Region", "y": "Yield (tons/ha)"}
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Sample radar chart
        if "Radar Charts" in chart_types:
            fig = go.Figure()
            
            for i, region in enumerate(regions):
                fig.add_trace(go.Scatterpolar(
                    r=[0.8 + i*0.1, 0.7 + i*0.15, 0.6 + i*0.2, 0.75 + i*0.1],
                    theta=["Yield", "Production", "Area", "Value"],
                    fill='toself',
                    name=region
                ))
            
            fig.update_layout(
                polar=dict(
                    radialaxis=dict(
                        visible=True,
                        range=[0, 1]
                    )),
                showlegend=True,
                title=f"Regional Performance Comparison for {crop}"
            )
            
            st.plotly_chart(fig, use_container_width=True)
    
    elif report_type == "Market Analysis Report":
        st.write(f"#### {crop} Market Analysis Report")
        
        # Sample price trend chart
        if "Line Charts" in chart_types:
            # Create sample line chart for price trends
            dates = pd.date_range(start="2020-01-01", periods=60, freq="M")
            if time_period == "Last 3 Years":
                dates = dates[-36:]
            elif time_period == "Last Year":
                dates = dates[-12:]
            elif time_period == "Last 6 Months":
                dates = dates[-6:]
                
            # Generate sample price data
            np.random.seed(42)
            base_price = 100
            trend = np.linspace(0, 0.3, len(dates))
            seasonality = 0.15 * np.sin(np.linspace(0, 2*np.pi * (len(dates)/12), len(dates)))
            noise = np.random.normal(0, 0.05, len(dates))
            
            prices = base_price * (1 + trend + seasonality + noise)
            
            # Create DataFrame
            price_df = pd.DataFrame({
                "Date": dates,
                "Price": prices
            })
            
            # Create line chart
            fig = px.line(price_df, x="Date", y="Price",
                        title=f"{crop} Price Trends ({market_type} Market)",
                        labels={"Date": "Date", "Price": "Price (LKR/kg)"})
            
            st.plotly_chart(fig, use_container_width=True)
        
        # Sample price-volume relationship
        if "Average Price" in price_metrics and "Bar Charts" in chart_types:
            # Create a bar chart showing average prices
            years = ["2020", "2021", "2022", "2023", "2024", "2025"]
            if time_period == "Last 3 Years":
                years = years[-3:]
            elif time_period == "Last Year":
                years = years[-1:]
                
            avg_prices = [85, 88, 92, 97, 103, 110][-len(years):]
            
            fig = px.bar(
                x=years,
                y=avg_prices,
                title=f"Average {crop} Prices by Year",
                labels={"x": "Year", "y": "Average Price (LKR/kg)"}
            )
            
            st.plotly_chart(fig, use_container_width=True)
    
    elif report_type == "Year-over-Year Comparison":
        st.write(f"#### {crop} Year-over-Year Comparison: {base_year} vs {comparison_year}")
        
        # Sample comparison chart
        if "Bar Charts" in chart_types:
            metrics = ["Yield (tons/ha)", "Production (tons)", "Area (ha)", "Value (LKR million)"]
            base_values = [4.9, 540000, 110000, 42000]
            comp_values = [4.6, 480000, 105000, 36000]
            
            fig = go.Figure()
            
            fig.add_trace(go.Bar(
                x=metrics,
                y=base_values,
                name=str(base_year)
            ))
            
            fig.add_trace(go.Bar(
                x=metrics,
                y=comp_values,
                name=str(comparison_year)
            ))
            
            fig.update_layout(
                title=f"{crop} Performance Comparison: {base_year} vs {comparison_year}",
                barmode='group',
                yaxis=dict(type='log')  # Log scale for better visualization of different magnitudes
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        # Percentage change chart
        if "Line Charts" in chart_types:
            # Calculate percentage changes
            pct_changes = [(b - c) / c * 100 for b, c in zip(base_values, comp_values)]
            
            fig = px.bar(
                x=metrics,
                y=pct_changes,
                title=f"Percentage Change: {base_year} vs {comparison_year}",
                labels={"x": "Metric", "y": "Percentage Change (%)"}
            )
            
            # Add a zero line
            fig.add_hline(y=0, line_dash="dash", line_color="gray")
            
            # Color bars based on positive/negative
            fig.update_traces(marker_color=['green' if x >= 0 else 'red' for x in pct_changes])
            
            st.plotly_chart(fig, use_container_width=True)
    
    elif report_type == "Seasonal Patterns Report":
        st.write(f"#### {crop} Seasonal Patterns Analysis")
        
        # Sample seasonal pattern chart
        if "Line Charts" in chart_types:
            months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
            
            # Price seasonality
            prices = [95, 92, 90, 88, 92, 97, 103, 108, 105, 102, 99, 97]
            
            # Production seasonality (different pattern)
            production = [70, 60, 50, 45, 55, 70, 90, 100, 95, 85, 80, 75]
            
            # Create line chart
            fig = go.Figure()
            
            fig.add_trace(go.Scatter(
                x=months,
                y=prices,
                mode='lines+markers',
                name='Price Index'
            ))
            
            fig.add_trace(go.Scatter(
                x=months,
                y=production,
                mode='lines+markers',
                name='Production Index'
            ))
            
            fig.update_layout(
                title=f"{crop} Seasonal Patterns",
                xaxis_title='Month',
                yaxis_title='Index Value (Base 100)',
                hovermode='x unified'
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
            # Seasonal recommendations
            if include_recommendations:
                st.write("#### Seasonal Recommendations")
                st.write("""
                1. **Optimal Planting Schedule**: Based on the seasonal patterns, optimal planting should be timed for early [Season].
                2. **Market Timing Strategy**: Consider timing market sales to align with the price peaks in [Month].
                3. **Storage Strategy**: Invest in storage solutions to maintain product quality during high-production months.
                4. **Diversification Opportunity**: Consider supplementary crops with different seasonal patterns.
                5. **Financial Planning**: Arrange credit facilities to align with periods of high input costs and low revenue.
                """)
    
    # Report generation
    st.write("### Generate Report")
    
    col1, col2 = st.columns(2)
    with col1:
        report_name = st.text_input("Report Name", f"{report_type} - {crop} - {datetime.now().strftime('%Y-%m-%d')}", key="analytics_report_name")
    with col2:
        include_logo = st.checkbox("Include ASCASPAI Logo", value=True, key="include_logo")
    
    if st.button("Generate Report", key="generate_report_button"):
        st.success(f"Report '{report_name}' generated successfully. Would be available for download as a {export_format} file.")

def render_export_options():
    st.subheader("Export Options")
    
    st.write("Export agricultural data and reports in various formats.")
    
    # Export categories
    export_category = st.selectbox("Export Category", [
        "Production Data",
        "Market Data",
        "Crop Performance",
        "Regional Comparison",
        "Custom Report",
        "Raw Data"
    ], key="export_category")
    
    # Common parameters
    col1, col2, col3 = st.columns(3)
    with col1:
        time_period = st.selectbox("Time Period", 
                                 ["Last 5 Years", "Last 3 Years", "Last Year", "Last 6 Months", "Custom Range"],
                                 key="export_time_period")
    with col2:
        if export_category in ["Production Data", "Crop Performance", "Regional Comparison"]:
            crop_type = st.selectbox("Crop Type", 
                                   ["All Crops", "Rice", "Tea", "Coconut", "Vegetables", "Fruits", "Spices"],
                                   key="export_crop_type")
        else:
            data_granularity = st.selectbox("Data Granularity", 
                                          ["Yearly", "Quarterly", "Monthly", "Weekly"],
                                          key="export_data_granularity")
    with col3:
        export_format = st.selectbox("Export Format", 
                                   ["Excel (.xlsx)", "CSV (.csv)", "PDF Report (.pdf)", "Interactive Dashboard (.html)"],
                                   key="export_format")
    
    # Custom date range if selected
    if time_period == "Custom Range":
        col1, col2 = st.columns(2)
        with col1:
            start_date = st.date_input("Start Date", datetime.now() - timedelta(days=365), key="export_start_date")
        with col2:
            end_date = st.date_input("End Date", datetime.now(), key="export_end_date")
    
    # Additional options based on export category
    if export_category == "Production Data":
        st.write("#### Production Data Options")
        
        metrics = st.multiselect("Metrics to Include", 
                               ["Yield", "Production Volume", "Harvested Area", "Value", "Growth Rate"],
                               default=["Yield", "Production Volume", "Harvested Area"],
                               key="production_metrics")
        
        include_regions = st.checkbox("Include Regional Breakdown", value=True, key="include_regions_production")
        include_charts = st.checkbox("Include Charts", value=True, key="include_charts_production")
    
    elif export_category == "Market Data":
        st.write("#### Market Data Options")
        
        market_type = st.selectbox("Market Type", ["Domestic", "Export", "Both"], key="market_type_export")
        
        metrics = st.multiselect("Metrics to Include", 
                               ["Price", "Volume", "Value", "Price Volatility", "Seasonal Patterns"],
                               default=["Price", "Volume", "Value"],
                               key="market_metrics")
        
        include_charts = st.checkbox("Include Charts", value=True, key="include_charts_market")
    
    elif export_category == "Crop Performance":
        st.write("#### Crop Performance Options")
        
        performance_metrics = st.multiselect("Performance Metrics", 
                                           ["Yield Trends", "Production Growth", "Area Changes", "Value Analysis", "Efficiency Metrics"],
                                           default=["Yield Trends", "Production Growth"],
                                           key="performance_metrics")
        
        comparison_basis = st.selectbox("Comparison Basis", 
                                      ["Year-over-Year", "Against Targets", "Against Industry Average"],
                                      key="comparison_basis")
        
    elif export_category == "Regional Comparison":
        st.write("#### Regional Comparison Options")
        
        regions = st.multiselect("Regions to Include", 
                               ["Northern Province", "Eastern Province", "Southern Province", 
                                "Western Province", "Central Province", "North Western Province", 
                                "North Central Province", "Uva Province", "Sabaragamuwa Province"],
                               default=["All Provinces"],
                               key="regions_to_include")
        
        comparison_metrics = st.multiselect("Comparison Metrics", 
                                          ["Yield", "Production", "Area", "Growth Rate", "Value", "Efficiency"],
                                          default=["Yield", "Production"],
                                          key="comparison_metrics")
        
        include_maps = st.checkbox("Include Maps", value=True, key="include_maps")
    
    elif export_category == "Custom Report":
        st.write("#### Custom Report Options")
        
        report_title = st.text_input("Report Title", "Agricultural Performance Report", key="analytics_report_title")
        include_summary = st.checkbox("Include Executive Summary", value=True, key="report_include_summary")
        include_methodology = st.checkbox("Include Methodology Section", value=True, key="report_include_methodology")
        include_recommendations = st.checkbox("Include Recommendations", value=True, key="report_include_recommendations")
        
        # Chart selections
        chart_types = st.multiselect("Chart Types to Include",
                                   ["Bar Charts", "Line Charts", "Pie Charts", "Maps", "Scatter Plots", "Heatmaps"],
                                   default=["Bar Charts", "Line Charts"],
                                   key="report_chart_types")
    
    elif export_category == "Raw Data":
        st.write("#### Raw Data Options")
        
        data_tables = st.multiselect("Data Tables to Include",
                                   ["Production", "Prices", "Land Use", "Weather", "Inputs", "Costs", "Yields"],
                                   default=["Production", "Prices", "Yields"],
                                   key="raw_data_tables")
        
        data_format = st.radio("Data Format", ["Wide Format", "Long Format"], key="raw_data_format")
        
        include_metadata = st.checkbox("Include Metadata", value=True, key="include_metadata")
    
    # Export preview
    st.write("### Export Preview")
    
    if export_format == "Excel (.xlsx)":
        st.info("Excel export will include multiple sheets with data and charts.")
        
        # Sample Excel structure
        excel_structure = [
            "Sheet 1: Summary",
            "Sheet 2: Detailed Data",
            "Sheet 3: Charts",
            "Sheet 4: Methodology",
            "Sheet 5: Metadata"
        ]
        
        # Filter based on options
        if export_category == "Raw Data":
            excel_structure = ["Sheet 1: Data Dictionary"] + [f"Sheet {i+2}: {table}" for i, table in enumerate(data_tables)]
        
        if not include_charts and "Sheet 3: Charts" in excel_structure:
            excel_structure.remove("Sheet 3: Charts")
        
        if export_category != "Custom Report" or not include_methodology:
            if "Sheet 4: Methodology" in excel_structure:
                excel_structure.remove("Sheet 4: Methodology")
        
        if export_category == "Raw Data" and not include_metadata:
            if "Sheet 5: Metadata" in excel_structure:
                excel_structure.remove("Sheet 5: Metadata")
        
        # Display excel structure
        st.write("#### Excel File Structure")
        for sheet in excel_structure:
            st.write(f"- {sheet}")
    
    elif export_format == "CSV (.csv)":
        st.info("CSV export will include raw data only, without charts or formatting.")
        
        # Show sample CSV data
        st.write("#### Sample CSV Content")
        
        # Generate sample data based on category
        if export_category == "Production Data":
            sample_data = {
                "Year": [2020, 2021, 2022, 2023, 2024, 2025],
                "Crop": ["Rice", "Rice", "Rice", "Rice", "Rice", "Rice"],
                "Yield (tons/ha)": [4.2, 4.3, 4.5, 4.7, 4.9, 5.1],
                "Production (tons)": [420000, 450000, 480000, 510000, 540000, 570000],
                "Area (ha)": [100000, 105000, 107000, 108000, 110000, 112000]
            }
        elif export_category == "Market Data":
            sample_data = {
                "Date": pd.date_range(start="2025-01-01", periods=6, freq="M").strftime("%Y-%m-%d"),
                "Product": ["Rice", "Rice", "Rice", "Rice", "Rice", "Rice"],
                "Market": ["Domestic", "Domestic", "Domestic", "Domestic", "Domestic", "Domestic"],
                "Price (LKR/kg)": [85, 87, 86, 88, 90, 92],
                "Volume (tons)": [35000, 34000, 36000, 38000, 37000, 35000]
            }
        else:
            sample_data = {
                "Year": [2020, 2021, 2022, 2023, 2024, 2025],
                "Region": ["Northern", "Northern", "Northern", "Northern", "Northern", "Northern"],
                "Crop": ["Rice", "Rice", "Rice", "Rice", "Rice", "Rice"],
                "Value": [100, 105, 110, 115, 120, 125]
            }
        
        # Convert to DataFrame and display
        sample_df = pd.DataFrame(sample_data)
        st.dataframe(sample_df.head())
    
    elif export_format == "PDF Report (.pdf)":
        st.info("PDF export will include formatted report with data, charts, and analysis.")
        
        # Display a mockup of the PDF
        st.write("#### PDF Report Layout")
        st.markdown("""
        1. **Cover Page** - Title, date, and ASCASPAI logo
        2. **Table of Contents**
        3. **Executive Summary** - Key findings and highlights
        4. **Introduction** - Purpose and scope of the report
        5. **Methodology** - Data sources and analytical approach
        6. **Key Findings** - Detailed analysis with charts and tables
        7. **Regional Analysis** - Breakdown by geographic regions
        8. **Conclusions & Recommendations**
        9. **Appendix** - Detailed data tables
        """)
        
        # Sample chart
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=["2020", "2021", "2022", "2023", "2024", "2025"],
            y=[4.2, 4.3, 4.5, 4.7, 4.9, 5.1],
            name="Yield (tons/ha)"
        ))
        
        fig.update_layout(title="Sample Chart for PDF Report")
        st.plotly_chart(fig, use_container_width=True)
    
    else:  # Interactive Dashboard
        st.info("Interactive dashboard export will include dynamic visualizations that users can filter and explore.")
        
        # Show preview of interactive elements
        st.write("#### Interactive Dashboard Preview")
        st.markdown("""
        The interactive dashboard will include:
        - **Interactive filters** - Select crops, regions, time periods
        - **Dynamic charts** - Respond to user selections
        - **Drill-down capability** - Click for more detailed information
        - **Export functionality** - Download specific views as images or data
        - **Multiple tabs** - Organized by topic or analytical area
        """)
        
        # Sample interactive element
        st.write("**Sample Interactive Filter:**")
        sample_filter = st.slider("Year Selection", 2020, 2025, (2022, 2025), key="sample_year_filter")
        st.write(f"Selected years: {sample_filter[0]} to {sample_filter[1]}")
        
        # Sample chart that would be interactive
        years = list(range(2020, 2026))
        filtered_years = [y for y in years if sample_filter[0] <= y <= sample_filter[1]]
        filtered_data = [4.2, 4.3, 4.5, 4.7, 4.9, 5.1]
        filtered_data = filtered_data[sample_filter[0]-2020:sample_filter[1]-2019]
        
        fig = px.line(
            x=filtered_years,
            y=filtered_data,
            title="Interactive Chart Example",
            labels={"x": "Year", "y": "Yield (tons/ha)"}
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    # Generate export
    col1, col2 = st.columns(2)
    with col1:
        filename = st.text_input("Filename", f"ASCASPAI_{export_category.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}", key="analytics_export_filename")
    
    if st.button("Generate Export", key="generate_export_button"):
        st.success(f"'{filename}' generated successfully.")
        
        if export_format == "Excel (.xlsx)":
            st.info("Excel file would be downloaded with all selected data and charts.")
        elif export_format == "CSV (.csv)":
            st.info("CSV file would be downloaded with raw data.")
        elif export_format == "PDF Report (.pdf)":
            st.info("PDF report would be downloaded with formatted analysis and visualizations.")
        else:
            st.info("Interactive dashboard HTML file would be downloaded for local viewing.")


if __name__ == "__main__":
    app()