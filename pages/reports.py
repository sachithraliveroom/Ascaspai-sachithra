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
from utils.data_loader import load_sample_data, get_weather_data, get_historical_data
from utils.visualization import plot_prediction_results, plot_geographic_data

def app():
    st.title("Reports")
    st.write("Generate and view reports on agricultural data and predictions.")
    
    # Create tabs for different report types
    tab1, tab2, tab3, tab4 = st.tabs(["Yield Reports", "Land Utilization", "Weather Impact", "Market Analysis"])
    
    with tab1:
        st.subheader("Yield Prediction Summary")
        
        # Date range selection
        col1, col2 = st.columns(2)
        with col1:
            start_date = st.date_input("Start Date", datetime.now() - timedelta(days=90))
        with col2:
            end_date = st.date_input("End Date", datetime.now())
        
        # Crop selection
        crop_types = st.multiselect(
            "Select Crops", 
            ["Rice", "Wheat", "Corn", "Potato", "Tomato", "Cotton"],
            default=["Rice", "Wheat", "Corn"]
        )
        
        # Location selection
        location = st.selectbox(
            "Location",
            ["All", "Western", "Central", "Southern", "Northern", "Eastern", "North-Western", "North-Central", "Uva", "Sabaragamuwa"]
        )
        
        # Generate report button
        if st.button("Generate Yield Report"):
            with st.spinner("Generating report..."):
                # Sample data for the MVP
                if not crop_types:
                    st.warning("Please select at least one crop type.")
                else:
                    prediction_data = pd.DataFrame({
                        'Crop': crop_types,
                        'Predicted Yield (tons/ha)': [round(random.uniform(3.0, 8.0), 1) for _ in range(len(crop_types))],
                        'Actual Yield (tons/ha)': [round(random.uniform(2.8, 7.5), 1) for _ in range(len(crop_types))],
                        'Prediction Accuracy (%)': [round(random.uniform(90, 98), 1) for _ in range(len(crop_types))]
                    })
                    
                    # Calculate difference and add it to the dataframe
                    prediction_data['Difference (tons/ha)'] = round(prediction_data['Predicted Yield (tons/ha)'] - prediction_data['Actual Yield (tons/ha)'], 1)
                    
                    st.success("Yield Prediction Report generated successfully!")
                    st.dataframe(prediction_data)
                    
                    # Visualization - Bar chart comparing predicted vs actual yield
                    fig = px.bar(
                        prediction_data, 
                        x='Crop', 
                        y=['Predicted Yield (tons/ha)', 'Actual Yield (tons/ha)'],
                        barmode='group', 
                        title='Predicted vs Actual Yield by Crop',
                        color_discrete_map={
                            'Predicted Yield (tons/ha)': '#4CAF50', 
                            'Actual Yield (tons/ha)': '#2196F3'
                        }
                    )
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # Accuracy visualization
                    fig2 = px.line(
                        prediction_data, 
                        x='Crop', 
                        y='Prediction Accuracy (%)',
                        markers=True, 
                        title='Prediction Accuracy by Crop'
                    )
                    fig2.update_layout(yaxis_range=[85, 100])
                    st.plotly_chart(fig2, use_container_width=True)
                    
                    # Monthly trend analysis
                    st.subheader("Monthly Yield Trend")
                    
                    # Generate monthly data for selected crops
                    months = pd.date_range(start=start_date, end=end_date, freq='MS').strftime("%b %Y")
                    
                    monthly_data = []
                    for crop in crop_types:
                        base_yield = prediction_data[prediction_data['Crop'] == crop]['Actual Yield (tons/ha)'].values[0]
                        for i, month in enumerate(months):
                            # Add some trend and seasonal variation
                            seasonal_factor = 1.0 + 0.1 * np.sin(i * np.pi / 6)  # Seasonal cycle
                            trend_factor = 1.0 + 0.02 * (i / len(months))  # Slight upward trend
                            random_factor = random.uniform(0.95, 1.05)  # Random variation
                            
                            monthly_yield = base_yield * seasonal_factor * trend_factor * random_factor
                            
                            monthly_data.append({
                                'Month': month,
                                'Crop': crop,
                                'Yield (tons/ha)': round(monthly_yield, 2)
                            })
                    
                    monthly_df = pd.DataFrame(monthly_data)
                    
                    # Create line chart for monthly trends
                    fig3 = px.line(
                        monthly_df,
                        x='Month',
                        y='Yield (tons/ha)',
                        color='Crop',
                        title='Monthly Yield Trends',
                        markers=True
                    )
                    st.plotly_chart(fig3, use_container_width=True)
                    
                    # Key insights
                    st.subheader("Key Insights")
                    
                    # Calculate some insights
                    avg_accuracy = prediction_data['Prediction Accuracy (%)'].mean()
                    best_performing_crop = prediction_data.loc[prediction_data['Actual Yield (tons/ha)'].idxmax()]['Crop']
                    worst_prediction = prediction_data.loc[prediction_data['Prediction Accuracy (%)'].idxmin()]
                    
                    st.info(f"**Average prediction accuracy:** {avg_accuracy:.1f}%")
                    st.info(f"**Best performing crop:** {best_performing_crop} with {prediction_data[prediction_data['Crop'] == best_performing_crop]['Actual Yield (tons/ha)'].values[0]} tons/ha")
                    st.warning(f"**Least accurate prediction:** {worst_prediction['Crop']} with {worst_prediction['Prediction Accuracy (%)']}% accuracy")
                    
                    # Recommendations
                    st.subheader("Recommendations")
                    
                    for crop in crop_types:
                        crop_data = prediction_data[prediction_data['Crop'] == crop]
                        
                        # Generate crop-specific recommendations
                        if crop_data['Difference (tons/ha)'].values[0] > 0.5:
                            st.warning(f"**{crop}**: Actual yield was significantly lower than predicted. Consider soil testing and improved irrigation.")
                        elif crop_data['Difference (tons/ha)'].values[0] < -0.5:
                            st.success(f"**{crop}**: Actual yield exceeded predictions. Document your successful practices for future reference.")
                        else:
                            st.info(f"**{crop}**: Predictions were accurate. Continue with current farming practices.")
    
    with tab2:
        st.subheader("Land Utilization Report")
        
        # Report parameters
        report_year = st.selectbox("Year", [2023, 2022, 2021, 2020], index=0)
        report_region = st.selectbox("Region", ["National", "Western", "Central", "Southern", "Northern", "Eastern", "North-Western", "North-Central", "Uva", "Sabaragamuwa"])
        
        # Generate report button
        if st.button("Generate Land Utilization Report"):
            with st.spinner("Generating report..."):
                # Sample data for the MVP
                land_data = pd.DataFrame({
                    'Land Type': ['Agricultural', 'Commercial', 'Residential', 'Fallow', 'Forest', 'Other'],
                    'Area (hectares)': [15000, 5000, 8000, 2000, 4000, 1000],
                })
                
                # Calculate percentages
                total_area = land_data['Area (hectares)'].sum()
                land_data['Percentage'] = round(land_data['Area (hectares)'] / total_area * 100, 1)
                
                st.success("Land Utilization Report generated successfully!")
                st.dataframe(land_data)
                
                # Visualization
                fig = px.pie(
                    land_data, 
                    values='Area (hectares)', 
                    names='Land Type', 
                    title=f'Land Utilization by Type - {report_region} ({report_year})'
                )
                st.plotly_chart(fig, use_container_width=True)
                
                # Agricultural land breakdown
                st.subheader("Agricultural Land Breakdown")
                
                # Sample data for agricultural land breakdown
                agri_breakdown = pd.DataFrame({
                    'Crop Type': ['Rice', 'Wheat', 'Corn', 'Pulses', 'Oilseeds', 'Vegetables', 'Fruits', 'Other'],
                    'Area (hectares)': [4500, 3800, 2200, 1500, 1200, 800, 600, 400]
                })
                
                # Calculate percentages
                agri_total = agri_breakdown['Area (hectares)'].sum()
                agri_breakdown['Percentage'] = round(agri_breakdown['Area (hectares)'] / agri_total * 100, 1)
                
                # Create bar chart
                fig2 = px.bar(
                    agri_breakdown,
                    x='Crop Type',
                    y='Area (hectares)',
                    title=f'Agricultural Land Usage by Crop Type - {report_region} ({report_year})',
                    color='Crop Type'
                )
                st.plotly_chart(fig2, use_container_width=True)
                
                # Additional metrics
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total Agricultural Land", f"{land_data[land_data['Land Type'] == 'Agricultural']['Area (hectares)'].values[0]:,} ha")
                with col2:
                    cultivation_rate = (agri_total - land_data[land_data['Land Type'] == 'Fallow']['Area (hectares)'].values[0]) / agri_total * 100
                    st.metric("Cultivation Rate", f"{cultivation_rate:.1f}%")
                with col3:
                    unused_potential = land_data[land_data['Land Type'] == 'Fallow']['Area (hectares)'].values[0]
                    st.metric("Unused Potential", f"{unused_potential:,} ha")
                
                # Land utilization trend
                st.subheader("Land Utilization Trend")
                
                # Generate historical data for land utilization
                years = list(range(report_year-4, report_year+1))
                
                historical_data = []
                base_agricultural = land_data[land_data['Land Type'] == 'Agricultural']['Area (hectares)'].values[0]
                base_fallow = land_data[land_data['Land Type'] == 'Fallow']['Area (hectares)'].values[0]
                
                for year in years:
                    # Create some trend (increasing agricultural land, decreasing fallow)
                    year_diff = year - (report_year-4)
                    agricultural = base_agricultural * (0.9 + 0.025 * year_diff)
                    fallow = base_fallow * (1.1 - 0.05 * year_diff)
                    
                    historical_data.append({
                        'Year': year,
                        'Agricultural Land (ha)': int(agricultural),
                        'Fallow Land (ha)': int(fallow)
                    })
                
                historical_df = pd.DataFrame(historical_data)
                
                # Create line chart
                fig3 = px.line(
                    historical_df,
                    x='Year',
                    y=['Agricultural Land (ha)', 'Fallow Land (ha)'],
                    title=f'Land Utilization Trend - {report_region}',
                    markers=True
                )
                st.plotly_chart(fig3, use_container_width=True)
                
                # Key insights
                st.subheader("Key Insights")
                
                st.info(f"**Agricultural land** represents **{land_data[land_data['Land Type'] == 'Agricultural']['Percentage'].values[0]}%** of total land area in {report_region}.")
                st.info(f"**Top crop by land usage**: {agri_breakdown.iloc[0]['Crop Type']} utilizing {agri_breakdown.iloc[0]['Percentage']}% of agricultural land.")
                st.warning(f"**Fallow land opportunity**: {unused_potential:,} hectares of fallow land could be utilized for cultivation.")
                
                # Trend insight
                latest_agri = historical_df.iloc[-1]['Agricultural Land (ha)']
                oldest_agri = historical_df.iloc[0]['Agricultural Land (ha)']
                change_percent = (latest_agri - oldest_agri) / oldest_agri * 100
                
                if change_percent > 0:
                    st.success(f"Agricultural land has **increased by {change_percent:.1f}%** over the past 5 years.")
                else:
                    st.error(f"Agricultural land has **decreased by {abs(change_percent):.1f}%** over the past 5 years.")
    
    with tab3:
        st.subheader("Weather Impact Analysis")
        
        # Report parameters
        weather_crop = st.selectbox("Crop", ["Rice", "Wheat", "Corn", "Potato", "Tomato", "Cotton"], key="weather_crop")
        weather_period = st.selectbox("Period", ["Last 6 months", "Last year", "Last 2 years"], key="weather_period")
        weather_location = st.selectbox("Location", ["Western", "Central", "Southern", "Northern", "Eastern", "North-Western", "North-Central", "Uva", "Sabaragamuwa"], key="weather_location")
        
        # Generate report button
        if st.button("Generate Weather Impact Report"):
            with st.spinner("Generating report..."):
                # Sample data for the MVP
                # Calculate date range based on selected period
                end_date = datetime.now()
                if weather_period == "Last 6 months":
                    start_date = end_date - timedelta(days=180)
                    months = 6
                elif weather_period == "Last year":
                    start_date = end_date - timedelta(days=365)
                    months = 12
                else:  # Last 2 years
                    start_date = end_date - timedelta(days=730)
                    months = 24
                
                # Generate monthly data
                months_range = pd.date_range(start=start_date, end=end_date, freq='MS')
                
                weather_impact = []
                for i, month in enumerate(months_range):
                    month_str = month.strftime('%b %Y')
                    
                    # Generate realistic seasonal weather data
                    month_num = month.month
                    if month_num in [12, 1, 2]:  # Winter
                        rainfall = round(random.uniform(20, 50))
                        temperature = round(random.uniform(15, 22))
                    elif month_num in [3, 4, 5]:  # Spring
                        rainfall = round(random.uniform(40, 80))
                        temperature = round(random.uniform(22, 28))
                    elif month_num in [6, 7, 8]:  # Summer/Monsoon
                        rainfall = round(random.uniform(120, 250))
                        temperature = round(random.uniform(28, 35))
                    else:  # Fall
                        rainfall = round(random.uniform(50, 100))
                        temperature = round(random.uniform(24, 30))
                    
                    # Add some randomness
                    rainfall = max(0, rainfall + random.randint(-20, 20))
                    temperature = max(10, temperature + random.uniform(-2, 2))
                    
                    # Calculate yield impact
                    # Different crops have different optimal conditions
                    if weather_crop == "Rice":
                        # Rice likes high rainfall and warm temps
                        rainfall_impact = min(1.2, max(0.8, rainfall / 150))
                        temp_impact = min(1.2, max(0.8, temperature / 28))
                    elif weather_crop == "Wheat":
                        # Wheat prefers moderate rainfall and cooler temps
                        rainfall_impact = min(1.2, max(0.8, 100 / max(1, rainfall)))
                        temp_impact = min(1.2, max(0.8, 22 / max(1, temperature)))
                    else:
                        # Other crops - general model
                        rainfall_impact = min(1.2, max(0.8, (100 - abs(rainfall - 100)) / 100))
                        temp_impact = min(1.2, max(0.8, (30 - abs(temperature - 25)) / 30))
                    
                    # Combined impact
                    yield_impact = round((rainfall_impact * temp_impact - 1) * 100, 1)
                    
                    weather_impact.append({
                        'Month': month_str,
                        'Rainfall (mm)': rainfall,
                        'Temperature (°C)': round(temperature, 1),
                        'Yield Impact (%)': yield_impact
                    })
                
                weather_df = pd.DataFrame(weather_impact)
                
                st.success("Weather Impact Analysis generated successfully!")
                st.dataframe(weather_df)
                
                # Visualization - Line chart for weather patterns
                fig = px.line(
                    weather_df,
                    x='Month',
                    y=['Rainfall (mm)', 'Temperature (°C)'],
                    title=f'Weather Patterns for {weather_crop} in {weather_location}',
                    markers=True
                )
                
                # Use secondary y-axis for temperature
                fig.update_layout(
                    yaxis=dict(title='Rainfall (mm)'),
                    yaxis2=dict(
                        title='Temperature (°C)',
                        overlaying='y',
                        side='right'
                    )
                )
                
                # Move temperature to secondary y-axis
                fig.data[1].update(yaxis='y2')
                
                st.plotly_chart(fig, use_container_width=True)
                
                # Visualization - Yield impact
                fig2 = px.bar(
                    weather_df,
                    x='Month',
                    y='Yield Impact (%)',
                    title=f'Weather Impact on {weather_crop} Yield in {weather_location}',
                    color='Yield Impact (%)',
                    color_continuous_scale=px.colors.diverging.RdYlGn
                )
                st.plotly_chart(fig2, use_container_width=True)
                
                # Scatter plot - Weather impact relationship
                fig3 = px.scatter(
                    weather_df, 
                    x='Rainfall (mm)', 
                    y='Temperature (°C)', 
                    size='Yield Impact (%)', 
                    color='Yield Impact (%)',
                    color_continuous_scale=px.colors.diverging.RdYlGn,
                    hover_name='Month', 
                    size_max=15,
                    title=f'Weather Factors and Yield Impact for {weather_crop}'
                )
                st.plotly_chart(fig3, use_container_width=True)
                
                # Key insights
                st.subheader("Key Insights")
                
                # Calculate key metrics
                avg_impact = weather_df['Yield Impact (%)'].mean()
                best_month = weather_df.loc[weather_df['Yield Impact (%)'].idxmax()]
                worst_month = weather_df.loc[weather_df['Yield Impact (%)'].idxmin()]
                
                st.info(f"**Average yield impact**: {avg_impact:.1f}% over the analyzed period")
                st.success(f"**Best weather conditions**: {best_month['Month']} with yield impact of +{best_month['Yield Impact (%)']}%")
                st.warning(f"**Challenging weather conditions**: {worst_month['Month']} with yield impact of {worst_month['Yield Impact (%)']}%")
                
                # Correlation analysis
                rainfall_corr = np.corrcoef(weather_df['Rainfall (mm)'], weather_df['Yield Impact (%)'])[0, 1]
                temp_corr = np.corrcoef(weather_df['Temperature (°C)'], weather_df['Yield Impact (%)'])[0, 1]
                
                st.info(f"**Rainfall correlation with yield**: {rainfall_corr:.2f}")
                st.info(f"**Temperature correlation with yield**: {temp_corr:.2f}")
                
                # Recommendations
                st.subheader("Recommendations")
                
                if weather_crop == "Rice":
                    if avg_impact < 0:
                        st.warning("Consider improving water management systems to mitigate rainfall variability impacts.")
                    else:
                        st.success("Current conditions are favorable for rice cultivation.")
                elif weather_crop == "Wheat":
                    if temp_corr < -0.3:
                        st.warning("Higher temperatures are negatively affecting wheat yields. Consider earlier planting to avoid hot periods.")
                    else:
                        st.success("Current temperature conditions are suitable for wheat cultivation.")
                else:
                    if avg_impact < 0:
                        st.warning(f"Weather conditions have negatively impacted {weather_crop} yield. Consider implementing climate-resilient varieties.")
                    else:
                        st.success(f"Weather conditions have been generally favorable for {weather_crop}.")
    
    with tab4:
        st.subheader("Market Analysis Report")
        
        # Report parameters
        market_crop = st.selectbox("Crop", ["Rice", "Wheat", "Corn", "Potato", "Tomato", "Cotton"], key="market_crop")
        market_period = st.selectbox("Period", ["Last 6 months", "Last year", "Last 2 years"], key="market_period")
        
        # Generate report button
        if st.button("Generate Market Analysis Report"):
            with st.spinner("Generating report..."):
                # Sample data for the MVP
                # Calculate date range based on selected period
                end_date = datetime.now()
                if market_period == "Last 6 months":
                    start_date = end_date - timedelta(days=180)
                    periods = 6
                elif market_period == "Last year":
                    start_date = end_date - timedelta(days=365)
                    periods = 12
                else:  # Last 2 years
                    start_date = end_date - timedelta(days=730)
                    periods = 24
                
                # Generate monthly data
                date_range = pd.date_range(start=start_date, end=end_date, freq='MS')
                
                # Base price for different crops (USD per ton)
                base_prices = {
                    "Rice": 350,
                    "Wheat": 280,
                    "Corn": 220,
                    "Potato": 180,
                    "Tomato": 320,
                    "Cotton": 1600
                }
                
                base_price = base_prices.get(market_crop, 300)
                
                # Generate market data
                market_data = []
                for i, date in enumerate(date_range):
                    month_str = date.strftime('%b %Y')
                    
                    # Create price trend with some seasonality and randomness
                    trend_factor = 1 + (i / periods) * 0.1  # Slight upward trend
                    season_factor = 1 + 0.05 * np.sin(i * np.pi / 6)  # Seasonal variation
                    random_factor = random.uniform(0.95, 1.05)  # Random noise
                    
                    price = round(base_price * trend_factor * season_factor * random_factor, 2)
                    
                    # Volume varies inversely with price to some extent
                    base_volume = 1000  # tons
                    volume_factor = random.uniform(0.9, 1.1) * (1 - (price / base_price - 1) * 0.5)
                    volume = round(base_volume * volume_factor)
                    
                    # Supply varies with seasons
                    supply_level = int(70 + 30 * np.sin((i + 3) * np.pi / 6))
                    
                    # Demand varies with price
                    demand_level = int(80 - (price / base_price - 1) * 50)
                    demand_level = max(40, min(95, demand_level))
                    
                    market_data.append({
                        'Month': month_str,
                        'Price (USD/ton)': price,
                        'Volume (tons)': volume,
                        'Supply Level (%)': supply_level,
                        'Demand Level (%)': demand_level
                    })
                
                market_df = pd.DataFrame(market_data)
                
                st.success("Market Analysis Report generated successfully!")
                st.dataframe(market_df)
                
                # Price trend visualization
                fig = px.line(
                    market_df,
                    x='Month',
                    y='Price (USD/ton)',
                    title=f'{market_crop} Price Trend',
                    markers=True
                )
                st.plotly_chart(fig, use_container_width=True)
                
                # Volume trend visualization
                fig2 = px.bar(
                    market_df,
                    x='Month',
                    y='Volume (tons)',
                    title=f'{market_crop} Trading Volume',
                    color='Price (USD/ton)',
                    color_continuous_scale='Viridis'
                )
                st.plotly_chart(fig2, use_container_width=True)
                
                # Supply and demand visualization
                fig3 = px.line(
                    market_df,
                    x='Month',
                    y=['Supply Level (%)', 'Demand Level (%)'],
                    title=f'{market_crop} Supply and Demand Levels',
                    markers=True
                )
                st.plotly_chart(fig3, use_container_width=True)
                
                # Price vs. volume scatter plot
                fig4 = px.scatter(
                    market_df,
                    x='Price (USD/ton)',
                    y='Volume (tons)',
                    color='Month',
                    title=f'Price vs. Volume Relationship for {market_crop}',
                    trendline='ols'  # Add trend line
                )
                st.plotly_chart(fig4, use_container_width=True)
                
                # Market metrics
                st.subheader("Market Metrics")
                
                # Calculate key metrics
                current_price = market_df.iloc[-1]['Price (USD/ton)']
                avg_price = market_df['Price (USD/ton)'].mean()
                max_price = market_df['Price (USD/ton)'].max()
                min_price = market_df['Price (USD/ton)'].min()
                price_volatility = market_df['Price (USD/ton)'].std() / avg_price * 100
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Current Price", f"${current_price:.2f}/ton")
                    price_change = (current_price / market_df.iloc[0]['Price (USD/ton)'] - 1) * 100
                    st.metric("Price Change", f"{price_change:.1f}%", f"{price_change:.1f}%")
                
                with col2:
                    st.metric("Average Price", f"${avg_price:.2f}/ton")
                    st.metric("Price Range", f"${min_price:.2f} - ${max_price:.2f}")
                
                with col3:
                    st.metric("Price Volatility", f"{price_volatility:.1f}%")
                    
                    # Calculate current supply-demand balance
                    current_supply = market_df.iloc[-1]['Supply Level (%)']
                    current_demand = market_df.iloc[-1]['Demand Level (%)']
                    balance = current_supply - current_demand
                    
                    balance_label = "Surplus" if balance > 0 else "Deficit"
                    st.metric("Supply-Demand Balance", f"{abs(balance)}% {balance_label}")
                
                # Market insights
                st.subheader("Market Insights")
                
                # Price trend analysis
                first_half = market_df.iloc[:len(market_df)//2]
                second_half = market_df.iloc[len(market_df)//2:]
                
                first_half_avg = first_half['Price (USD/ton)'].mean()
                second_half_avg = second_half['Price (USD/ton)'].mean()
                
                trend_percent = (second_half_avg / first_half_avg - 1) * 100
                
                if trend_percent > 5:
                    st.success(f"**Strong upward price trend**: Prices have increased by {trend_percent:.1f}% in the latter half of the period.")
                elif trend_percent > 0:
                    st.info(f"**Slight upward price trend**: Prices have increased by {trend_percent:.1f}% in the latter half of the period.")
                elif trend_percent > -5:
                    st.info(f"**Stable price trend**: Prices have changed minimally ({trend_percent:.1f}%) in the latter half of the period.")
                else:
                    st.warning(f"**Downward price trend**: Prices have decreased by {abs(trend_percent):.1f}% in the latter half of the period.")
                
                # Supply-demand analysis
                if balance > 10:
                    st.warning(f"Current market shows a **supply surplus of {balance}%**. Prices may face downward pressure.")
                elif balance > 0:
                    st.info(f"Current market shows a **slight supply surplus of {balance}%**. Market is relatively balanced.")
                elif balance > -10:
                    st.info(f"Current market shows a **slight demand surplus of {abs(balance)}%**. Prices may face upward pressure.")
                else:
                    st.success(f"Current market shows a **demand surplus of {abs(balance)}%**. Strong support for prices.")
                
                # Price-volume correlation
                price_volume_corr = np.corrcoef(market_df['Price (USD/ton)'], market_df['Volume (tons)'])[0, 1]
                
                if price_volume_corr < -0.5:
                    st.info(f"Strong negative correlation ({price_volume_corr:.2f}) between price and volume indicates **elastic demand**.")
                elif price_volume_corr < 0:
                    st.info(f"Weak negative correlation ({price_volume_corr:.2f}) between price and volume indicates **slightly elastic demand**.")
                elif price_volume_corr < 0.5:
                    st.info(f"Weak positive correlation ({price_volume_corr:.2f}) between price and volume indicates **steady market dynamics**.")
                else:
                    st.info(f"Strong positive correlation ({price_volume_corr:.2f}) between price and volume indicates **inelastic demand**.")
                
                # Market forecast and recommendations
                st.subheader("Market Forecast and Recommendations")
                
                # Simple forecast based on recent trend
                last_3_months = market_df.iloc[-3:]
                recent_trend = (last_3_months.iloc[-1]['Price (USD/ton)'] / last_3_months.iloc[0]['Price (USD/ton)'] - 1) * 100
                
                if recent_trend > 5:
                    st.success("**Short-term forecast**: Continued price strength likely based on recent momentum.")
                    st.info("**Recommendation**: Consider staggered selling to take advantage of potential further price increases.")
                elif recent_trend > 0:
                    st.info("**Short-term forecast**: Prices likely to remain stable with slight upward bias.")
                    st.info("**Recommendation**: Regular selling at market prices to maintain consistent income flow.")
                elif recent_trend > -5:
                    st.info("**Short-term forecast**: Prices likely to remain stable with slight downward pressure.")
                    st.info("**Recommendation**: Consider forward contracts to lock in current prices.")
                else:
                    st.warning("**Short-term forecast**: Continued price weakness likely based on recent downward momentum.")
                    st.info("**Recommendation**: Consider delaying sales if storage is available, or utilize hedging strategies.")
                
                # Balance-based recommendation
                if current_supply < current_demand:
                    st.success("**Market opportunity**: Current demand exceeds supply, creating favorable selling conditions.")
                else:
                    st.warning("**Market caution**: Current supply exceeds demand, creating challenging selling conditions.")
    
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

if __name__ == "__main__":
    app()
