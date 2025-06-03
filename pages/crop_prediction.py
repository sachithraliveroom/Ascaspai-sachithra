import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import sys
import os

# Add parent directory to path to import utils
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.data_loader import load_crop_data, load_soil_types, get_weather_data
from utils.ml_models import predict_yield
from utils.visualization import plot_prediction_results, plot_geographic_data, create_crop_comparison_chart
from utils.data_processor import analyze_crop_suitability, calculate_resource_requirements
from utils.advanced_ml_models import (predict_yield_with_cnn, predict_yield_with_lstm, 
                                     predict_yield_with_ensemble, generate_model_comparison_chart,
                                     generate_time_series_chart, generate_spatial_analysis_chart,
                                     get_available_models)

def app():
    st.title("Crop Yield Prediction")
    st.write("Use our AI-powered prediction model to forecast crop yields based on various parameters.")
    
    # Load reference data
    crop_data = load_crop_data()
    soil_data = load_soil_types()
    
    # Create tabs for different prediction options
    tab1, tab2, tab3 = st.tabs(["Single Prediction", "Crop Comparison", "Advanced Prediction"])
    
    with tab1:
        st.subheader("Single Crop Prediction")
        
        # Input form for prediction
        with st.form("single_prediction_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                crop_type = st.selectbox("Crop Type", ["Rice", "Wheat", "Corn", "Potato", "Tomato", "Cotton"])
                soil_type = st.selectbox("Soil Type", ["Clay", "Silt", "Sandy", "Peaty", "Chalky", "Loamy"])
                area_size = st.number_input("Area Size (hectares)", min_value=0.1, max_value=1000.0, value=1.0)
            
            with col2:
                nitrogen = st.slider("Nitrogen (kg/ha)", 0, 200, 100)
                phosphorus = st.slider("Phosphorus (kg/ha)", 0, 200, 50)
                potassium = st.slider("Potassium (kg/ha)", 0, 200, 50)
                temperature = st.slider("Average Temperature (°C)", 0.0, 40.0, 25.0)
                rainfall = st.slider("Annual Rainfall (mm)", 0, 3000, 1000)
                
            location = st.text_input("Location (City or Coordinates)")
            
            prediction_model = st.selectbox(
                "Prediction Model", 
                ["Random Forest", "Gradient Boosting", "Linear Regression", "SVR", 
                 "CNN (Deep Learning)", "LSTM (Time Series)", "Ensemble (CNN+LSTM)"],
                index=0
            )
            
            submitted = st.form_submit_button("Predict Yield")
            
        if submitted:
            with st.spinner("Calculating prediction..."):
                # Prepare input data
                input_data = pd.DataFrame({
                    'crop_type': [crop_type],
                    'soil_type': [soil_type],
                    'area_size': [area_size],
                    'nitrogen': [nitrogen],
                    'phosphorus': [phosphorus],
                    'potassium': [potassium],
                    'temperature': [temperature],
                    'rainfall': [rainfall],
                    'location': [location]
                })
                
                # Get prediction based on selected model
                try:
                    # Use traditional ML models
                    if prediction_model in ["Random Forest", "Gradient Boosting", "Linear Regression", "SVR"]:
                        # Convert model selection to internal model type
                        model_type_map = {
                            "Random Forest": "random_forest",
                            "Gradient Boosting": "gradient_boosting",
                            "Linear Regression": "linear",
                            "SVR": "svr"
                        }
                        model_type = model_type_map.get(prediction_model, "random_forest")
                        
                        # Get prediction from traditional model
                        prediction_result = predict_yield(input_data, model_type)
                    
                    # Use CNN model
                    elif prediction_model == "CNN (Deep Learning)":
                        prediction_result = predict_yield_with_cnn(input_data)
                        
                        # Create spatial visualization
                        st.session_state.spatial_data = input_data
                    
                    # Use LSTM model
                    elif prediction_model == "LSTM (Time Series)":
                        prediction_result = predict_yield_with_lstm(input_data)
                        
                        # Create time series visualization
                        st.session_state.time_series_data = input_data
                    
                    # Use ensemble model
                    elif prediction_model == "Ensemble (CNN+LSTM)":
                        prediction_result = predict_yield_with_ensemble(input_data)
                        
                        # Store both visualizations
                        st.session_state.spatial_data = input_data
                        st.session_state.time_series_data = input_data
                        
                        # Store individual model predictions for comparison
                        st.session_state.model_predictions = {
                            'CNN': prediction_result['cnn_prediction'][0],
                            'LSTM': prediction_result['lstm_prediction'][0],
                            'Ensemble': prediction_result['yield'][0]
                        }
                        
                        st.session_state.model_confidences = {
                            'CNN': prediction_result['cnn_confidence'][0],
                            'LSTM': prediction_result['lstm_confidence'][0],
                            'Ensemble': prediction_result['confidence'][0]
                        }
                    
                    # Default to Random Forest
                    else:
                        prediction_result = predict_yield(input_data, "random_forest")
                    
                    # Store in session state for reference elsewhere
                    st.session_state.prediction_results = prediction_result
                    
                    # Display results
                    st.success("Prediction Completed!")
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.metric("Predicted Yield", f"{prediction_result['yield'][0]:.2f} tons/hectare")
                        st.metric("Total Expected Production", f"{prediction_result['yield'][0] * area_size:.2f} tons")
                    
                    with col2:
                        st.markdown("### Prediction Confidence")
                        st.progress(prediction_result['confidence'][0] / 100)
                        st.write(f"Confidence Score: {prediction_result['confidence'][0]:.1f}%")
                        st.metric("Estimated Harvest Date", prediction_result['harvest_date'][0])
                    
                    # Visualization
                    st.subheader("Prediction Visualization")
                    fig = plot_prediction_results(prediction_result)
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # Get crop suitability
                    location_data = {
                        'soil_type': soil_type,
                        'temperature': temperature,
                        'rainfall': rainfall
                    }
                    suitability = analyze_crop_suitability(location_data, crop_type)
                    
                    # Calculate resource requirements
                    crop_info = {
                        'crop_type': crop_type
                    }
                    resources = calculate_resource_requirements(crop_info, area_size)
                    
                    # Display additional information
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.subheader("Crop Suitability")
                        st.metric("Suitability Score", f"{suitability['suitability_score']}%")
                        
                        if suitability['recommendations']:
                            st.subheader("Recommendations")
                            for rec in suitability['recommendations']:
                                st.info(rec)
                        else:
                            st.info("This crop is well-suited to the provided conditions.")
                    
                    with col2:
                        st.subheader("Resource Requirements")
                        st.metric("Water", f"{resources['water_liters_per_day']:,} L/day")
                        st.metric("Fertilizer", f"{resources['fertilizer_kg']:,} kg")
                        st.metric("Seeds", f"{resources['seeds_kg']:,} kg")
                        st.metric("Labor", f"{resources['labor_hours']:,} hours")
                        st.metric("Estimated Cost", f"${resources['estimated_cost_usd']:,}")
                    
                    # Geographic visualization if location is provided
                    if location:
                        st.subheader("Geographic Visualization")
                        map_fig = plot_geographic_data(input_data)
                        st.plotly_chart(map_fig, use_container_width=True)
                        
                    # Crop information
                    if crop_type in crop_data:
                        st.subheader(f"{crop_type} Information")
                        
                        crop_info = crop_data[crop_type]
                        cols = st.columns(4)
                        
                        cols[0].metric("Optimal Temperature", f"{crop_info['optimal_temperature'][0]}°C to {crop_info['optimal_temperature'][1]}°C")
                        cols[1].metric("Water Requirement", crop_info['water_requirement'])
                        cols[2].metric("Growth Period", f"{crop_info['growth_period_days'][0]} to {crop_info['growth_period_days'][1]} days")
                        cols[3].metric("Preferred Soil", ", ".join(crop_info['soil_preference']))
                    
                    # Display advanced model visualizations if applicable
                    if prediction_model == "CNN (Deep Learning)" and hasattr(st.session_state, 'spatial_data'):
                        st.subheader("CNN Spatial Analysis")
                        st.write("Visualization of spatial patterns analyzed by the CNN model:")
                        
                        spatial_fig = generate_spatial_analysis_chart(st.session_state.spatial_data)
                        st.plotly_chart(spatial_fig, use_container_width=True)
                        
                        st.info("The CNN model analyzes spatial patterns in field data and environmental factors to predict crop yields, identifying regional variations that affect productivity.")
                    
                    elif prediction_model == "LSTM (Time Series)" and hasattr(st.session_state, 'time_series_data'):
                        st.subheader("LSTM Time Series Analysis")
                        st.write("Historical weather and growth patterns analyzed by the LSTM model:")
                        
                        time_series_fig = generate_time_series_chart(st.session_state.time_series_data)
                        st.plotly_chart(time_series_fig, use_container_width=True)
                        
                        st.info("The LSTM model processes historical time-series data to identify temporal patterns and predict how seasonal variations will affect crop yields.")
                    
                    elif prediction_model == "Ensemble (CNN+LSTM)" and hasattr(st.session_state, 'model_predictions'):
                        st.subheader("Model Ensemble Comparison")
                        st.write("Comparison of predictions from different model architectures:")
                        
                        # Create model comparison chart
                        comparison_fig = generate_model_comparison_chart({
                            'CNN': {'yield': [st.session_state.model_predictions['CNN']], 
                                   'confidence': [st.session_state.model_confidences['CNN']]},
                            'LSTM': {'yield': [st.session_state.model_predictions['LSTM']], 
                                    'confidence': [st.session_state.model_confidences['LSTM']]},
                            'Ensemble': {'yield': [st.session_state.model_predictions['Ensemble']], 
                                        'confidence': [st.session_state.model_confidences['Ensemble']]}
                        })
                        st.plotly_chart(comparison_fig, use_container_width=True)
                        
                        # Show both spatial and time series visualizations
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.subheader("Spatial Analysis (CNN)")
                            spatial_fig = generate_spatial_analysis_chart(st.session_state.spatial_data)
                            st.plotly_chart(spatial_fig, use_container_width=True)
                        
                        with col2:
                            st.subheader("Time Series Analysis (LSTM)")
                            time_series_fig = generate_time_series_chart(st.session_state.time_series_data)
                            st.plotly_chart(time_series_fig, use_container_width=True)
                        
                        st.info("The ensemble model combines CNN spatial analysis with LSTM temporal analysis to provide the most comprehensive and accurate yield predictions, leveraging both spatial and temporal patterns in agricultural data.")
                
                except Exception as e:
                    st.error(f"Error in prediction: {str(e)}")
    
    with tab2:
        st.subheader("Crop Comparison")
        st.write("Compare predicted yields across different crops for the same conditions.")
        
        # Input form for multiple crop predictions
        with st.form("comparison_form"):
            st.write("Enter soil and environmental conditions:")
            
            col1, col2 = st.columns(2)
            
            with col1:
                soil_type_comp = st.selectbox("Soil Type", ["Clay", "Silt", "Sandy", "Peaty", "Chalky", "Loamy"], key="soil_comp")
                area_size_comp = st.number_input("Area Size (hectares)", min_value=0.1, max_value=1000.0, value=1.0, key="area_comp")
                nitrogen_comp = st.slider("Nitrogen (kg/ha)", 0, 200, 100, key="nitrogen_comp")
                phosphorus_comp = st.slider("Phosphorus (kg/ha)", 0, 200, 50, key="phosphorus_comp")
            
            with col2:
                potassium_comp = st.slider("Potassium (kg/ha)", 0, 200, 50, key="potassium_comp")
                temperature_comp = st.slider("Average Temperature (°C)", 0.0, 40.0, 25.0, key="temp_comp")
                rainfall_comp = st.slider("Annual Rainfall (mm)", 0, 3000, 1000, key="rainfall_comp")
                location_comp = st.text_input("Location", key="location_comp")
            
            # Select crops to compare
            st.write("Select crops to compare:")
            col1, col2 = st.columns(2)
            
            with col1:
                compare_rice = st.checkbox("Rice", value=True)
                compare_wheat = st.checkbox("Wheat", value=True)
                compare_corn = st.checkbox("Corn", value=True)
            
            with col2:
                compare_potato = st.checkbox("Potato")
                compare_tomato = st.checkbox("Tomato")
                compare_cotton = st.checkbox("Cotton")
            
            submitted_comp = st.form_submit_button("Compare Crops")
        
        if submitted_comp:
            # Determine which crops to compare
            crops_to_compare = []
            if compare_rice:
                crops_to_compare.append("Rice")
            if compare_wheat:
                crops_to_compare.append("Wheat")
            if compare_corn:
                crops_to_compare.append("Corn")
            if compare_potato:
                crops_to_compare.append("Potato")
            if compare_tomato:
                crops_to_compare.append("Tomato")
            if compare_cotton:
                crops_to_compare.append("Cotton")
            
            if not crops_to_compare:
                st.warning("Please select at least one crop to compare.")
            else:
                with st.spinner("Comparing crops..."):
                    # Generate predictions for each crop
                    comparison_results = {}
                    
                    for crop in crops_to_compare:
                        # Prepare input data
                        input_data = pd.DataFrame({
                            'crop_type': [crop],
                            'soil_type': [soil_type_comp],
                            'area_size': [area_size_comp],
                            'nitrogen': [nitrogen_comp],
                            'phosphorus': [phosphorus_comp],
                            'potassium': [potassium_comp],
                            'temperature': [temperature_comp],
                            'rainfall': [rainfall_comp],
                            'location': [location_comp]
                        })
                        
                        # Get prediction
                        prediction = predict_yield(input_data)
                        
                        # Store results
                        comparison_results[crop] = {
                            'yield': prediction['yield'][0],
                            'confidence': prediction['confidence'][0],
                            'days_to_harvest': prediction['days_to_harvest'][0]
                        }
                    
                    # Display comparison results
                    st.success("Comparison Completed!")
                    
                    # Create comparison table
                    comparison_df = pd.DataFrame([
                        {
                            'Crop': crop,
                            'Predicted Yield (tons/ha)': results['yield'],
                            'Confidence (%)': results['confidence'],
                            'Days to Harvest': results['days_to_harvest']
                        }
                        for crop, results in comparison_results.items()
                    ])
                    
                    st.dataframe(comparison_df.sort_values(by='Predicted Yield (tons/ha)', ascending=False))
                    
                    # Create comparison visualization
                    st.subheader("Comparison Visualization")
                    
                    # Bar chart for yield comparison
                    fig = create_crop_comparison_chart(comparison_results, crops_to_compare)
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # Additional comparison metrics
                    st.subheader("Crop Efficiency Analysis")
                    
                    # Calculate additional metrics
                    comparison_metrics = []
                    for crop, results in comparison_results.items():
                        crop_info = {
                            'crop_type': crop
                        }
                        resources = calculate_resource_requirements(crop_info, area_size_comp)
                        
                        # Calculate efficiency metrics
                        yield_per_water = (results['yield'] * 1000) / (resources['water_liters_per_day'] * results['days_to_harvest'] / 1000)
                        yield_per_cost = results['yield'] / (resources['estimated_cost_usd'] / 1000)
                        
                        comparison_metrics.append({
                            'Crop': crop,
                            'Yield per 1000 L water': round(yield_per_water, 4),
                            'Yield per $1000 investment': round(yield_per_cost, 2),
                            'Days to ROI': int(resources['estimated_cost_usd'] / (results['yield'] * area_size_comp * 500))  # Assuming $500 per ton value
                        })
                    
                    # Display metrics
                    metrics_df = pd.DataFrame(comparison_metrics)
                    st.dataframe(metrics_df.sort_values(by='Yield per $1000 investment', ascending=False))
                    
                    # Recommendations based on comparison
                    st.subheader("Recommendations")
                    
                    # Find best crop based on different criteria
                    best_yield = comparison_df.loc[comparison_df['Predicted Yield (tons/ha)'].idxmax()]
                    best_confidence = comparison_df.loc[comparison_df['Confidence (%)'].idxmax()]
                    best_efficiency = metrics_df.loc[metrics_df['Yield per $1000 investment'].idxmax()]
                    
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.info(f"**Highest Yield:** {best_yield['Crop']} with {best_yield['Predicted Yield (tons/ha)']:.2f} tons/ha")
                    
                    with col2:
                        st.info(f"**Most Predictable:** {best_confidence['Crop']} with {best_confidence['Confidence (%)']:.1f}% confidence")
                    
                    with col3:
                        st.info(f"**Most Cost-Effective:** {best_efficiency['Crop']} with {best_efficiency['Yield per $1000 investment']:.2f} tons per $1000")
    
    with tab3:
        st.subheader("Advanced Prediction")
        st.write("Fine-tune prediction parameters and analyze multiple scenarios.")
        
        # Input form with advanced parameters
        with st.form("advanced_prediction_form"):
            st.write("Basic Parameters:")
            
            col1, col2 = st.columns(2)
            
            with col1:
                adv_crop_type = st.selectbox("Crop Type", ["Rice", "Wheat", "Corn", "Potato", "Tomato", "Cotton"], key="adv_crop")
                adv_soil_type = st.selectbox("Soil Type", ["Clay", "Silt", "Sandy", "Peaty", "Chalky", "Loamy"], key="adv_soil")
                adv_area_size = st.number_input("Area Size (hectares)", min_value=0.1, max_value=1000.0, value=1.0, key="adv_area")
            
            with col2:
                adv_nitrogen = st.slider("Nitrogen (kg/ha)", 0, 200, 100, key="adv_nitrogen")
                adv_phosphorus = st.slider("Phosphorus (kg/ha)", 0, 200, 50, key="adv_phosphorus")
                adv_potassium = st.slider("Potassium (kg/ha)", 0, 200, 50, key="adv_potassium")
                
            # Advanced parameters
            st.write("Advanced Parameters:")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                adv_temperature = st.slider("Temperature (°C)", 0.0, 40.0, 25.0, key="adv_temp")
                adv_min_temp = st.slider("Minimum Temperature (°C)", 0.0, 30.0, 15.0)
                adv_max_temp = st.slider("Maximum Temperature (°C)", 20.0, 50.0, 35.0)
            
            with col2:
                adv_rainfall = st.slider("Annual Rainfall (mm)", 0, 3000, 1000, key="adv_rainfall")
                adv_humidity = st.slider("Average Humidity (%)", 0, 100, 60)
                adv_sunshine = st.slider("Daily Sunshine (hours)", 0, 14, 8)
            
            with col3:
                adv_irrigation = st.selectbox("Irrigation Type", ["None", "Drip", "Sprinkler", "Flood", "Center Pivot"])
                adv_pesticide = st.selectbox("Pesticide Use", ["None", "Minimal", "Moderate", "Intensive"])
                adv_farming_practice = st.selectbox("Farming Practice", ["Conventional", "Organic", "Conservation", "Precision"])
            
            adv_location = st.text_input("Location", key="adv_location")
            
            # Scenario analysis
            st.write("Scenario Analysis:")
            scenario_type = st.selectbox(
                "Scenario Type", 
                ["None", "Climate Change", "Water Stress", "Nutrient Optimization", "Pest Pressure"]
            )
            
            submitted_adv = st.form_submit_button("Run Advanced Prediction")
        
        if submitted_adv:
            with st.spinner("Running advanced prediction..."):
                # Prepare base input data
                input_data = pd.DataFrame({
                    'crop_type': [adv_crop_type],
                    'soil_type': [adv_soil_type],
                    'area_size': [adv_area_size],
                    'nitrogen': [adv_nitrogen],
                    'phosphorus': [adv_phosphorus],
                    'potassium': [adv_potassium],
                    'temperature': [adv_temperature],
                    'rainfall': [adv_rainfall],
                    'location': [adv_location]
                })
                
                # Get base prediction
                base_prediction = predict_yield(input_data)
                
                # Scenario analysis
                if scenario_type != "None":
                    # Generate scenario predictions
                    scenarios = []
                    
                    if scenario_type == "Climate Change":
                        # Create temperature variation scenarios
                        temperatures = [adv_temperature - 2, adv_temperature, adv_temperature + 2, adv_temperature + 4]
                        rainfall_adj = [adv_rainfall * 1.1, adv_rainfall, adv_rainfall * 0.9, adv_rainfall * 0.8]
                        
                        for i, (temp, rain) in enumerate(zip(temperatures, rainfall_adj)):
                            scenario_name = f"Scenario {i+1}: {temp}°C, {rain:.0f}mm"
                            
                            # Create input data for this scenario
                            scenario_input = input_data.copy()
                            scenario_input['temperature'] = temp
                            scenario_input['rainfall'] = rain
                            
                            # Get prediction
                            prediction = predict_yield(scenario_input)
                            
                            # Add to scenarios
                            scenarios.append({
                                'name': scenario_name,
                                'yield': prediction['yield'][0],
                                'confidence': prediction['confidence'][0],
                                'change': (prediction['yield'][0] / base_prediction['yield'][0] - 1) * 100
                            })
                    
                    elif scenario_type == "Water Stress":
                        # Create water stress scenarios
                        rainfall_levels = [adv_rainfall * 1.2, adv_rainfall, adv_rainfall * 0.8, adv_rainfall * 0.6, adv_rainfall * 0.4]
                        
                        for i, rain in enumerate(rainfall_levels):
                            stress_level = ["Very Low", "Low", "Moderate", "High", "Severe"][i]
                            scenario_name = f"{stress_level} Stress: {rain:.0f}mm"
                            
                            # Create input data for this scenario
                            scenario_input = input_data.copy()
                            scenario_input['rainfall'] = rain
                            
                            # Get prediction
                            prediction = predict_yield(scenario_input)
                            
                            # Add to scenarios
                            scenarios.append({
                                'name': scenario_name,
                                'yield': prediction['yield'][0],
                                'confidence': prediction['confidence'][0],
                                'change': (prediction['yield'][0] / base_prediction['yield'][0] - 1) * 100
                            })
                    
                    elif scenario_type == "Nutrient Optimization":
                        # Create nutrient optimization scenarios
                        base_n, base_p, base_k = adv_nitrogen, adv_phosphorus, adv_potassium
                        nutrient_scenarios = [
                            {"name": "Current", "n": base_n, "p": base_p, "k": base_k},
                            {"name": "High N", "n": base_n * 1.3, "p": base_p, "k": base_k},
                            {"name": "High P", "n": base_n, "p": base_p * 1.3, "k": base_k},
                            {"name": "High K", "n": base_n, "p": base_p, "k": base_k * 1.3},
                            {"name": "Balanced+", "n": base_n * 1.15, "p": base_p * 1.15, "k": base_k * 1.15}
                        ]
                        
                        for scenario in nutrient_scenarios:
                            scenario_name = f"{scenario['name']}: N{scenario['n']:.0f}-P{scenario['p']:.0f}-K{scenario['k']:.0f}"
                            
                            # Create input data for this scenario
                            scenario_input = input_data.copy()
                            scenario_input['nitrogen'] = scenario['n']
                            scenario_input['phosphorus'] = scenario['p']
                            scenario_input['potassium'] = scenario['k']
                            
                            # Get prediction
                            prediction = predict_yield(scenario_input)
                            
                            # Add to scenarios
                            scenarios.append({
                                'name': scenario_name,
                                'yield': prediction['yield'][0],
                                'confidence': prediction['confidence'][0],
                                'change': (prediction['yield'][0] / base_prediction['yield'][0] - 1) * 100
                            })
                    
                    elif scenario_type == "Pest Pressure":
                        # Create pest pressure scenarios with yield impact
                        pest_scenarios = [
                            {"name": "No Pests", "impact": 1.0},
                            {"name": "Low Pest Pressure", "impact": 0.9},
                            {"name": "Medium Pest Pressure", "impact": 0.75},
                            {"name": "High Pest Pressure", "impact": 0.6},
                            {"name": "Severe Infestation", "impact": 0.4}
                        ]
                        
                        # Get base prediction first
                        base_yield = base_prediction['yield'][0]
                        
                        for scenario in pest_scenarios:
                            # Calculate adjusted yield
                            adjusted_yield = base_yield * scenario['impact']
                            
                            # Add to scenarios
                            scenarios.append({
                                'name': scenario['name'],
                                'yield': adjusted_yield,
                                'confidence': max(50, base_prediction['confidence'][0] - (1 - scenario['impact']) * 30),
                                'change': (scenario['impact'] - 1) * 100
                            })
                
                # Display base prediction results
                st.success("Advanced Prediction Completed!")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.metric("Base Predicted Yield", f"{base_prediction['yield'][0]:.2f} tons/hectare")
                    st.metric("Total Expected Production", f"{base_prediction['yield'][0] * adv_area_size:.2f} tons")
                
                with col2:
                    st.metric("Confidence Score", f"{base_prediction['confidence'][0]:.1f}%")
                    st.metric("Estimated Harvest Date", base_prediction['harvest_date'][0])
                
                # Visualization
                st.subheader("Prediction Visualization")
                fig = plot_prediction_results(base_prediction)
                st.plotly_chart(fig, use_container_width=True)
                
                # Display scenario analysis if applicable
                if scenario_type != "None" and scenarios:
                    st.subheader(f"{scenario_type} Scenario Analysis")
                    
                    # Create scenario dataframe
                    scenario_df = pd.DataFrame(scenarios)
                    
                    # Create a visualization
                    fig = px.bar(
                        scenario_df,
                        x='name',
                        y='yield',
                        text='yield',
                        color='change',
                        color_continuous_scale=px.colors.diverging.RdYlGn,
                        title=f"Yield Under Different {scenario_type} Scenarios"
                    )
                    
                    fig.update_layout(
                        xaxis_title="Scenario",
                        yaxis_title="Yield (tons/hectare)",
                        coloraxis_colorbar_title="% Change",
                        height=500
                    )
                    
                    fig.update_traces(
                        texttemplate='%{y:.2f}',
                        textposition='outside'
                    )
                    
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # Display scenario data
                    st.dataframe(scenario_df)
                    
                    # Identify best and worst scenarios
                    best_scenario = scenario_df.loc[scenario_df['yield'].idxmax()]
                    worst_scenario = scenario_df.loc[scenario_df['yield'].idxmin()]
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.info(f"**Best Scenario:** {best_scenario['name']}")
                        st.metric("Yield", f"{best_scenario['yield']:.2f} tons/ha")
                        st.metric("Change", f"{best_scenario['change']:.1f}%")
                    
                    with col2:
                        st.warning(f"**Worst Scenario:** {worst_scenario['name']}")
                        st.metric("Yield", f"{worst_scenario['yield']:.2f} tons/ha")
                        st.metric("Change", f"{worst_scenario['change']:.1f}%")
                    
                    # Recommendations based on scenario analysis
                    st.subheader("Recommendations")
                    
                    if scenario_type == "Climate Change":
                        st.info("Consider investing in heat-resistant crop varieties to mitigate the impacts of rising temperatures.")
                        st.info("Implement water conservation practices to prepare for potential rainfall variability.")
                        st.info("Monitor weather patterns closely and adjust planting schedules accordingly.")
                    
                    elif scenario_type == "Water Stress":
                        st.info("Implement efficient irrigation systems like drip irrigation to optimize water usage.")
                        st.info("Consider drought-resistant crop varieties if water stress is a recurring issue.")
                        st.info("Investigate water harvesting techniques to capture rainfall during wet periods.")
                    
                    elif scenario_type == "Nutrient Optimization":
                        optimal_scenario = scenario_df.loc[scenario_df['yield'].idxmax()]
                        optimal_name = optimal_scenario['name'].split(':')[0]
                        
                        st.info(f"The '{optimal_name}' nutrient profile shows the best results. Consider adjusting your fertilization strategy accordingly.")
                        st.info("Implement soil testing to monitor nutrient levels throughout the growing season.")
                        st.info("Consider precision agriculture techniques for targeted nutrient application.")
                    
                    elif scenario_type == "Pest Pressure":
                        st.info("Implement Integrated Pest Management (IPM) practices to reduce potential pest damage.")
                        st.info("Monitor fields regularly for early signs of pest infestation.")
                        st.info("Consider investing in pest-resistant crop varieties.")

if __name__ == "__main__":
    app()
