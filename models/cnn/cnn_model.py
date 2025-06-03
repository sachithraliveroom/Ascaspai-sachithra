"""
CNN Model for Crop Yield Prediction

This module implements a Convolutional Neural Network for spatial analysis 
of crop-related environmental data to predict yields.
"""

import os
import sys
import numpy as np
import tensorflow as tf
from tensorflow.keras.models import Sequential, Model, load_model
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense, Dropout
from tensorflow.keras.layers import Input, concatenate
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint

import matplotlib.pyplot as plt
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
import joblib

class CropYieldCNN:
    """
    Convolutional Neural Network for crop yield prediction using spatial data
    """
    
    def __init__(self, model_path=None):
        """
        Initialize the CNN model.
        
        Args:
            model_path (str, optional): Path to a saved model to load. If None, a new model is created.
        """
        self.model = None
        self.env_scaler = StandardScaler()
        
        # Define input shapes
        self.spatial_shape = (32, 32, 4)  # 32x32 pixel images with 4 channels
        self.env_shape = 8  # 8 environmental features
        
        # Load or create model
        if model_path and os.path.exists(model_path):
            try:
                self.model = load_model(model_path)
                print(f"Loaded model from {model_path}")
                
                # Load saved scaler if available
                scaler_path = model_path.replace('.keras', '_scaler.pkl')
                if os.path.exists(scaler_path):
                    self.env_scaler = joblib.load(scaler_path)
            except Exception as e:
                print(f"Error loading model: {e}")
                self._build_model()
        else:
            self._build_model()
    
    def _build_model(self):
        """
        Build the CNN model architecture
        """
        # Input layers
        spatial_input = Input(shape=self.spatial_shape, name='spatial_input')
        env_input = Input(shape=(self.env_shape,), name='env_input')
        
        # Spatial processing branch (CNN)
        x = Conv2D(32, (3, 3), activation='relu')(spatial_input)
        x = MaxPooling2D((2, 2))(x)
        x = Conv2D(64, (3, 3), activation='relu')(x)
        x = MaxPooling2D((2, 2))(x)
        x = Conv2D(128, (3, 3), activation='relu')(x)
        x = MaxPooling2D((2, 2))(x)
        x = Flatten()(x)
        x = Dense(128, activation='relu')(x)
        spatial_features = Dropout(0.3)(x)
        
        # Environmental data branch (Dense)
        y = Dense(64, activation='relu')(env_input)
        y = Dense(32, activation='relu')(y)
        env_features = Dropout(0.2)(y)
        
        # Combine branches
        combined = concatenate([spatial_features, env_features])
        
        # Output layers
        z = Dense(64, activation='relu')(combined)
        z = Dense(32, activation='relu')(z)
        output = Dense(1, activation='linear', name='output')(z)
        
        # Create model
        self.model = Model(inputs=[spatial_input, env_input], outputs=output)
        
        # Compile model
        self.model.compile(
            optimizer=Adam(learning_rate=0.001),
            loss='mean_squared_error',
            metrics=['mae']
        )
        
        print("Created new CNN model for crop yield prediction")
    
    def train(self, spatial_data, env_data, yields, test_size=0.2, epochs=50, batch_size=32, model_save_path=None):
        """
        Train the CNN model on crop yield data.
        
        Args:
            spatial_data (numpy.ndarray): Spatial data of shape (n_samples, height, width, channels)
            env_data (numpy.ndarray): Environmental data of shape (n_samples, n_features)
            yields (numpy.ndarray): Target yield values of shape (n_samples,)
            test_size (float): Proportion of data to use for validation (0-1)
            epochs (int): Number of training epochs
            batch_size (int): Batch size for training
            model_save_path (str, optional): Path to save the model
            
        Returns:
            dict: Training history
        """
        # Scale environmental data
        env_data_scaled = self.env_scaler.fit_transform(env_data)
        
        # Split data
        X_spatial_train, X_spatial_test, X_env_train, X_env_test, y_train, y_test = train_test_split(
            spatial_data, env_data_scaled, yields, test_size=test_size, random_state=42
        )
        
        # Create callbacks
        callbacks = [
            EarlyStopping(patience=10, restore_best_weights=True),
        ]
        
        if model_save_path:
            callbacks.append(ModelCheckpoint(model_save_path, save_best_only=True))
        
        # Train model
        history = self.model.fit(
            [X_spatial_train, X_env_train],
            y_train,
            epochs=epochs,
            batch_size=batch_size,
            validation_data=([X_spatial_test, X_env_test], y_test),
            callbacks=callbacks,
            verbose=1
        )
        
        # Save scaler if model is saved
        if model_save_path:
            scaler_path = model_save_path.replace('.keras', '_scaler.pkl')
            joblib.dump(self.env_scaler, scaler_path)
        
        return history.history
    
    def predict(self, env_data, spatial_data=None):
        """
        Make yield predictions using the trained model.
        
        Args:
            env_data (numpy.ndarray or pandas.DataFrame): Environmental data
            spatial_data (numpy.ndarray, optional): Spatial data. If None, dummy data is created.
            
        Returns:
            numpy.ndarray: Predicted yield values
        """
        # Convert to numpy if DataFrame
        if isinstance(env_data, pd.DataFrame):
            env_data = env_data.values
        
        # Generate spatial data if not provided
        if spatial_data is None:
            spatial_data = self._generate_dummy_spatial_data(env_data.shape[0])
        
        # Scale environmental data
        try:
            env_data_scaled = self.env_scaler.transform(env_data)
        except:
            # If scaler is not fitted, use standardization
            env_means = np.mean(env_data, axis=0)
            env_stds = np.std(env_data, axis=0)
            env_stds[env_stds == 0] = 1  # Avoid division by zero
            env_data_scaled = (env_data - env_means) / env_stds
        
        # Make predictions
        predictions = self.model.predict([spatial_data, env_data_scaled])
        
        # Ensure predictions are positive
        predictions = np.maximum(predictions, 0)
        
        return predictions
    
    def _generate_dummy_spatial_data(self, n_samples):
        """
        Generate dummy spatial data for testing.
        
        Args:
            n_samples (int): Number of samples to generate
            
        Returns:
            numpy.ndarray: Dummy spatial data
        """
        return np.random.normal(0, 1, (n_samples, *self.spatial_shape))
    
    def evaluate(self, spatial_data, env_data, yields):
        """
        Evaluate the model on test data.
        
        Args:
            spatial_data (numpy.ndarray): Spatial data
            env_data (numpy.ndarray): Environmental data
            yields (numpy.ndarray): Target yield values
            
        Returns:
            dict: Evaluation metrics
        """
        # Scale environmental data
        env_data_scaled = self.env_scaler.transform(env_data)
        
        # Evaluate model
        loss, mae = self.model.evaluate([spatial_data, env_data_scaled], yields, verbose=0)
        
        # Make predictions
        predictions = self.model.predict([spatial_data, env_data_scaled])
        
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

def prepare_environmental_data(input_data):
    """
    Extract environmental features from input data for CNN model.
    
    Args:
        input_data (pandas.DataFrame): Input data
    
    Returns:
        numpy.ndarray: Environmental features
    """
    # Define feature columns
    feature_cols = [
        'temperature', 'rainfall', 'nitrogen', 'phosphorus', 
        'potassium', 'area_size'
    ]
    
    # Create basic numeric features array
    env_data = np.zeros((len(input_data), 8))
    
    # Fill in known features
    for i, col in enumerate(feature_cols):
        if col in input_data.columns:
            env_data[:, i] = input_data[col].values
    
    # Encode soil type as one-hot (2 columns)
    if 'soil_type' in input_data.columns:
        soil_types = ['Clay', 'Silt', 'Sandy', 'Peaty', 'Chalky', 'Loamy']
        soil_type = input_data['soil_type'].iloc[0]
        if soil_type in soil_types:
            soil_idx = soil_types.index(soil_type)
            # Use two dimensions to encode soil type (enough for 6 types)
            env_data[:, 6] = soil_idx // 3  # 0 or 1
            env_data[:, 7] = soil_idx % 3   # 0, 1, or 2
    
    return env_data

def create_dummy_spatial_data(input_data):
    """
    Create simulated spatial data for CNN model based on input features.
    
    This function creates realistic-looking spatial patterns that would 
    resemble actual satellite or drone imagery of fields.
    
    Args:
        input_data (pandas.DataFrame): Input features for prediction
    
    Returns:
        numpy.ndarray: Spatial data of shape (n_samples, height, width, channels)
    """
    n_samples = len(input_data)
    height, width = 32, 32
    channels = 4  # NDVI, soil moisture, temperature, elevation
    
    # Create empty array
    spatial_data = np.zeros((n_samples, height, width, channels))
    
    for i in range(n_samples):
        # Get relevant features for this sample
        temperature = input_data['temperature'].iloc[i] if 'temperature' in input_data.columns else 25
        rainfall = input_data['rainfall'].iloc[i] if 'rainfall' in input_data.columns else 1000
        soil_type = input_data['soil_type'].iloc[i] if 'soil_type' in input_data.columns else 'Loamy'
        
        # Base noise for spatial variation
        base_noise = np.random.normal(0, 1, (height, width))
        
        # Create smooth patterns with multiple frequencies
        x = np.linspace(0, 5, width)
        y = np.linspace(0, 5, height)
        xx, yy = np.meshgrid(x, y)
        
        # Channel 1: NDVI (vegetation index)
        # Higher with more rainfall, varies by soil type
        soil_fertility = {
            'Clay': 0.7, 'Silt': 0.8, 'Loamy': 0.9, 
            'Sandy': 0.5, 'Peaty': 0.6, 'Chalky': 0.4
        }
        fertility = soil_fertility.get(soil_type, 0.7)
        rainfall_factor = min(1.0, rainfall / 1500)
        
        # Create vegetation pattern
        ndvi_base = 0.3 + 0.6 * fertility * rainfall_factor
        ndvi_pattern = ndvi_base + 0.2 * np.sin(xx) * np.cos(yy) + 0.1 * base_noise
        ndvi_pattern = np.clip(ndvi_pattern, 0, 1)
        spatial_data[i, :, :, 0] = ndvi_pattern
        
        # Channel 2: Soil moisture
        # Higher with more rainfall, varies by soil type
        moisture_capacity = {
            'Clay': 0.9, 'Silt': 0.7, 'Loamy': 0.8, 
            'Sandy': 0.3, 'Peaty': 0.8, 'Chalky': 0.4
        }
        capacity = moisture_capacity.get(soil_type, 0.7)
        moisture_base = 0.2 + 0.7 * capacity * rainfall_factor
        moisture_pattern = moisture_base + 0.15 * np.sin(xx*1.5) * np.cos(yy*0.8) + 0.1 * base_noise
        moisture_pattern = np.clip(moisture_pattern, 0, 1)
        spatial_data[i, :, :, 1] = moisture_pattern
        
        # Channel 3: Temperature distribution
        # Based on input temperature with spatial variation
        temp_norm = (temperature - 10) / 30  # Normalize temperature to 0-1 range
        temp_base = max(0, min(1, temp_norm))
        temp_pattern = temp_base + 0.1 * np.sin(xx*0.5) * np.sin(yy*0.5) + 0.05 * base_noise
        temp_pattern = np.clip(temp_pattern, 0, 1)
        spatial_data[i, :, :, 2] = temp_pattern
        
        # Channel 4: Elevation (fixed for each sample)
        # Generate realistic looking terrain
        elev = np.zeros((height, width))
        freq = 5
        for scale in [1, 0.5, 0.25, 0.125]:
            phase = np.random.random() * np.pi
            elev += scale * np.sin(xx*freq + phase) * np.cos(yy*freq + phase)
            freq *= 2
        elev = (elev - np.min(elev)) / (np.max(elev) - np.min(elev))
        spatial_data[i, :, :, 3] = elev
    
    return spatial_data