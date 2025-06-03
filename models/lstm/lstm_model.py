"""
LSTM Model for Crop Yield Prediction

This module implements a Long Short-Term Memory (LSTM) neural network for time-series 
analysis of crop-related environmental data to predict yields.
"""

import os
import sys
import numpy as np
import tensorflow as tf
from tensorflow.keras.models import Sequential, Model, load_model
from tensorflow.keras.layers import LSTM, Dense, Dropout, BatchNormalization
from tensorflow.keras.layers import Input, concatenate
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint

import matplotlib.pyplot as plt
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
import joblib
from datetime import datetime, timedelta

class CropYieldLSTM:
    """
    LSTM Neural Network for crop yield prediction using time-series data
    """
    
    def __init__(self, model_path=None):
        """
        Initialize the LSTM model.
        
        Args:
            model_path (str, optional): Path to a saved model to load. If None, a new model is created.
        """
        self.model = None
        self.time_scaler = StandardScaler()
        self.static_scaler = StandardScaler()
        
        # Define input shapes
        self.time_steps = 30  # 30 days of historical data
        self.time_features = 5  # Temperature, rainfall, humidity, soil moisture, solar radiation
        self.static_features = 6  # Soil type, nutrient levels, etc.
        
        # Load or create model
        if model_path and os.path.exists(model_path):
            try:
                self.model = load_model(model_path)
                print(f"Loaded model from {model_path}")
                
                # Load saved scalers if available
                time_scaler_path = model_path.replace('.keras', '_time_scaler.pkl')
                static_scaler_path = model_path.replace('.keras', '_static_scaler.pkl')
                
                if os.path.exists(time_scaler_path):
                    self.time_scaler = joblib.load(time_scaler_path)
                
                if os.path.exists(static_scaler_path):
                    self.static_scaler = joblib.load(static_scaler_path)
            except Exception as e:
                print(f"Error loading model: {e}")
                self._build_model()
        else:
            self._build_model()
    
    def _build_model(self):
        """
        Build the LSTM model architecture
        """
        # Time series input branch
        time_input = Input(shape=(self.time_steps, self.time_features), name='time_input')
        
        # LSTM layers for time series
        x = LSTM(64, return_sequences=True)(time_input)
        x = BatchNormalization()(x)
        x = LSTM(32)(x)
        x = BatchNormalization()(x)
        time_features = Dense(32, activation='relu')(x)
        
        # Static input branch
        static_input = Input(shape=(self.static_features,), name='static_input')
        y = Dense(32, activation='relu')(static_input)
        y = Dense(16, activation='relu')(y)
        static_features = Dropout(0.2)(y)
        
        # Combine branches
        combined = concatenate([time_features, static_features])
        
        # Output layers
        z = Dense(32, activation='relu')(combined)
        z = Dropout(0.2)(z)
        z = Dense(16, activation='relu')(z)
        output = Dense(1, activation='linear', name='output')(z)
        
        # Create model
        self.model = Model(inputs=[time_input, static_input], outputs=output)
        
        # Compile model
        self.model.compile(
            optimizer=Adam(learning_rate=0.001),
            loss='mean_squared_error',
            metrics=['mae']
        )
        
        print("Created new LSTM model for crop yield prediction")
    
    def train(self, time_data, static_data, yields, test_size=0.2, epochs=100, batch_size=32, model_save_path=None):
        """
        Train the LSTM model on crop yield data.
        
        Args:
            time_data (numpy.ndarray): Time-series data of shape (n_samples, time_steps, features)
            static_data (numpy.ndarray): Static data of shape (n_samples, features)
            yields (numpy.ndarray): Target yield values of shape (n_samples,)
            test_size (float): Proportion of data to use for validation (0-1)
            epochs (int): Number of training epochs
            batch_size (int): Batch size for training
            model_save_path (str, optional): Path to save the model
            
        Returns:
            dict: Training history
        """
        # Scale data
        time_data_scaled = self._scale_time_data(time_data, fit=True)
        static_data_scaled = self.static_scaler.fit_transform(static_data)
        
        # Split data
        X_time_train, X_time_test, X_static_train, X_static_test, y_train, y_test = train_test_split(
            time_data_scaled, static_data_scaled, yields, test_size=test_size, random_state=42
        )
        
        # Create callbacks
        callbacks = [
            EarlyStopping(patience=15, restore_best_weights=True),
        ]
        
        if model_save_path:
            callbacks.append(ModelCheckpoint(model_save_path, save_best_only=True))
        
        # Train model
        history = self.model.fit(
            [X_time_train, X_static_train],
            y_train,
            epochs=epochs,
            batch_size=batch_size,
            validation_data=([X_time_test, X_static_test], y_test),
            callbacks=callbacks,
            verbose=1
        )
        
        # Save scalers if model is saved
        if model_save_path:
            time_scaler_path = model_save_path.replace('.keras', '_time_scaler.pkl')
            static_scaler_path = model_save_path.replace('.keras', '_static_scaler.pkl')
            
            joblib.dump(self.time_scaler, time_scaler_path)
            joblib.dump(self.static_scaler, static_scaler_path)
        
        return history.history
    
    def predict(self, time_data, static_data):
        """
        Make yield predictions using the trained model.
        
        Args:
            time_data (numpy.ndarray): Time-series data
            static_data (numpy.ndarray or pandas.DataFrame): Static data
            
        Returns:
            numpy.ndarray: Predicted yield values
        """
        # Convert to numpy if DataFrame
        if isinstance(static_data, pd.DataFrame):
            static_data = static_data.values
        
        # Scale data
        time_data_scaled = self._scale_time_data(time_data, fit=False)
        
        try:
            static_data_scaled = self.static_scaler.transform(static_data)
        except:
            # If scaler is not fitted, use standardization
            static_means = np.mean(static_data, axis=0)
            static_stds = np.std(static_data, axis=0)
            static_stds[static_stds == 0] = 1  # Avoid division by zero
            static_data_scaled = (static_data - static_means) / static_stds
        
        # Make predictions
        predictions = self.model.predict([time_data_scaled, static_data_scaled])
        
        # Ensure predictions are positive
        predictions = np.maximum(predictions, 0)
        
        return predictions
    
    def _scale_time_data(self, time_data, fit=False):
        """
        Scale time-series data.
        
        Args:
            time_data (numpy.ndarray): Time-series data of shape (n_samples, time_steps, features)
            fit (bool): Whether to fit the scaler on this data
            
        Returns:
            numpy.ndarray: Scaled time-series data
        """
        n_samples, time_steps, n_features = time_data.shape
        
        # Reshape to 2D for scaling
        time_data_2d = time_data.reshape(n_samples * time_steps, n_features)
        
        # Scale data
        if fit:
            time_data_2d_scaled = self.time_scaler.fit_transform(time_data_2d)
        else:
            try:
                time_data_2d_scaled = self.time_scaler.transform(time_data_2d)
            except:
                # If scaler is not fitted, use standardization
                time_means = np.mean(time_data_2d, axis=0)
                time_stds = np.std(time_data_2d, axis=0)
                time_stds[time_stds == 0] = 1  # Avoid division by zero
                time_data_2d_scaled = (time_data_2d - time_means) / time_stds
        
        # Reshape back to 3D
        time_data_scaled = time_data_2d_scaled.reshape(n_samples, time_steps, n_features)
        
        return time_data_scaled
    
    def evaluate(self, time_data, static_data, yields):
        """
        Evaluate the model on test data.
        
        Args:
            time_data (numpy.ndarray): Time-series data
            static_data (numpy.ndarray): Static data
            yields (numpy.ndarray): Target yield values
            
        Returns:
            dict: Evaluation metrics
        """
        # Scale data
        time_data_scaled = self._scale_time_data(time_data, fit=False)
        static_data_scaled = self.static_scaler.transform(static_data)
        
        # Evaluate model
        loss, mae = self.model.evaluate([time_data_scaled, static_data_scaled], yields, verbose=0)
        
        # Make predictions
        predictions = self.model.predict([time_data_scaled, static_data_scaled])
        
        # Calculate additional metrics
        mse = np.mean((predictions.flatten() - yields) ** 2)
        rmse = np.sqrt(mse)
        r2 = 1 - (np.sum((yields - predictions.flatten()) ** 2) / np.sum((yields - np.mean(yields)) ** 2))
        
        return {
            'loss': loss,
            'mae': mae,
            'mse': mse,
            'rmse': rmse,
            'r2': r2
        }

def prepare_static_data(input_data):
    """
    Extract static features from input data for LSTM model.
    
    Args:
        input_data (pandas.DataFrame): Input data
    
    Returns:
        numpy.ndarray: Static features
    """
    # Define feature columns
    feature_cols = [
        'nitrogen', 'phosphorus', 'potassium', 'area_size'
    ]
    
    # Create basic numeric features array
    static_data = np.zeros((len(input_data), 6))
    
    # Fill in known features
    for i, col in enumerate(feature_cols):
        if col in input_data.columns:
            static_data[:, i] = input_data[col].values
    
    # Encode soil type as one-hot (2 columns)
    if 'soil_type' in input_data.columns:
        soil_types = ['Clay', 'Silt', 'Sandy', 'Peaty', 'Chalky', 'Loamy']
        soil_type = input_data['soil_type'].iloc[0]
        if soil_type in soil_types:
            soil_idx = soil_types.index(soil_type)
            # Use two dimensions to encode soil type (enough for 6 types)
            static_data[:, 4] = soil_idx // 3  # 0 or 1
            static_data[:, 5] = soil_idx % 3   # 0, 1, or 2
    
    return static_data

def create_dummy_time_series(input_data):
    """
    Create simulated time-series data for LSTM model based on input features.
    
    This function creates realistic-looking time-series patterns that would
    resemble actual historical weather and growth data.
    
    Args:
        input_data (pandas.DataFrame): Input features for prediction
    
    Returns:
        tuple: (time_series_data, dates)
            - time_series_data (numpy.ndarray): Time-series data of shape (n_samples, time_steps, features)
            - dates (list): List of dates for each time step
    """
    n_samples = len(input_data)
    time_steps = 30  # 30 days
    features = 5  # Temperature, rainfall, humidity, soil moisture, solar radiation
    
    # Create empty arrays
    time_series = np.zeros((n_samples, time_steps, features))
    
    # Generate dates (past 30 days)
    end_date = datetime.now()
    start_date = end_date - timedelta(days=time_steps)
    dates = [start_date + timedelta(days=i) for i in range(time_steps)]
    
    for i in range(n_samples):
        # Get relevant features for this sample
        target_temp = input_data['temperature'].iloc[i] if 'temperature' in input_data.columns else 25
        target_rainfall = input_data['rainfall'].iloc[i] if 'rainfall' in input_data.columns else 1000
        
        # Normalize rainfall to daily values
        daily_rainfall = target_rainfall / 365
        
        # Generate time-series data with seasonal patterns and trends
        for t in range(time_steps):
            date = dates[t]
            
            # Day of year for seasonal patterns (0-1)
            day_of_year = date.timetuple().tm_yday / 365.0
            
            # Temperature with seasonal variations and slight daily variations
            # Target temperature is the seasonal average
            seasonal_factor = np.sin(2 * np.pi * day_of_year - np.pi/2) * 0.2 + 0.8
            daily_variation = np.sin(t / 3) * 3  # Daily temperature variations
            temperature = target_temp * seasonal_factor + daily_variation
            time_series[i, t, 0] = temperature
            
            # Rainfall with occasional rain events
            # More likely during certain parts of the year
            rain_probability = 0.3 + 0.2 * np.sin(2 * np.pi * day_of_year)
            rain_event = np.random.random() < rain_probability
            if rain_event:
                rain_amount = np.random.exponential(scale=daily_rainfall * 3)
            else:
                rain_amount = 0
            time_series[i, t, 1] = rain_amount
            
            # Humidity related to temperature and rainfall
            humidity = 50 + (30 - temperature * 0.5) + (rain_amount * 10)
            humidity = np.clip(humidity, 30, 95)  # Realistic range
            time_series[i, t, 2] = humidity
            
            # Soil moisture (affected by rainfall events and decreases over time)
            if t == 0:
                prev_moisture = 50
            else:
                prev_moisture = time_series[i, t-1, 3]
            
            # Soil moisture dynamics
            moisture_loss = prev_moisture * 0.05  # Evaporation
            moisture_gain = rain_amount * 5  # Infiltration
            soil_moisture = prev_moisture - moisture_loss + moisture_gain
            soil_moisture = np.clip(soil_moisture, 10, 100)  # Realistic range
            time_series[i, t, 3] = soil_moisture
            
            # Solar radiation (inversely related to rainfall and humidity)
            solar_base = 1000 * (1 - 0.2 * np.sin(2 * np.pi * day_of_year - np.pi/2))  # Seasonal pattern
            cloud_factor = 1.0 - (0.7 if rain_event else 0) - (humidity / 200)
            solar_radiation = solar_base * max(0.1, cloud_factor)
            time_series[i, t, 4] = solar_radiation
    
    return time_series, dates