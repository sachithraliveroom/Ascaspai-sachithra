import pandas as pd
import numpy as np
import os
import requests
import json
from datetime import datetime, timedelta

def load_sample_data():
    """
    Load sample agricultural data for demonstration purposes
    """
    # Generate sample data for crop yields
    np.random.seed(42)  # For reproducibility
    
    # Creating a sample dataset
    num_samples = 50
    
    crops = ['Rice', 'Wheat', 'Corn', 'Potato', 'Tomato', 'Cotton']
    soil_types = ['Clay', 'Silt', 'Sandy', 'Peaty', 'Chalky', 'Loamy']
    locations = ['Western', 'Central', 'Southern', 'Northern', 'Eastern', 'North-Western', 'North-Central', 'Uva', 'Sabaragamuwa']
    
    data = {
        'crop_type': np.random.choice(crops, num_samples),
        'soil_type': np.random.choice(soil_types, num_samples),
        'area_size': np.round(np.random.uniform(0.5, 20, num_samples), 2),
        'nitrogen': np.random.randint(50, 150, num_samples),
        'phosphorus': np.random.randint(25, 100, num_samples),
        'potassium': np.random.randint(25, 100, num_samples),
        'temperature': np.round(np.random.uniform(15, 35, num_samples), 1),
        'rainfall': np.random.randint(500, 2000, num_samples),
        'irrigation': np.random.choice(['Yes', 'No'], num_samples),
        'location': np.random.choice(locations, num_samples),
        'yield': np.round(np.random.uniform(1, 40, num_samples), 2)
    }
    
    # Create pandas DataFrame
    df = pd.DataFrame(data)
    
    # Add some correlated data to make it more realistic
    # Higher nitrogen generally means higher yield
    df['yield'] = df['yield'] * (1 + 0.2 * df['nitrogen'] / 100)
    
    # Higher rainfall generally means higher yield up to a point
    df['yield'] = df['yield'] * (1 + 0.1 * np.clip(df['rainfall'] / 1000, 0, 1))
    
    # Different crops have different expected yields
    crop_multipliers = {
        'Rice': 1.0,
        'Wheat': 0.8,
        'Corn': 1.2,
        'Potato': 3.0,
        'Tomato': 2.5,
        'Cotton': 0.7
    }
    
    for crop, multiplier in crop_multipliers.items():
        df.loc[df['crop_type'] == crop, 'yield'] = df.loc[df['crop_type'] == crop, 'yield'] * multiplier
    
    # Round the yield to make it look more realistic
    df['yield'] = np.round(df['yield'], 2)
    
    return df

def load_crop_data():
    """
    Load information about different crop types
    """
    try:
        with open('data/crops.json', 'r') as f:
            crops_data = json.load(f)
        return crops_data
    except (FileNotFoundError, json.JSONDecodeError):
        # Fallback data if file is not found or invalid
        return {
            "Rice": {
                "optimal_temperature": [21, 37],
                "water_requirement": "High",
                "growth_period_days": [100, 150],
                "soil_preference": ["Clay", "Loamy"]
            },
            "Wheat": {
                "optimal_temperature": [15, 24],
                "water_requirement": "Medium",
                "growth_period_days": [110, 130],
                "soil_preference": ["Loamy", "Clay"]
            },
            "Corn": {
                "optimal_temperature": [18, 32],
                "water_requirement": "Medium",
                "growth_period_days": [90, 120],
                "soil_preference": ["Loamy", "Sandy Loam"]
            },
            "Potato": {
                "optimal_temperature": [15, 20],
                "water_requirement": "Medium",
                "growth_period_days": [70, 120],
                "soil_preference": ["Loamy", "Sandy"]
            },
            "Tomato": {
                "optimal_temperature": [20, 30],
                "water_requirement": "Medium",
                "growth_period_days": [90, 150],
                "soil_preference": ["Loamy", "Sandy Loam"]
            },
            "Cotton": {
                "optimal_temperature": [25, 35],
                "water_requirement": "Medium",
                "growth_period_days": [150, 180],
                "soil_preference": ["Loamy", "Sandy"]
            }
        }

def load_soil_types():
    """
    Load information about different soil types
    """
    try:
        with open('data/soil_types.json', 'r') as f:
            soil_data = json.load(f)
        return soil_data
    except (FileNotFoundError, json.JSONDecodeError):
        # Fallback data if file is not found or invalid
        return {
            "Clay": {
                "water_retention": "High",
                "nutrient_retention": "High",
                "drainage": "Poor",
                "suitable_crops": ["Rice", "Wheat", "Cotton"]
            },
            "Silt": {
                "water_retention": "Medium",
                "nutrient_retention": "Medium",
                "drainage": "Medium",
                "suitable_crops": ["Vegetables", "Fruit trees", "Rice"]
            },
            "Sandy": {
                "water_retention": "Low",
                "nutrient_retention": "Low",
                "drainage": "Excellent",
                "suitable_crops": ["Potato", "Carrot", "Radish"]
            },
            "Peaty": {
                "water_retention": "High",
                "nutrient_retention": "Low",
                "drainage": "Poor",
                "suitable_crops": ["Vegetables", "Fruit trees", "Root crops"]
            },
            "Chalky": {
                "water_retention": "Low",
                "nutrient_retention": "Low",
                "drainage": "Good",
                "suitable_crops": ["Wheat", "Barley", "Some vegetables"]
            },
            "Loamy": {
                "water_retention": "Medium",
                "nutrient_retention": "High",
                "drainage": "Good",
                "suitable_crops": ["Most crops"]
            }
        }

def get_weather_data(location):
    """
    Fetch weather data for a given location from OpenWeatherMap API
    
    Args:
        location (str): Location name or coordinates
    
    Returns:
        dict: Weather data including temperature, humidity, rainfall, etc.
    """
    import os
    
    # Get API key from environment
    api_key = os.environ.get('OPENWEATHER_API_KEY')
    
    if not api_key:
        print("OpenWeatherMap API key not found. Using fallback data.")
        return get_fallback_weather_data(location)
    
    try:
        # Get the locations list
        locations_data = get_default_locations()
        
        # Handle dictionary vs list format
        if isinstance(locations_data, dict):
            # Convert dictionary to list format
            locations = []
            for region, coords in locations_data.items():
                locations.append({
                    "name": region,
                    "latitude": coords.get("lat"),
                    "longitude": coords.get("lon"),
                    "region": region
                })
        else:
            locations = locations_data
        
        # Find the selected location in our list
        location_data = None
        for loc in locations:
            if loc["name"] == location:
                location_data = loc
                break
        
        # If location is not found, use the region name instead
        if not location_data:
            for loc in locations:
                if loc.get("region") == location:
                    location_data = loc
                    break
        
        # If still not found, default to center of Sri Lanka
        if location_data:
            lat = location_data["latitude"]
            lon = location_data["longitude"]
        else:
            # Default to center of Sri Lanka if location not found
            lat = 7.8731
            lon = 80.7718
        
        # Build API URLs
        current_url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={api_key}&units=metric"
        forecast_url = f"https://api.openweathermap.org/data/2.5/forecast?lat={lat}&lon={lon}&appid={api_key}&units=metric"
        
        # Fetch current weather data
        import requests
        current_response = requests.get(current_url)
        current_data = current_response.json()
        
        if current_response.status_code != 200:
            print(f"Error fetching weather data: {current_data.get('message', 'Unknown error')}")
            return get_fallback_weather_data(location)
        
        # Fetch forecast data
        forecast_response = requests.get(forecast_url)
        forecast_data = forecast_response.json()
        
        if forecast_response.status_code != 200:
            print(f"Error fetching forecast data: {forecast_data.get('message', 'Unknown error')}")
            return get_fallback_weather_data(location)
        
        # Extract current weather data
        temperature = current_data["main"]["temp"]
        humidity = current_data["main"]["humidity"]
        wind_speed = current_data["wind"]["speed"]
        
        # Extract weather description
        description = "Unknown"
        if "weather" in current_data and len(current_data["weather"]) > 0:
            description = current_data["weather"][0].get("description", "Unknown").capitalize()
        
        # Extract rain data if available (last 3h)
        try:
            rainfall = current_data.get("rain", {}).get("3h", 0)
        except (KeyError, AttributeError):
            rainfall = 0
        
        # Extract and process forecast data (next 5 days)
        forecast = []
        forecast_by_day = {}
        
        for item in forecast_data["list"]:
            date = item["dt_txt"].split()[0]
            if len(forecast_by_day) < 5 and date not in forecast_by_day:
                forecast_by_day[date] = {
                    'date': date,
                    'temperature': item["main"]["temp"],
                    'humidity': item["main"]["humidity"],
                    'rainfall': item.get("rain", {}).get("3h", 0)
                }
        
        # Convert to list
        forecast = list(forecast_by_day.values())
        
        # Get city name from API response
        city_name = current_data["name"]
        
        # Create weather data dictionary
        weather_data = {
            'location': location,
            'city': city_name,
            'date': datetime.now().strftime('%Y-%m-%d'),
            'temperature': round(temperature, 1),
            'humidity': humidity,
            'rainfall': round(rainfall, 1),
            'wind_speed': round(wind_speed, 1),
            'description': description,
            'forecast': forecast,
            'data_source': 'OpenWeatherMap API'
        }
        
        return weather_data
    
    except Exception as e:
        print(f"Error fetching weather data: {str(e)}")
        return get_fallback_weather_data(location)


def get_fallback_weather_data(location):
    """
    Generate fallback weather data when API is unavailable
    
    Args:
        location (str): Location name
        
    Returns:
        dict: Simulated weather data
    """
    try:
        # Generate realistic weather data
        current_month = datetime.now().month
        
        # Seasonal variations for Sri Lanka (tropical climate)
        if current_month in [12, 1, 2]:  # Northeast monsoon
            temp_base = 27
            humidity_base = 75
            rainfall_base = 180
        elif current_month in [3, 4]:  # Inter-monsoon
            temp_base = 29
            humidity_base = 70
            rainfall_base = 120
        elif current_month in [5, 6, 7, 8, 9]:  # Southwest monsoon
            temp_base = 28
            humidity_base = 80
            rainfall_base = 200
        else:  # Inter-monsoon
            temp_base = 27
            humidity_base = 75
            rainfall_base = 150
        
        # Add some randomness
        temperature = round(temp_base + np.random.uniform(-2, 2, 1)[0], 1)
        humidity = round(humidity_base + np.random.uniform(-5, 5, 1)[0])
        rainfall = round(rainfall_base + np.random.uniform(-30, 30, 1)[0])
        
        # Ensure valid ranges
        humidity = max(0, min(100, humidity))
        rainfall = max(0, rainfall)
        
        # Forecast for next 5 days
        forecast = []
        for i in range(1, 6):
            day_temp = round(temperature + np.random.uniform(-1, 1, 1)[0], 1)
            day_humidity = round(humidity + np.random.uniform(-3, 3, 1)[0])
            day_rainfall = round(max(0, rainfall + np.random.uniform(-20, 20, 1)[0]))
            
            forecast.append({
                'date': (datetime.now() + timedelta(days=i)).strftime('%Y-%m-%d'),
                'temperature': day_temp,
                'humidity': day_humidity,
                'rainfall': day_rainfall
            })
        
        # Choose a weather description based on conditions
        if rainfall > 100:
            description = "Heavy rain"
        elif rainfall > 50:
            description = "Moderate rain"
        elif rainfall > 10:
            description = "Light rain"
        elif temperature > 32:
            description = "Hot and sunny"
        elif temperature > 28:
            description = "Warm and partly cloudy"
        else:
            description = "Partly cloudy"
            
        weather_data = {
            'location': location,
            'date': datetime.now().strftime('%Y-%m-%d'),
            'temperature': temperature,
            'humidity': humidity,
            'rainfall': rainfall,
            'wind_speed': round(np.random.uniform(2, 15, 1)[0], 1),
            'description': description,
            'forecast': forecast,
            'data_source': 'Fallback Data (API Unavailable)'
        }
        
        return weather_data
    
    except Exception as e:
        print(f"Error generating fallback weather data: {str(e)}")
        return None

def get_default_locations():
    """
    Load default locations for geographic visualization
    """
    try:
        with open('data/default_locations.json', 'r') as f:
            locations = json.load(f)
        return locations
    except (FileNotFoundError, json.JSONDecodeError):
        # Fallback data if file is not found or invalid
        # Convert to list format for easier UI display
        locations = [
            {"name": "Colombo (Western)", "latitude": 6.9271, "longitude": 79.8612, "region": "Western"},
            {"name": "Kandy (Central)", "latitude": 7.2906, "longitude": 80.6337, "region": "Central"},
            {"name": "Galle (Southern)", "latitude": 6.0535, "longitude": 80.2210, "region": "Southern"},
            {"name": "Jaffna (Northern)", "latitude": 9.6615, "longitude": 80.0255, "region": "Northern"},
            {"name": "Batticaloa (Eastern)", "latitude": 7.7941, "longitude": 81.5390, "region": "Eastern"},
            {"name": "Kurunegala (North-Western)", "latitude": 7.7616, "longitude": 80.0911, "region": "North-Western"},
            {"name": "Anuradhapura (North-Central)", "latitude": 8.3553, "longitude": 80.4964, "region": "North-Central"},
            {"name": "Badulla (Uva)", "latitude": 6.9934, "longitude": 81.0550, "region": "Uva"},
            {"name": "Ratnapura (Sabaragamuwa)", "latitude": 6.7056, "longitude": 80.3847, "region": "Sabaragamuwa"},
            {"name": "Nuwara Eliya Valley", "latitude": 6.9497, "longitude": 80.7891, "region": "Central"},
            {"name": "Matara Farm", "latitude": 5.9549, "longitude": 80.5550, "region": "Southern"},
            {"name": "Colombo Farm", "latitude": 6.9157, "longitude": 79.8636, "region": "Western"}
        ]
        return locations

def get_historical_data(location, crop_type, start_date, end_date):
    """
    Get historical agricultural data for a specific location and crop
    
    Args:
        location (str): Location name
        crop_type (str): Type of crop
        start_date (str): Start date in YYYY-MM-DD format
        end_date (str): End date in YYYY-MM-DD format
    
    Returns:
        pandas.DataFrame: Historical data
    """
    # In a real app, this would query a database
    # For the MVP, we'll generate sample data
    
    try:
        start = datetime.strptime(start_date, '%Y-%m-%d')
        end = datetime.strptime(end_date, '%Y-%m-%d')
        
        # Calculate number of days
        days = (end - start).days + 1
        if days <= 0:
            return pd.DataFrame()
        
        # Generate dates
        dates = [start + timedelta(days=i) for i in range(days)]
        
        # Base values depending on crop type
        if crop_type == "Rice":
            temp_base = 28
            rainfall_base = 80
            yield_base = 4.5
        elif crop_type == "Wheat":
            temp_base = 20
            rainfall_base = 40
            yield_base = 3.2
        elif crop_type == "Corn":
            temp_base = 25
            rainfall_base = 60
            yield_base = 8.7
        elif crop_type == "Potato":
            temp_base = 18
            rainfall_base = 45
            yield_base = 25.3
        elif crop_type == "Tomato":
            temp_base = 24
            rainfall_base = 55
            yield_base = 32.1
        else:  # Default/Cotton
            temp_base = 26
            rainfall_base = 50
            yield_base = 2.8
        
        # Generate data
        data = {
            'date': dates,
            'temperature': [round(temp_base + np.random.uniform(-5, 5), 1) for _ in range(days)],
            'rainfall': [max(0, round(rainfall_base + np.random.uniform(-20, 30))) for _ in range(days)],
            'humidity': [round(60 + np.random.uniform(-10, 20)) for _ in range(days)]
        }
        
        # Add monthly yield data if period is longer than 30 days
        if days > 30:
            # Group by month
            months = set([date.strftime('%Y-%m') for date in dates])
            monthly_data = []
            
            for month in sorted(months):
                monthly_data.append({
                    'month': month,
                    'yield': round(yield_base + np.random.uniform(-0.5, 0.8), 2)
                })
            
            monthly_df = pd.DataFrame(monthly_data)
            
            return pd.DataFrame(data), monthly_df
        
        return pd.DataFrame(data)
    
    except Exception as e:
        print(f"Error generating historical data: {str(e)}")
        return pd.DataFrame()
