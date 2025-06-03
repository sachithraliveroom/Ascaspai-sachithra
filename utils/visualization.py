import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import folium
from folium.plugins import MarkerCluster

def plot_prediction_results(prediction_data):
    """
    Create a visualization of prediction results
    
    Args:
        prediction_data (pandas.DataFrame): Prediction results
    
    Returns:
        plotly.graph_objects.Figure: Plotly figure object
    """
    # Create a bar chart of predicted yield
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=['Predicted Yield'],
        y=[prediction_data['yield'].iloc[0]],
        text=[f"{prediction_data['yield'].iloc[0]:.2f} tons/ha"],
        textposition='auto',
        marker_color='#1E88E5'
    ))
    
    # Add confidence interval
    confidence = prediction_data['confidence'].iloc[0] / 100
    lower_bound = prediction_data['yield'].iloc[0] * (1 - (1 - confidence))
    upper_bound = prediction_data['yield'].iloc[0] * (1 + (1 - confidence))
    
    fig.add_trace(go.Bar(
        x=['Lower Bound'],
        y=[lower_bound],
        text=[f"{lower_bound:.2f} tons/ha"],
        textposition='auto',
        marker_color='#FFC107'
    ))
    
    fig.add_trace(go.Bar(
        x=['Upper Bound'],
        y=[upper_bound],
        text=[f"{upper_bound:.2f} tons/ha"],
        textposition='auto',
        marker_color='#FFC107'
    ))
    
    # Update layout
    fig.update_layout(
        title='Predicted Yield with Confidence Interval',
        xaxis=dict(title=''),
        yaxis=dict(title='Yield (tons/hectare)'),
        showlegend=False,
        height=400,
        margin=dict(l=40, r=40, t=60, b=40)
    )
    
    return fig

def plot_geographic_data(location_data):
    """
    Create a geographic visualization for location data
    
    Args:
        location_data (pandas.DataFrame): Data containing location information
    
    Returns:
        plotly.graph_objects.Figure: Plotly figure object
    """
    # Sample locations for demo purposes
    # In a real app, this would use actual coordinates from the data
    indian_states = {
        'Punjab': [31.1471, 75.3412],
        'Haryana': [29.0588, 76.0856],
        'Uttar Pradesh': [26.8467, 80.9462],
        'Bihar': [25.0961, 85.3131],
        'West Bengal': [22.9868, 87.8550],
        'Maharashtra': [19.7515, 75.7139],
        'Gujarat': [22.2587, 71.1924],
        'Rajasthan': [27.0238, 74.2179],
        'Karnataka': [15.3173, 75.7139],
        'Tamil Nadu': [11.1271, 78.6569]
    }
    
    # If location is one of the known states, use those coordinates
    location = location_data['location'].iloc[0] if 'location' in location_data.columns else None
    
    # Default to a central point in India if location not found
    lat, lon = 20.5937, 78.9629
    
    # Check if location is in our known states
    if location in indian_states:
        lat, lon = indian_states[location]
    
    # Create data for the map
    map_data = pd.DataFrame({
        'location': [location if location else 'Unknown'],
        'lat': [lat],
        'lon': [lon],
        'crop_type': [location_data['crop_type'].iloc[0] if 'crop_type' in location_data.columns else 'Unknown'],
        'area_size': [location_data['area_size'].iloc[0] if 'area_size' in location_data.columns else 1.0]
    })
    
    # Create a scatter mapbox plot
    fig = px.scatter_mapbox(
        map_data,
        lat='lat',
        lon='lon',
        hover_name='location',
        hover_data=['crop_type', 'area_size'],
        color_discrete_sequence=['#1E88E5'],
        size='area_size',
        size_max=15,
        zoom=5,
        height=500
    )
    
    # Add additional points for nearby areas
    # This would be based on actual data in a real app
    nearby_locations = []
    
    # Simulate some nearby locations
    for state, coords in indian_states.items():
        if state != location:  # Skip the main location
            nearby_locations.append({
                'location': state,
                'lat': coords[0] + np.random.uniform(-0.5, 0.5),
                'lon': coords[1] + np.random.uniform(-0.5, 0.5),
                'crop_type': np.random.choice(['Rice', 'Wheat', 'Corn', 'Potato']),
                'area_size': np.random.uniform(0.5, 10.0)
            })
    
    # Add up to 5 random nearby locations
    if len(nearby_locations) > 5:
        nearby_locations = np.random.choice(nearby_locations, 5, replace=False)
    
    if nearby_locations:
        nearby_df = pd.DataFrame(nearby_locations)
        fig.add_trace(
            px.scatter_mapbox(
                nearby_df,
                lat='lat',
                lon='lon',
                hover_name='location',
                hover_data=['crop_type', 'area_size'],
                color_discrete_sequence=['#FFC107'],
                size='area_size',
                size_max=10
            ).data[0]
        )
    
    # Update map layout
    fig.update_layout(
        mapbox_style='open-street-map',
        margin=dict(l=0, r=0, t=0, b=0),
        legend=dict(
            title='Locations',
            orientation='h',
            yanchor='bottom',
            y=1.02,
            xanchor='right',
            x=1
        )
    )
    
    return fig

def create_folium_map(location_data):
    """
    Create an interactive folium map for location data
    
    Args:
        location_data (pandas.DataFrame): Data containing location information
    
    Returns:
        folium.Map: Folium map object
    """
    # Default to a central point in India
    center_lat, center_lon = 20.5937, 78.9629
    
    # Create a map
    m = folium.Map(location=[center_lat, center_lon], zoom_start=5)
    
    # Add markers for each location in the data
    if not location_data.empty and 'lat' in location_data.columns and 'lon' in location_data.columns:
        # Create a marker cluster
        marker_cluster = MarkerCluster().add_to(m)
        
        for idx, row in location_data.iterrows():
            popup_html = f"""
            <b>Location:</b> {row.get('location', 'Unknown')}<br>
            <b>Crop:</b> {row.get('crop_type', 'Unknown')}<br>
            <b>Area:</b> {row.get('area_size', 0):.2f} hectares<br>
            """
            
            if 'yield' in row:
                popup_html += f"<b>Predicted Yield:</b> {row['yield']:.2f} tons/hectare<br>"
            
            folium.Marker(
                location=[row['lat'], row['lon']],
                popup=folium.Popup(popup_html, max_width=300),
                tooltip=row.get('location', 'Location'),
                icon=folium.Icon(color='blue', icon='info-sign')
            ).add_to(marker_cluster)
    
    return m

def plot_historical_data(historical_data, crop_type):
    """
    Create a visualization of historical data
    
    Args:
        historical_data (pandas.DataFrame): Historical data
        crop_type (str): Type of crop
    
    Returns:
        plotly.graph_objects.Figure: Plotly figure object
    """
    # Safety checks for the data
    if historical_data is None:
        return None
        
    if not isinstance(historical_data, pd.DataFrame):
        try:
            historical_data = pd.DataFrame(historical_data)
        except:
            return None
    
    if hasattr(historical_data, 'empty') and historical_data.empty:
        return None
    
    # Ensure data has a date column
    if 'date' not in historical_data.columns:
        return None
    
    # Create a line chart with multiple traces
    fig = go.Figure()
    
    # Add temperature trace
    if 'temperature' in historical_data.columns:
        fig.add_trace(go.Scatter(
            x=historical_data['date'],
            y=historical_data['temperature'],
            mode='lines+markers',
            name='Temperature (°C)',
            line=dict(color='#FF5722', width=2)
        ))
    
    # Add rainfall trace
    if 'rainfall' in historical_data.columns:
        fig.add_trace(go.Scatter(
            x=historical_data['date'],
            y=historical_data['rainfall'],
            mode='lines+markers',
            name='Rainfall (mm)',
            line=dict(color='#2196F3', width=2),
            yaxis='y2'
        ))
    
    # Update layout
    fig.update_layout(
        title=f'Historical Weather Data for {crop_type}',
        xaxis=dict(title='Date'),
        yaxis=dict(
            title='Temperature (°C)',
            tickfont=dict(color='#FF5722')
        ),
        yaxis2=dict(
            title='Rainfall (mm)',
            tickfont=dict(color='#2196F3'),
            anchor='x',
            overlaying='y',
            side='right'
        ),
        legend=dict(
            orientation='h',
            yanchor='bottom',
            y=1.02,
            xanchor='right',
            x=1
        ),
        margin=dict(l=40, r=40, t=60, b=40),
        height=500
    )
    
    return fig

def create_crop_comparison_chart(prediction_data, crop_types):
    """
    Create a comparison chart for different crop types
    
    Args:
        prediction_data (dict): Prediction results for different crops
        crop_types (list): List of crop types to compare
    
    Returns:
        plotly.graph_objects.Figure: Plotly figure object
    """
    # Extract data for the chart
    crops = []
    yields = []
    confidences = []
    
    for crop in crop_types:
        if crop in prediction_data:
            crops.append(crop)
            yields.append(prediction_data[crop]['yield'])
            confidences.append(prediction_data[crop]['confidence'])
    
    # Create comparison data
    comparison_data = pd.DataFrame({
        'Crop': crops,
        'Yield (tons/ha)': yields,
        'Confidence (%)': confidences
    })
    
    # Create a bar chart
    fig = px.bar(
        comparison_data,
        x='Crop',
        y='Yield (tons/ha)',
        color='Yield (tons/ha)',
        text='Yield (tons/ha)',
        color_continuous_scale=px.colors.sequential.Viridis,
        title='Crop Yield Comparison'
    )
    
    # Add confidence as a secondary trace
    fig.add_trace(
        go.Scatter(
            x=comparison_data['Crop'],
            y=comparison_data['Confidence (%)'],
            mode='markers',
            marker=dict(
                size=15,
                symbol='circle',
                color='rgba(255, 255, 255, 0.8)',
                line=dict(
                    color='rgba(0, 0, 0, 0.8)',
                    width=2
                )
            ),
            name='Confidence (%)',
            yaxis='y2'
        )
    )
    
    # Update layout
    fig.update_layout(
        xaxis=dict(title='Crop Type'),
        yaxis=dict(title='Yield (tons/hectare)'),
        yaxis2=dict(
            title='Confidence (%)',
            tickfont=dict(color='gray'),
            anchor='x',
            overlaying='y',
            side='right',
            range=[0, 100]
        ),
        showlegend=True,
        margin=dict(l=40, r=40, t=60, b=40),
        height=500
    )
    
    # Update text positions
    fig.update_traces(
        texttemplate='%{y:.2f}',
        textposition='outside',
        selector=dict(type='bar')
    )
    
    return fig

def plot_time_series_forecast(historical_data, forecast_data, variable='yield'):
    """
    Create a time series forecast visualization
    
    Args:
        historical_data (pandas.DataFrame): Historical data
        forecast_data (pandas.DataFrame): Forecast data
        variable (str): Variable to plot
    
    Returns:
        plotly.graph_objects.Figure: Plotly figure object
    """
    if historical_data.empty or forecast_data.empty:
        return None
    
    # Ensure both dataframes have date columns
    if 'date' not in historical_data.columns or 'date' not in forecast_data.columns:
        return None
    
    # Ensure the variable exists in both dataframes
    if variable not in historical_data.columns or variable not in forecast_data.columns:
        return None
    
    # Create a line chart
    fig = go.Figure()
    
    # Add historical data trace
    fig.add_trace(go.Scatter(
        x=historical_data['date'],
        y=historical_data[variable],
        mode='lines+markers',
        name='Historical',
        line=dict(color='#1E88E5', width=2)
    ))
    
    # Add forecast data trace
    fig.add_trace(go.Scatter(
        x=forecast_data['date'],
        y=forecast_data[variable],
        mode='lines+markers',
        name='Forecast',
        line=dict(color='#FFC107', width=2, dash='dash')
    ))
    
    # Add confidence interval for forecast
    if 'upper_bound' in forecast_data.columns and 'lower_bound' in forecast_data.columns:
        fig.add_trace(go.Scatter(
            x=forecast_data['date'],
            y=forecast_data['upper_bound'],
            mode='lines',
            name='Upper Bound',
            line=dict(color='#FFC107', width=0),
            showlegend=False
        ))
        
        fig.add_trace(go.Scatter(
            x=forecast_data['date'],
            y=forecast_data['lower_bound'],
            mode='lines',
            name='Lower Bound',
            line=dict(color='#FFC107', width=0),
            fill='tonexty',
            fillcolor='rgba(255, 193, 7, 0.2)',
            showlegend=False
        ))
    
    # Update layout
    variable_title = variable.capitalize()
    fig.update_layout(
        title=f'{variable_title} Forecast',
        xaxis=dict(title='Date'),
        yaxis=dict(title=variable_title),
        legend=dict(
            orientation='h',
            yanchor='bottom',
            y=1.02,
            xanchor='right',
            x=1
        ),
        margin=dict(l=40, r=40, t=60, b=40),
        height=500
    )
    
    return fig
