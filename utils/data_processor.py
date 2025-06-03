import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.model_selection import train_test_split
from sklearn.impute import SimpleImputer

def preprocess_data(data):
    """
    Preprocess agricultural data for machine learning models
    
    Args:
        data (pandas.DataFrame): Input data
    
    Returns:
        pandas.DataFrame: Processed data ready for model training
    """
    # Make a copy to avoid modifying the original data
    df = data.copy()
    
    # Handle missing values
    numeric_features = df.select_dtypes(include=['int64', 'float64']).columns
    categorical_features = df.select_dtypes(include=['object']).columns
    
    # Impute missing values
    if len(numeric_features) > 0:
        numeric_imputer = SimpleImputer(strategy='median')
        df[numeric_features] = numeric_imputer.fit_transform(df[numeric_features])
    
    if len(categorical_features) > 0:
        categorical_imputer = SimpleImputer(strategy='most_frequent')
        df[categorical_features] = categorical_imputer.fit_transform(df[categorical_features])
    
    # Feature engineering
    # Add derived features that might be helpful for prediction
    
    # Season based on temperature
    if 'temperature' in df.columns:
        df['season'] = pd.cut(
            df['temperature'],
            bins=[0, 15, 25, 35, 100],
            labels=['cold', 'mild', 'warm', 'hot']
        )
    
    # Rainfall category
    if 'rainfall' in df.columns:
        df['rainfall_category'] = pd.cut(
            df['rainfall'],
            bins=[0, 500, 1000, 1500, 3000],
            labels=['low', 'medium', 'high', 'very_high']
        )
    
    # NPK ratio (nitrogen, phosphorus, potassium)
    if all(x in df.columns for x in ['nitrogen', 'phosphorus', 'potassium']):
        df['n_to_p_ratio'] = df['nitrogen'] / df['phosphorus'].replace(0, 0.001)
        df['n_to_k_ratio'] = df['nitrogen'] / df['potassium'].replace(0, 0.001)
        df['p_to_k_ratio'] = df['phosphorus'] / df['potassium'].replace(0, 0.001)
        df['npk_sum'] = df['nitrogen'] + df['phosphorus'] + df['potassium']
    
    # Encode categorical variables
    if len(categorical_features) > 0:
        for feature in categorical_features:
            if feature in df.columns:
                # One-hot encoding for categorical variables
                dummies = pd.get_dummies(df[feature], prefix=feature, drop_first=True)
                df = pd.concat([df, dummies], axis=1)
        
        # Drop original categorical columns
        df = df.drop(categorical_features, axis=1)
    
    # Scale numerical features
    if len(numeric_features) > 0:
        scaler = StandardScaler()
        # Don't scale the target variable if it's present
        features_to_scale = [f for f in numeric_features if f != 'yield']
        if features_to_scale:
            df[features_to_scale] = scaler.fit_transform(df[features_to_scale])
    
    return df

def prepare_training_data(data, target_col='yield', test_size=0.2, random_state=42):
    """
    Prepare data for model training by splitting into train and test sets
    
    Args:
        data (pandas.DataFrame): Preprocessed data
        target_col (str): Name of the target column
        test_size (float): Proportion of data to use for testing
        random_state (int): Random seed for reproducibility
    
    Returns:
        tuple: (X_train, X_test, y_train, y_test)
    """
    if target_col not in data.columns:
        raise ValueError(f"Target column '{target_col}' not found in data")
    
    # Split features and target
    X = data.drop(target_col, axis=1)
    y = data[target_col]
    
    # Split data into train and test sets
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=test_size, random_state=random_state)
    
    return X_train, X_test, y_train, y_test

def extract_features_for_prediction(input_data):
    """
    Extract relevant features from input data for prediction
    
    Args:
        input_data (pandas.DataFrame): Input data for prediction
    
    Returns:
        pandas.DataFrame: Processed features for prediction
    """
    # Make a copy to avoid modifying the original data
    df = input_data.copy()
    
    # Process categorical variables
    categorical_features = ['crop_type', 'soil_type', 'location']
    for feature in categorical_features:
        if feature in df.columns:
            # One-hot encoding for categorical variables
            dummies = pd.get_dummies(df[feature], prefix=feature, drop_first=True)
            df = pd.concat([df, dummies], axis=1)
    
    # Drop original categorical columns and non-predictive columns
    columns_to_drop = categorical_features + ['location']
    df = df.drop([col for col in columns_to_drop if col in df.columns], axis=1)
    
    # Calculate additional features if possible
    if all(x in df.columns for x in ['nitrogen', 'phosphorus', 'potassium']):
        df['n_to_p_ratio'] = df['nitrogen'] / df['phosphorus'].replace(0, 0.001)
        df['n_to_k_ratio'] = df['nitrogen'] / df['potassium'].replace(0, 0.001)
        df['p_to_k_ratio'] = df['phosphorus'] / df['potassium'].replace(0, 0.001)
        df['npk_sum'] = df['nitrogen'] + df['phosphorus'] + df['potassium']
    
    if 'temperature' in df.columns:
        df['temperature_squared'] = df['temperature'] ** 2
    
    if 'rainfall' in df.columns:
        df['rainfall_log'] = np.log1p(df['rainfall'])
    
    if 'area_size' in df.columns:
        df['area_size_log'] = np.log1p(df['area_size'])
    
    return df

def analyze_crop_suitability(location_data, crop_type):
    """
    Analyze the suitability of a crop for a given location
    
    Args:
        location_data (dict): Data about the location
        crop_type (str): Type of crop
    
    Returns:
        dict: Suitability analysis results
    """
    # In a real application, this would use more complex algorithms
    # For the MVP, we'll use a simple rule-based approach
    
    suitability_score = 0
    recommendations = []
    
    # Example logic (this would be more sophisticated in a real application)
    if crop_type == "Rice":
        if location_data.get('soil_type') in ['Clay', 'Loamy']:
            suitability_score += 30
        else:
            suitability_score += 10
            recommendations.append("Rice grows best in clay or loamy soils")
        
        if location_data.get('rainfall', 0) > 1000:
            suitability_score += 30
        else:
            suitability_score += 10
            recommendations.append("Rice requires high rainfall or good irrigation")
        
        if 25 <= location_data.get('temperature', 0) <= 35:
            suitability_score += 30
        else:
            suitability_score += 10
            recommendations.append("Rice grows best in temperatures between 25°C and 35°C")
            
    elif crop_type == "Wheat":
        if location_data.get('soil_type') in ['Loamy', 'Clay']:
            suitability_score += 30
        else:
            suitability_score += 10
            recommendations.append("Wheat grows best in loamy or clay soils")
        
        if 500 <= location_data.get('rainfall', 0) <= 1000:
            suitability_score += 30
        else:
            suitability_score += 10
            recommendations.append("Wheat requires moderate rainfall")
        
        if 15 <= location_data.get('temperature', 0) <= 25:
            suitability_score += 30
        else:
            suitability_score += 10
            recommendations.append("Wheat grows best in temperatures between 15°C and 25°C")
    
    # Add more crop types as needed
    
    # Calculate final suitability percentage (0-100)
    suitability_percentage = min(100, suitability_score)
    
    return {
        'suitability_score': suitability_percentage,
        'recommendations': recommendations
    }

def calculate_resource_requirements(crop_data, area_size):
    """
    Calculate resource requirements for a given crop and area
    
    Args:
        crop_data (dict): Data about the crop
        area_size (float): Size of the area in hectares
    
    Returns:
        dict: Resource requirements
    """
    # In a real application, this would be based on actual agronomic data
    # For the MVP, we'll use simplified calculations
    
    resources = {}
    
    # Basic resource requirements per hectare (simplified)
    base_requirements = {
        'Rice': {
            'water_liters_per_day': 55000,
            'fertilizer_kg': 350,
            'seeds_kg': 60,
            'labor_hours': 250
        },
        'Wheat': {
            'water_liters_per_day': 45000,
            'fertilizer_kg': 250,
            'seeds_kg': 120,
            'labor_hours': 200
        },
        'Corn': {
            'water_liters_per_day': 50000,
            'fertilizer_kg': 300,
            'seeds_kg': 25,
            'labor_hours': 220
        },
        'Potato': {
            'water_liters_per_day': 40000,
            'fertilizer_kg': 400,
            'seeds_kg': 2000,  # Seed potatoes
            'labor_hours': 300
        },
        'Tomato': {
            'water_liters_per_day': 45000,
            'fertilizer_kg': 350,
            'seeds_kg': 0.3,
            'labor_hours': 350
        },
        'Cotton': {
            'water_liters_per_day': 55000,
            'fertilizer_kg': 250,
            'seeds_kg': 15,
            'labor_hours': 280
        }
    }
    
    crop_type = crop_data.get('crop_type', 'Rice')
    if crop_type in base_requirements:
        req = base_requirements[crop_type]
        
        # Calculate total requirements based on area size
        resources = {
            'water_liters_per_day': int(req['water_liters_per_day'] * area_size),
            'fertilizer_kg': int(req['fertilizer_kg'] * area_size),
            'seeds_kg': round(req['seeds_kg'] * area_size, 1),
            'labor_hours': int(req['labor_hours'] * area_size)
        }
        
        # Additional calculations
        resources['water_liters_per_season'] = int(resources['water_liters_per_day'] * 90)  # Assuming 90 days avg
        resources['estimated_cost_usd'] = int((req['fertilizer_kg'] * 0.5 + req['seeds_kg'] * 2 + req['labor_hours'] * 3) * area_size)
    
    return resources
