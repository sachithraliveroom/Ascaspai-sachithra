import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import folium
from streamlit_folium import folium_static
from datetime import datetime, timedelta
import sys
import os

# Add parent directory to path to import utils
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.data_loader import get_weather_data, get_default_locations, get_historical_data
from utils.data_processor import analyze_crop_suitability

def app():
    st.title("Real-Time Weather Integration")
    st.write("Access up-to-date weather data for agricultural planning and analysis.")
    
    # Create tabs for different weather data visualizations
    tab1, tab2, tab3 = st.tabs(["Current Weather", "Weather & Crop Planning", "Weather Map"])
    
    with tab1:
        st.subheader("Current Weather Data")
        
        # Location selector
        location = st.selectbox(
            "Select Location",
            ["Western Province", "Central Province", "Southern Province", "Northern Province", "Eastern Province", 
             "North Western Province", "North Central Province", "Uva Province", "Sabaragamuwa Province"]
        )
        
        # Fetch weather data using OpenWeatherMap API
        weather_data = get_weather_data(location)
        
        if weather_data:
            # Display data source (API or fallback)
            source_text = weather_data.get('data_source', 'Weather Data')
            st.info(f"Source: {source_text}")
            
            # Create columns for weather display
            col1, col2 = st.columns(2)
            
            with col1:
                # Display current weather metrics
                city_name = weather_data.get('city', location)
                st.markdown(f"### {city_name}, {location}")
                st.markdown(f"**Date:** {weather_data['date']}")
                
                st.metric("Temperature", f"{weather_data['temperature']}°C")
                st.metric("Humidity", f"{weather_data['humidity']}%")
            
            with col2:
                st.metric("Rainfall", f"{weather_data['rainfall']} mm")
                st.metric("Wind Speed", f"{weather_data['wind_speed']} m/s")
                
                # Weather advice based on conditions
                temp = weather_data['temperature']
                humidity = weather_data['humidity']
                rainfall = weather_data['rainfall']
                
                if rainfall > 100:
                    st.warning("⚠️ Heavy rainfall detected. Consider drainage management.")
                elif rainfall > 50:
                    st.info("☔ Moderate rainfall. Good conditions for most crops.")
                elif rainfall < 10 and temp > 30:
                    st.warning("⚠️ Dry conditions. Consider irrigation planning.")
                
                if temp > 35:
                    st.warning("🔥 High temperatures may stress certain crops.")
                elif temp < 15:
                    st.warning("❄️ Low temperatures may affect tropical crops.")
            
            # Display forecast data
            st.subheader("5-Day Forecast")
            
            if 'forecast' in weather_data and weather_data['forecast']:
                # Create forecast dataframe
                forecast_df = pd.DataFrame(weather_data['forecast'])
                
                # Temperature forecast chart
                temp_fig = px.line(
                    forecast_df, 
                    x='date', 
                    y='temperature',
                    markers=True,
                    title="Temperature Forecast (°C)"
                )
                temp_fig.update_layout(
                    xaxis_title="Date",
                    yaxis_title="Temperature (°C)"
                )
                st.plotly_chart(temp_fig, use_container_width=True)
                
                # Rainfall and humidity forecast
                col1, col2 = st.columns(2)
                
                with col1:
                    rain_fig = px.bar(
                        forecast_df, 
                        x='date', 
                        y='rainfall',
                        title="Expected Rainfall (mm)"
                    )
                    rain_fig.update_layout(
                        xaxis_title="Date",
                        yaxis_title="Rainfall (mm)"
                    )
                    st.plotly_chart(rain_fig, use_container_width=True)
                
                with col2:
                    humidity_fig = px.line(
                        forecast_df, 
                        x='date', 
                        y='humidity',
                        markers=True,
                        title="Humidity Forecast (%)"
                    )
                    humidity_fig.update_layout(
                        xaxis_title="Date",
                        yaxis_title="Humidity (%)"
                    )
                    st.plotly_chart(humidity_fig, use_container_width=True)
                
                # Display forecast data in table
                st.dataframe(forecast_df)
            else:
                st.error("Forecast data not available.")
        else:
            st.error("Failed to fetch weather data. Please try again later.")
    
    with tab2:
        st.subheader("Weather & Crop Planning")
        st.write("Analyze weather conditions for optimal crop planning.")
        
        # Two-column layout
        col1, col2 = st.columns([2, 3])
        
        with col1:
            # Location and crop selection
            location = st.selectbox(
                "Select Location",
                ["Western Province", "Central Province", "Southern Province", "Northern Province", "Eastern Province", 
                 "North Western Province", "North Central Province", "Uva Province", "Sabaragamuwa Province"],
                key="planning_location"
            )
            
            crop_type = st.selectbox(
                "Select Crop Type",
                ["Rice", "Wheat", "Corn", "Potato", "Tomato", "Cotton"]
            )
            
            # Fetch current weather
            weather_data = get_weather_data(location)
            
            if weather_data:
                st.subheader("Current Weather")
                st.metric("Temperature", f"{weather_data['temperature']}°C")
                st.metric("Humidity", f"{weather_data['humidity']}%")
                st.metric("Rainfall", f"{weather_data['rainfall']} mm")
            
            # Analysis button
            if st.button("Analyze Weather & Crop Suitability"):
                if weather_data:
                    # Create location data for crop suitability analysis
                    location_data = {
                        "soil_type": "Loamy",  # Default soil type
                        "temperature": weather_data["temperature"],
                        "rainfall": weather_data["rainfall"]
                    }
                    
                    # Analyze crop suitability
                    suitability = analyze_crop_suitability(location_data, crop_type)
                    
                    # Display results
                    st.subheader("Crop Suitability Analysis")
                    st.metric("Suitability Score", f"{suitability['suitability_score']}%")
                    
                    # Color-code the suitability
                    if suitability['suitability_score'] >= 80:
                        st.success("✅ Excellent conditions for this crop!")
                    elif suitability['suitability_score'] >= 60:
                        st.info("✓ Good conditions for this crop.")
                    elif suitability['suitability_score'] >= 40:
                        st.warning("⚠️ Moderate conditions. Some challenges expected.")
                    else:
                        st.error("❌ Poor conditions for this crop. Consider alternatives.")
                    
                    # Show recommendations
                    if suitability["recommendations"]:
                        st.subheader("Recommendations")
                        for rec in suitability["recommendations"]:
                            st.info(rec)
                else:
                    st.error("Weather data not available for analysis.")
        
        with col2:
            st.subheader("Historical Weather Analysis")
            
            # Date range selection
            col1, col2 = st.columns(2)
            with col1:
                start_date = st.date_input("Start Date", value=datetime.now() - timedelta(days=30))
            with col2:
                end_date = st.date_input("End Date", value=datetime.now())
            
            # Convert to string format
            start_date_str = start_date.strftime('%Y-%m-%d')
            end_date_str = end_date.strftime('%Y-%m-%d')
            
            # Location selection for historical data
            location_hist = st.selectbox(
                "Select Location for Historical Data",
                ["Western Province", "Central Province", "Southern Province", "Northern Province", "Eastern Province", 
                 "North Western Province", "North Central Province", "Uva Province", "Sabaragamuwa Province"],
                key="historical_location"
            )
            
            crop_hist = st.selectbox(
                "Select Crop Type for Historical Data",
                ["Rice", "Wheat", "Corn", "Potato", "Tomato", "Cotton"],
                key="historical_crop"
            )
            
            # Fetch historical data
            if st.button("Fetch Historical Data"):
                historical_data = get_historical_data(location_hist, crop_hist, start_date_str, end_date_str)
                
                if isinstance(historical_data, tuple):
                    daily_data, monthly_data = historical_data
                    
                    # Display daily temperature variation
                    temp_fig = px.line(
                        daily_data, 
                        x='date', 
                        y='temperature',
                        title=f"Temperature Variation ({start_date_str} to {end_date_str})"
                    )
                    st.plotly_chart(temp_fig, use_container_width=True)
                    
                    # Display rainfall data
                    rain_fig = px.bar(
                        daily_data, 
                        x='date', 
                        y='rainfall',
                        title=f"Rainfall Data ({start_date_str} to {end_date_str})"
                    )
                    st.plotly_chart(rain_fig, use_container_width=True)
                    
                    # Display yield projections if available
                    if 'yield' in monthly_data.columns:
                        st.subheader("Monthly Yield Projections")
                        yield_fig = px.bar(
                            monthly_data, 
                            x='month', 
                            y='yield',
                            title=f"Estimated Yield for {crop_hist} (tons/hectare)"
                        )
                        st.plotly_chart(yield_fig, use_container_width=True)
                elif isinstance(historical_data, pd.DataFrame) and not historical_data.empty:
                    # Just daily data
                    # Display daily temperature variation
                    temp_fig = px.line(
                        historical_data, 
                        x='date', 
                        y='temperature',
                        title=f"Temperature Variation ({start_date_str} to {end_date_str})"
                    )
                    st.plotly_chart(temp_fig, use_container_width=True)
                    
                    # Display rainfall data
                    rain_fig = px.bar(
                        historical_data, 
                        x='date', 
                        y='rainfall',
                        title=f"Rainfall Data ({start_date_str} to {end_date_str})"
                    )
                    st.plotly_chart(rain_fig, use_container_width=True)
                else:
                    st.error("No historical data available for the selected period.")
    
    with tab3:
        st.subheader("Weather Map")
        st.write("Visualize weather patterns across different regions of Sri Lanka.")
        
        # Create a map centered at Sri Lanka
        m = folium.Map(location=[7.8731, 80.7718], zoom_start=8)
        
        # Get default locations
        locations = get_default_locations()
        
        # Fetch weather data for each location and add to map
        for location_name, coords in locations.items():
            # Fetch weather data
            weather = get_weather_data(location_name)
            
            if weather:
                # Determine icon color based on temperature
                temp = weather['temperature']
                if temp > 30:
                    color = 'red'
                elif temp > 25:
                    color = 'orange'
                elif temp > 20:
                    color = 'green'
                else:
                    color = 'blue'
                
                # Create popup content
                popup_html = f"""
                <h4>{location_name}</h4>
                <b>Temperature:</b> {weather['temperature']}°C<br>
                <b>Humidity:</b> {weather['humidity']}%<br>
                <b>Rainfall:</b> {weather['rainfall']} mm<br>
                <b>Wind Speed:</b> {weather['wind_speed']} m/s<br>
                <b>Date:</b> {weather['date']}<br>
                """
                
                # Add marker
                folium.Marker(
                    location=[coords['lat'], coords['lon']],
                    popup=folium.Popup(popup_html, max_width=300),
                    tooltip=f"{location_name}: {weather['temperature']}°C",
                    icon=folium.Icon(color=color, icon='cloud')
                ).add_to(m)
        
        # Display the map
        folium_static(m)
        
        # Weather type selection
        weather_type = st.radio(
            "Select Weather Parameter to Visualize",
            ["Temperature", "Rainfall", "Humidity"]
        )
        
        # Fetch data for all regions and visualize
        weather_data_all = []
        
        for location_name in locations.keys():
            weather = get_weather_data(location_name)
            if weather:
                weather_data_all.append({
                    'location': location_name,
                    'temperature': weather['temperature'],
                    'rainfall': weather['rainfall'],
                    'humidity': weather['humidity']
                })
        
        if weather_data_all:
            # Create a dataframe
            df = pd.DataFrame(weather_data_all)
            
            # Create visualization based on selection
            if weather_type == "Temperature":
                fig = px.bar(
                    df, 
                    x='location', 
                    y='temperature',
                    title="Temperature by Region (°C)",
                    color='temperature',
                    color_continuous_scale=px.colors.sequential.Inferno
                )
                fig.update_layout(xaxis_title="Region", yaxis_title="Temperature (°C)")
            elif weather_type == "Rainfall":
                fig = px.bar(
                    df, 
                    x='location', 
                    y='rainfall',
                    title="Rainfall by Region (mm)",
                    color='rainfall',
                    color_continuous_scale=px.colors.sequential.Blues
                )
                fig.update_layout(xaxis_title="Region", yaxis_title="Rainfall (mm)")
            else:  # Humidity
                fig = px.bar(
                    df, 
                    x='location', 
                    y='humidity',
                    title="Humidity by Region (%)",
                    color='humidity',
                    color_continuous_scale=px.colors.sequential.Viridis
                )
                fig.update_layout(xaxis_title="Region", yaxis_title="Humidity (%)")
            
            st.plotly_chart(fig, use_container_width=True)