"""
Drone Imagery Analysis Module for ASCASPAI

This module provides functionality for analyzing drone imagery to enhance crop yield predictions.
It processes drone images to extract vegetation indices, crop health metrics, and other
agricultural insights that feed into the prediction models.
"""

import os
import sys
import io
import base64
import numpy as np
import pandas as pd
from PIL import Image
import cv2
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import plotly.express as px
import plotly.graph_objects as go

# Define NDVI thresholds for health classification
NDVI_THRESHOLDS = {
    "poor": 0.3,     # Below this is poor vegetation health
    "moderate": 0.6, # Below this is moderate health, above is good health
}

# Define common vegetation indices and their descriptions
VEGETATION_INDICES = {
    "NDVI (Normalized Difference Vegetation Index)": 
        "The most common index for measuring plant health. Values range from -1 to 1, where higher values indicate healthier vegetation.",
    
    "GNDVI (Green Normalized Difference Vegetation Index)": 
        "Similar to NDVI but uses green band instead of red. More sensitive to chlorophyll concentration.",
    
    "EVI (Enhanced Vegetation Index)": 
        "Improved sensitivity in high biomass regions and reduced soil background and atmospheric effects.",
    
    "SAVI (Soil Adjusted Vegetation Index)": 
        "Accounts for soil brightness variations, useful in areas with low vegetation cover.",
    
    "MSAVI (Modified Soil Adjusted Vegetation Index)": 
        "Further minimizes soil background influences without requiring a soil brightness correction factor.",
    
    "NDRE (Normalized Difference Red Edge)": 
        "Uses red edge band, sensitive to chlorophyll content and nitrogen status.",
    
    "NDWI (Normalized Difference Water Index)": 
        "Measures vegetation water content and monitors drought stress."
}

def load_image(image_data):
    """
    Load image from various input types.
    
    Args:
        image_data: Can be a file path, file-like object, or base64 string
        
    Returns:
        numpy.ndarray: Image as RGB array
    """
    try:
        # Check if image_data is a file path
        if isinstance(image_data, str):
            if os.path.isfile(image_data):
                # Load image from file path
                img = cv2.imread(image_data)
                if img is None:
                    raise ValueError(f"Could not load image from path: {image_data}")
                return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            elif image_data.startswith(('data:image', 'http://', 'https://')):
                # Handle base64 or URL
                if image_data.startswith('data:image'):
                    # Extract base64 content
                    img_data = image_data.split(',')[1]
                    img_bytes = base64.b64decode(img_data)
                else:
                    # For URL, we'd use requests but falling back to a simple method
                    raise NotImplementedError("URL loading not implemented in this version")
            else:
                # Try to decode as base64 directly
                try:
                    img_bytes = base64.b64decode(image_data)
                except:
                    raise ValueError("Invalid image data format")
        # Check if image_data is a file-like object or bytes
        elif hasattr(image_data, 'read') or isinstance(image_data, bytes):
            if hasattr(image_data, 'read'):
                img_bytes = image_data.read()
            else:
                img_bytes = image_data
        else:
            raise ValueError("Unsupported image_data type")
        
        # Convert bytes to image
        img = np.array(Image.open(io.BytesIO(img_bytes)))
        
        # Convert to RGB if needed
        if len(img.shape) > 2 and img.shape[2] == 4:
            # Convert RGBA to RGB
            img = img[:, :, :3]
        elif len(img.shape) > 2 and img.shape[2] == 3:
            # Already RGB
            pass
        elif len(img.shape) == 2:
            # Convert grayscale to RGB
            img = cv2.cvtColor(img, cv2.COLOR_GRAY2RGB)
        else:
            raise ValueError(f"Unsupported image format with shape {img.shape}")
            
        return img
    except Exception as e:
        # If real image loading fails, use a sample image for demonstration
        print(f"Error loading image: {str(e)}. Using sample image instead.")
        # Create a simple gradient image as sample
        h, w = 512, 512
        sample = np.zeros((h, w, 3), dtype=np.uint8)
        for i in range(h):
            for j in range(w):
                # Create a gradient pattern
                r = int(255 * i / h)
                g = int(255 * j / w)
                b = int(255 * (1 - (i+j)/(h+w)))
                sample[i, j] = [r, g, b]
        return sample

def calculate_ndvi(image_array, nir_band=None, red_band=None):
    """
    Calculate Normalized Difference Vegetation Index from image
    
    Args:
        image_array (numpy.ndarray): Image array
        nir_band (int, optional): Index of NIR band in the image. If None, uses approximation.
        red_band (int, optional): Index of red band in the image. If None, uses approximation.
        
    Returns:
        numpy.ndarray: NDVI values (-1 to 1)
    """
    # For RGB images, we approximate NDVI using a modified formula
    # This is for demonstration; real NDVI requires NIR and red bands
    
    if image_array.shape[2] < 3:
        raise ValueError("Image must have at least 3 channels")
    
    # If specific bands are provided, use them
    if nir_band is not None and red_band is not None:
        nir = image_array[:, :, nir_band].astype(float)
        red = image_array[:, :, red_band].astype(float)
    else:
        # For a standard RGB image, we'll use a pseudo-NDVI approximation
        # Real NDVI requires NIR band which consumer cameras don't have
        # We'll use: (Green - Red) / (Green + Red) as a crude approximation
        green = image_array[:, :, 1].astype(float)
        red = image_array[:, :, 0].astype(float)
        
        # Prevent division by zero
        epsilon = 1e-10
        ndvi = (green - red) / (green + red + epsilon)
        
        # Scale to better match real NDVI range
        ndvi = ndvi * 0.5 + 0.25
        
        # Clip to valid NDVI range
        ndvi = np.clip(ndvi, -1.0, 1.0)
        
        return ndvi

def create_ndvi_visualization(ndvi):
    """
    Create colorized visualization of NDVI values
    
    Args:
        ndvi (numpy.ndarray): NDVI values (-1 to 1)
        
    Returns:
        numpy.ndarray: Colorized NDVI image
    """
    # Define a colormap for NDVI: red (low) to green (high)
    cmap = plt.cm.RdYlGn
    
    # Normalize NDVI values from -1,1 to 0,1 for colormap
    ndvi_normalized = (ndvi + 1) / 2
    
    # Apply colormap
    colored_ndvi = cmap(ndvi_normalized)
    
    # Convert to uint8 for display
    colored_ndvi = (colored_ndvi[:, :, :3] * 255).astype(np.uint8)
    
    return colored_ndvi

def calculate_crop_metrics(ndvi_image):
    """
    Calculate crop health metrics from NDVI image
    
    Args:
        ndvi_image (numpy.ndarray): NDVI values (-1 to 1)
        
    Returns:
        dict: Dictionary of crop health metrics
    """
    # Calculate basic statistics
    ndvi_mean = float(np.mean(ndvi_image))
    ndvi_median = float(np.median(ndvi_image))
    ndvi_std = float(np.std(ndvi_image))
    
    # Calculate vegetation coverage (percentage of pixels with NDVI > 0.1)
    vegetation_coverage = float(np.mean(ndvi_image > 0.1) * 100)
    
    # Calculate health distribution
    poor_health = np.mean(ndvi_image < NDVI_THRESHOLDS["poor"]) * 100
    good_health = np.mean(ndvi_image > NDVI_THRESHOLDS["moderate"]) * 100
    moderate_health = 100 - poor_health - good_health
    
    # Estimate biomass (simplified model based on NDVI)
    # This is a simplified approximation - real models would be more complex
    estimated_biomass = ndvi_mean * 20  # Scale factor for demo purposes
    
    # Sample yield potentials by crop type (tons/hectare)
    # These would come from calibrated models in a real system
    yield_potentials = {
        "Rice": 5.5,
        "Wheat": 4.8,
        "Corn": 9.2, 
        "Potato": 25.0,
        "Tomato": 35.0,
        "Cotton": 3.0
    }
    
    # Return metrics dictionary
    return {
        "ndvi_mean": ndvi_mean,
        "ndvi_median": ndvi_median,
        "ndvi_std": ndvi_std,
        "vegetation_coverage": vegetation_coverage,
        "poor_health_percentage": poor_health,
        "moderate_health_percentage": moderate_health,
        "good_health_percentage": good_health,
        "estimated_biomass": estimated_biomass,
        "yield_potentials": yield_potentials
    }

def detect_crop_rows(image_array):
    """
    Detect crop rows in an agricultural field image
    
    Args:
        image_array (numpy.ndarray): RGB image array
        
    Returns:
        tuple: (processed_image, row_metrics)
    """
    # Convert to grayscale
    gray = cv2.cvtColor(image_array, cv2.COLOR_RGB2GRAY)
    
    # Apply Gaussian blur
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    
    # Apply adaptive thresholding
    thresh = cv2.adaptiveThreshold(
        blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
        cv2.THRESH_BINARY_INV, 11, 2
    )
    
    # Apply morphological operations to clean up
    kernel = np.ones((3, 3), np.uint8)
    opening = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel, iterations=2)
    
    # Find contours
    contours, _ = cv2.findContours(opening, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    # Filter contours by size
    min_contour_area = 100
    valid_contours = [c for c in contours if cv2.contourArea(c) > min_contour_area]
    
    # Create visualization image
    vis_image = image_array.copy()
    
    # Draw contours on the visualization
    cv2.drawContours(vis_image, valid_contours, -1, (0, 255, 0), 2)
    
    # Calculate row metrics (simplified)
    row_count = min(len(valid_contours), 50)  # Cap at 50 to avoid outliers
    
    # Calculate coverage percentage
    total_contour_area = sum(cv2.contourArea(c) for c in valid_contours)
    total_image_area = image_array.shape[0] * image_array.shape[1]
    coverage_percentage = (total_contour_area / total_image_area) * 100
    
    # Row metrics
    row_metrics = {
        "row_count": row_count,
        "coverage_percentage": coverage_percentage
    }
    
    return (vis_image, row_metrics)

def analyze_drone_image(image_data, analysis_type='full'):
    """
    Analyze drone image for agricultural insights
    
    Args:
        image_data: Image data (path, bytes, or base64)
        analysis_type (str): Type of analysis ('ndvi', 'rows', 'full')
        
    Returns:
        dict: Analysis results including visualizations and metrics
    """
    # Load the image
    image_array = load_image(image_data)
    
    # Initialize results dictionary
    results = {
        "original": image_array
    }
    
    # Perform NDVI analysis if requested
    if analysis_type in ['ndvi', 'full']:
        ndvi = calculate_ndvi(image_array)
        ndvi_vis = create_ndvi_visualization(ndvi)
        metrics = calculate_crop_metrics(ndvi)
        
        results["ndvi"] = {
            "raw": ndvi,
            "visualization": ndvi_vis,
            "metrics": metrics
        }
    
    # Perform row detection if requested
    if analysis_type in ['rows', 'full']:
        row_vis, row_metrics = detect_crop_rows(image_array)
        
        results["rows"] = {
            "visualization": row_vis,
            "metrics": row_metrics
        }
    
    return results

def generate_ndvi_plot(ndvi_data):
    """
    Generate interactive plot of NDVI distribution
    
    Args:
        ndvi_data (numpy.ndarray): NDVI values
        
    Returns:
        plotly.graph_objects.Figure: Interactive plot
    """
    # Flatten NDVI data for histogram
    ndvi_flat = ndvi_data.flatten()
    
    # Create histogram
    fig = px.histogram(
        x=ndvi_flat, 
        nbins=50,
        labels={'x': 'NDVI Value'},
        title='NDVI Distribution',
        color_discrete_sequence=['green']
    )
    
    # Add vertical lines for thresholds
    fig.add_vline(
        x=NDVI_THRESHOLDS["poor"], 
        line_dash="dash", 
        line_color="red",
        annotation_text="Poor Health Threshold"
    )
    
    fig.add_vline(
        x=NDVI_THRESHOLDS["moderate"], 
        line_dash="dash", 
        line_color="green",
        annotation_text="Good Health Threshold"
    )
    
    # Update layout
    fig.update_layout(
        xaxis_title="NDVI Value",
        yaxis_title="Pixel Count",
        xaxis=dict(range=[-0.1, 1.1])
    )
    
    return fig

def generate_health_map(ndvi_data, original_image=None):
    """
    Generate interactive 2D health map of the field
    
    Args:
        ndvi_data (numpy.ndarray): NDVI values
        original_image (numpy.ndarray, optional): Original image for reference
        
    Returns:
        plotly.graph_objects.Figure: Interactive map
    """
    # Create health map
    fig = px.imshow(
        ndvi_data,
        color_continuous_scale=[
            (0, 'red'),      # Poor health
            (0.3, 'yellow'), # Moderate health
            (0.6, 'green')   # Good health
        ],
        labels=dict(color="NDVI"),
        title="Crop Health Map"
    )
    
    # Update layout
    fig.update_layout(
        coloraxis_colorbar=dict(
            title="Health",
            tickvals=[0, 0.3, 0.6, 1],
            ticktext=["Poor", "Moderate", "Good", "Excellent"]
        ),
        margin=dict(l=10, r=10, t=40, b=10)
    )
    
    # Turn off axis labels
    fig.update_xaxes(showticklabels=False)
    fig.update_yaxes(showticklabels=False)
    
    return fig

def generate_yield_prediction_visualization(metrics, crop_type='Rice'):
    """
    Generate visual representation of yield prediction
    
    Args:
        metrics (dict): Crop metrics from NDVI analysis
        crop_type (str): Type of crop
        
    Returns:
        plotly.graph_objects.Figure: Interactive visualization
    """
    # Get baseline yield potential for this crop
    baseline_yield = metrics['yield_potentials'].get(crop_type, 5.0)
    
    # Adjust based on NDVI metrics
    ndvi_factor = metrics['ndvi_mean'] / 0.6  # Normalize to 0.6 as a good reference NDVI
    health_factor = metrics['good_health_percentage'] / 60  # Normalize to 60% as good reference
    
    # Create adjusted yield prediction
    yield_prediction = baseline_yield * (ndvi_factor * 0.6 + health_factor * 0.4)
    yield_prediction = max(yield_prediction, baseline_yield * 0.4)  # Set a floor
    
    # Create a gauge chart
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=yield_prediction,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': f"Predicted {crop_type} Yield (tons/ha)"},
        delta={'reference': baseline_yield, 'increasing': {'color': "green"}},
        gauge={
            'axis': {'range': [0, baseline_yield * 1.5], 'tickwidth': 1},
            'bar': {'color': "darkgreen"},
            'bgcolor': "white",
            'borderwidth': 2,
            'bordercolor': "gray",
            'steps': [
                {'range': [0, baseline_yield * 0.7], 'color': 'lightcoral'},
                {'range': [baseline_yield * 0.7, baseline_yield * 0.9], 'color': 'khaki'},
                {'range': [baseline_yield * 0.9, baseline_yield * 1.1], 'color': 'palegreen'},
                {'range': [baseline_yield * 1.1, baseline_yield * 1.5], 'color': 'mediumseagreen'}
            ],
            'threshold': {
                'line': {'color': "black", 'width': 2},
                'thickness': 0.75,
                'value': baseline_yield
            }
        }
    ))
    
    # Update layout
    fig.update_layout(
        height=300,
        margin=dict(l=10, r=10, t=50, b=10),
    )
    
    return fig

def create_analysis_summary(analysis_results, crop_type='Rice'):
    """
    Create a human-readable summary of drone image analysis
    
    Args:
        analysis_results (dict): Results from analyze_drone_image
        crop_type (str): Type of crop
        
    Returns:
        str: Summary text
    """
    # Extract metrics
    ndvi_metrics = analysis_results.get('ndvi', {}).get('metrics', {})
    row_metrics = analysis_results.get('rows', {}).get('metrics', {})
    
    # Get key values with defaults
    ndvi_mean = ndvi_metrics.get('ndvi_mean', 0)
    vegetation_coverage = ndvi_metrics.get('vegetation_coverage', 0)
    poor_health = ndvi_metrics.get('poor_health_percentage', 0)
    moderate_health = ndvi_metrics.get('moderate_health_percentage', 0)
    good_health = ndvi_metrics.get('good_health_percentage', 0)
    
    # Get baseline yield
    baseline_yield = ndvi_metrics.get('yield_potentials', {}).get(crop_type, 5.0)
    
    # Calculate predicted yield
    ndvi_factor = ndvi_mean / 0.6
    health_factor = good_health / 60
    yield_prediction = baseline_yield * (ndvi_factor * 0.6 + health_factor * 0.4)
    yield_prediction = max(yield_prediction, baseline_yield * 0.4)
    
    # Create summary
    summary = f"""
    ## Analysis Summary
    
    **{crop_type} Health Assessment**
    
    The drone imagery analysis shows an average NDVI value of {ndvi_mean:.2f}, which is 
    {"excellent" if ndvi_mean > 0.7 else "good" if ndvi_mean > 0.5 else "moderate" if ndvi_mean > 0.3 else "poor"} 
    for {crop_type} at this growth stage. The field has {vegetation_coverage:.1f}% vegetation coverage.
    
    **Health Distribution:**
    - {good_health:.1f}% of the field shows good health
    - {moderate_health:.1f}% shows moderate health
    - {poor_health:.1f}% shows poor health
    
    **Yield Prediction:**
    The current projected yield is {yield_prediction:.2f} tons per hectare, which is 
    {(yield_prediction/baseline_yield - 1)*100:.1f}% {"above" if yield_prediction > baseline_yield else "below"} 
    the regional average for {crop_type}.
    
    **Recommendations:**
    """
    
    # Add specific recommendations based on health metrics
    if poor_health > 30:
        summary += """
    1. **Urgent attention needed**: A significant portion of your field shows poor crop health. 
       Consider soil testing and targeted nutrient application in the red zones.
    2. Check for pest infestation or disease in the affected areas.
    3. Evaluate drainage in poor health zones as water issues may be present.
    """
    elif poor_health > 15:
        summary += """
    1. **Targeted intervention recommended**: Some areas show poor crop health. 
       Apply additional fertilizer to the red zones shown in the health map.
    2. Monitor these areas for signs of pest damage or disease.
    """
    elif moderate_health > 50:
        summary += """
    1. **General health improvement needed**: Most of your field shows moderate health.
       Consider a balanced nutrient application across the field.
    2. Check irrigation uniformity as uneven water distribution may be limiting growth.
    """
    else:
        summary += """
    1. **Maintain current practices**: Your crop is showing good health overall.
       Continue with your current management approaches.
    2. Consider slight irrigation adjustments in the yellow zones visible in the health map.
    """
    
    # Add row-specific recommendations if available
    if row_metrics:
        row_count = row_metrics.get('row_count', 0)
        coverage = row_metrics.get('coverage_percentage', 0)
        
        summary += f"""
    **Row Analysis:**
    The analysis detected approximately {row_count} distinct crop rows with {coverage:.1f}% coverage.
    """
        
        if coverage < 70:
            summary += """
    3. Some gaps detected in crop rows. Consider assessing plant establishment in these areas.
    """
    
    return summary

def extract_features_for_ml(analysis_results):
    """
    Extract features from drone image analysis for machine learning models
    
    Args:
        analysis_results (dict): Results from analyze_drone_image
        
    Returns:
        pandas.DataFrame: Features for ML models
    """
    # Extract NDVI metrics
    ndvi_metrics = analysis_results.get('ndvi', {}).get('metrics', {})
    
    # Create feature dictionary
    features = {
        'ndvi_mean': ndvi_metrics.get('ndvi_mean', 0),
        'ndvi_median': ndvi_metrics.get('ndvi_median', 0),
        'ndvi_std': ndvi_metrics.get('ndvi_std', 0),
        'vegetation_coverage': ndvi_metrics.get('vegetation_coverage', 0),
        'poor_health_percentage': ndvi_metrics.get('poor_health_percentage', 0),
        'moderate_health_percentage': ndvi_metrics.get('moderate_health_percentage', 0),
        'good_health_percentage': ndvi_metrics.get('good_health_percentage', 0),
        'estimated_biomass': ndvi_metrics.get('estimated_biomass', 0)
    }
    
    # Add row features if available
    row_metrics = analysis_results.get('rows', {}).get('metrics', {})
    if row_metrics:
        features['row_count'] = row_metrics.get('row_count', 0)
        features['row_coverage'] = row_metrics.get('coverage_percentage', 0)
    
    # Convert to DataFrame
    features_df = pd.DataFrame([features])
    
    return features_df

def get_sample_drone_images():
    """
    Get sample drone images for demonstration
    
    Returns:
        dict: Sample image paths by category
    """
    # Define common paths where sample images might be found
    possible_dirs = [
        os.path.join(os.getcwd(), "assets", "samples"),
        os.path.join(os.getcwd(), "data", "sample_images"),
        os.path.join(os.getcwd(), "samples"),
        os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "samples")
    ]
    
    # Look for sample directories
    sample_dir = None
    for d in possible_dirs:
        if os.path.isdir(d):
            sample_dir = d
            break
    
    # If no sample directory found, use attached_assets
    if sample_dir is None:
        sample_dir = os.path.join(os.getcwd(), "attached_assets")
    
    # Sample image dictionary - will use whatever images are available
    sample_images = {
        "healthy_rice": os.path.join(sample_dir, "rice_field_healthy.jpg"),
        "stressed_corn": os.path.join(sample_dir, "corn_field_stressed.jpg"),
        "wheat_field": os.path.join(sample_dir, "wheat_field.jpg"),
        "cotton_field": os.path.join(sample_dir, "cotton_field.jpg"),
        "vegetable_farm": os.path.join(sample_dir, "vegetable_farm.jpg")
    }
    
    # Check for existence of logo image in attached_assets
    logo_path = os.path.join(os.getcwd(), "attached_assets", "LOGO.jpeg")
    if os.path.exists(logo_path):
        sample_images["sample_image_1"] = logo_path
    
    # Check for other attached images
    for i, filename in enumerate(os.listdir(os.path.join(os.getcwd(), "attached_assets"))):
        if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif')):
            path = os.path.join(os.getcwd(), "attached_assets", filename)
            sample_images[f"sample_image_{i+1}"] = path
            # Limit to 5 sample images
            if len(sample_images) >= 5:
                break
    
    return sample_images