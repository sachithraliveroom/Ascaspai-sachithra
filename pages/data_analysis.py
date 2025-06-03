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
from utils.data_loader import load_sample_data, get_weather_data, get_historical_data
from utils.data_processor import preprocess_data
from utils.ml_models import train_prediction_model
from utils.visualization import plot_historical_data, plot_time_series_forecast

def app():
    st.title("Data Analysis")
    st.write("Upload and analyze your agricultural data to gain insights.")
    
    # Create tabs for different data analysis functions
    tab1, tab2, tab3 = st.tabs(["Data Upload & Analysis", "Historical Analysis", "Advanced Analytics"])
    
    with tab1:
        st.subheader("Upload Data")
        data_file = st.file_uploader("Upload CSV or Excel file", type=["csv", "xlsx"])
        
        # Initialize df as None
        df = None
        
        if data_file is not None:
            try:
                # Load and display the data
                if data_file.name.endswith('.csv'):
                    df = pd.read_csv(data_file)
                else:
                    df = pd.read_excel(data_file)
                
                st.success(f"File uploaded successfully! {len(df)} records loaded.")
                
                # Display data preview
                st.subheader("Data Preview")
                st.dataframe(df.head())
                
                # Basic statistics
                st.subheader("Data Statistics")
                st.write(df.describe())
                
            except Exception as e:
                st.error(f"Error processing file: {str(e)}")
        else:
            # Option to use sample data
            if st.button("Use Sample Data"):
                df = load_sample_data()
                st.success("Sample data loaded successfully!")
                st.dataframe(df.head())
                st.session_state.processed_data = df
        
        # Only proceed if we have data
        if df is not None:
            # Data visualization options
            st.subheader("Data Visualization")
            
            viz_type = st.selectbox(
                "Select Visualization Type",
                ["Bar Chart", "Line Chart", "Scatter Plot", "Histogram", "Box Plot", "Correlation Heatmap"]
            )
            
            if len(df.columns) > 0:
                # Get numeric columns for visualization
                numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
                
                if viz_type in ["Bar Chart", "Line Chart", "Histogram", "Box Plot"]:
                    if numeric_cols:
                        col_to_plot = st.selectbox("Select Column to Plot", numeric_cols)
                        
                        if viz_type == "Bar Chart":
                            st.bar_chart(df[col_to_plot])
                        elif viz_type == "Line Chart":
                            st.line_chart(df[col_to_plot])
                        elif viz_type == "Histogram":
                            fig = px.histogram(df, x=col_to_plot)
                            st.plotly_chart(fig)
                        elif viz_type == "Box Plot":
                            fig = px.box(df, y=col_to_plot)
                            st.plotly_chart(fig)
                    else:
                        st.warning("No numeric columns available for plotting")
                        
                elif viz_type == "Scatter Plot":
                    if len(numeric_cols) >= 2:
                        col_x = st.selectbox("Select X-Axis Column", numeric_cols, index=0)
                        col_y = st.selectbox("Select Y-Axis Column", numeric_cols, index=min(1, len(numeric_cols)-1))
                        
                        fig = px.scatter(df, x=col_x, y=col_y)
                        st.plotly_chart(fig)
                    else:
                        st.warning("Need at least 2 numeric columns for a scatter plot")
                    
                elif viz_type == "Correlation Heatmap":
                    if len(numeric_cols) > 1:
                        corr = df[numeric_cols].corr()
                        fig = px.imshow(corr, text_auto=True, color_continuous_scale='viridis')
                        fig.update_layout(height=600)
                        st.plotly_chart(fig)
                    else:
                        st.warning("Need at least 2 numeric columns for a correlation heatmap")
            else:
                st.warning("No columns available for visualization")
            
            # Data processing options
            st.subheader("Data Processing")
            if st.button("Process Data for Prediction"):
                with st.spinner("Processing data..."):
                    processed_data = preprocess_data(df)
                    st.success("Data processed successfully!")
                    st.subheader("Processed Data Preview")
                    st.dataframe(processed_data.head())
                    
                    # Option to save processed data
                    if st.button("Use for Prediction"):
                        st.session_state.processed_data = processed_data
                        st.info("Data ready for prediction. Please go to the Crop Yield Prediction page to continue.")
            
            # Train model option
            st.subheader("Train Model")
            with st.form("train_model_form"):
                st.write("Train a prediction model on your data")
                
                target_col = st.selectbox("Target Column (Yield)", [col for col in df.columns if col in ['yield', 'production', 'crop_yield']] or df.columns.tolist())
                model_type = st.selectbox("Model Type", ["Random Forest", "Gradient Boosting", "Linear Regression", "SVR"])
                
                model_type_map = {
                    "Random Forest": "random_forest",
                    "Gradient Boosting": "gradient_boosting",
                    "Linear Regression": "linear",
                    "SVR": "svr"
                }
                
                submitted = st.form_submit_button("Train Model")
            
            if submitted:
                with st.spinner("Training model..."):
                    try:
                        # Process data for training
                        processed_data = preprocess_data(df)
                        
                        # Train model
                        model = train_prediction_model(processed_data, target_col, model_type_map[model_type])
                        
                        st.success(f"{model_type} model trained successfully!")
                        
                        # Store model in session state
                        if 'trained_models' not in st.session_state:
                            st.session_state.trained_models = {}
                        
                        st.session_state.trained_models[model_type] = model
                        
                        # Show importance of features if available
                        if hasattr(model, 'feature_importances_'):
                            st.subheader("Feature Importance")
                            features = processed_data.drop(target_col, axis=1).columns
                            importances = pd.DataFrame({
                                'Feature': features,
                                'Importance': model.feature_importances_
                            }).sort_values('Importance', ascending=False)
                            
                            fig = px.bar(
                                importances.head(10), 
                                x='Importance', 
                                y='Feature', 
                                orientation='h',
                                title='Top 10 Feature Importance'
                            )
                            st.plotly_chart(fig)
                    
                    except Exception as e:
                        st.error(f"Error training model: {str(e)}")
    
    with tab2:
        st.subheader("Historical Data Analysis")
        
        # Input form for historical data
        col1, col2 = st.columns(2)
        
        with col1:
            location = st.selectbox(
                "Location",
                ["Western", "Central", "Southern", "Northern", "Eastern", "North-Western", "North-Central", "Uva", "Sabaragamuwa"]
            )
            crop_type = st.selectbox(
                "Crop Type",
                ["Rice", "Wheat", "Corn", "Potato", "Tomato", "Cotton"]
            )
        
        with col2:
            start_date = st.date_input("Start Date", datetime.now() - timedelta(days=180))
            end_date = st.date_input("End Date", datetime.now())
        
        if st.button("Analyze Historical Data"):
            with st.spinner("Fetching historical data..."):
                # Get historical data
                historical_data = get_historical_data(
                    location,
                    crop_type,
                    start_date.strftime('%Y-%m-%d'),
                    end_date.strftime('%Y-%m-%d')
                )
                
                if isinstance(historical_data, tuple) and len(historical_data) == 2:
                    daily_data, monthly_data = historical_data
                else:
                    daily_data = historical_data
                    monthly_data = None
                
                if daily_data is not None and not isinstance(daily_data, (bool, int, float, str)):
                    st.success("Historical data loaded successfully!")
                    
                    # Display daily data
                    st.subheader("Daily Weather Data")
                    st.dataframe(daily_data.head() if hasattr(daily_data, 'head') else daily_data)
                    
                    # Visualization
                    st.subheader("Weather Patterns")
                    fig = plot_historical_data(daily_data, crop_type)
                    if fig:
                        st.plotly_chart(fig, use_container_width=True)
                    
                    # Display monthly yield data if available
                    if monthly_data is not None and not isinstance(monthly_data, (bool, int, float, str)) and hasattr(monthly_data, 'empty') and not monthly_data.empty:
                        st.subheader("Monthly Yield Data")
                        st.dataframe(monthly_data)
                        
                        # Yield trend
                        st.subheader("Yield Trend")
                        fig = px.line(
                            monthly_data, 
                            x='month', 
                            y='yield',
                            markers=True,
                            title=f"{crop_type} Yield Trend"
                        )
                        st.plotly_chart(fig, use_container_width=True)
                        
                        # Yield analysis
                        st.subheader("Yield Analysis")
                        
                        avg_yield = monthly_data['yield'].mean()
                        max_yield = monthly_data['yield'].max()
                        min_yield = monthly_data['yield'].min()
                        
                        col1, col2, col3 = st.columns(3)
                        col1.metric("Average Yield", f"{avg_yield:.2f} tons/ha")
                        col2.metric("Maximum Yield", f"{max_yield:.2f} tons/ha")
                        col3.metric("Minimum Yield", f"{min_yield:.2f} tons/ha")
                        
                        # Highlight best and worst months
                        best_month = monthly_data.loc[monthly_data['yield'].idxmax()]['month']
                        worst_month = monthly_data.loc[monthly_data['yield'].idxmin()]['month']
                        
                        st.info(f"Best performing month: **{best_month}** with yield of **{max_yield:.2f}** tons/ha")
                        st.warning(f"Worst performing month: **{worst_month}** with yield of **{min_yield:.2f}** tons/ha")
                else:
                    st.warning("No historical data available for the selected parameters.")
    
    with tab3:
        st.subheader("Advanced Analytics")
        
        # Options for advanced analytics
        analysis_type = st.selectbox(
            "Analysis Type",
            ["Correlation Analysis", "Time Series Forecasting", "Crop Suitability Analysis", "Yield Gap Analysis"]
        )
        
        if analysis_type == "Correlation Analysis":
            st.write("Analyze relationships between different agricultural factors and yield.")
            
            # Use sample data for the MVP
            sample_data = load_sample_data()
            
            if not sample_data.empty:
                # Calculate correlation with yield
                numeric_cols = sample_data.select_dtypes(include=[np.number]).columns
                correlations = sample_data[numeric_cols].corr()['yield'].sort_values(ascending=False)
                
                # Display correlations
                st.subheader("Factors Correlated with Yield")
                
                # Create a horizontal bar chart of correlations
                corr_df = pd.DataFrame({
                    'Factor': correlations.index,
                    'Correlation': correlations.values
                })
                
                # Remove yield itself from the chart
                corr_df = corr_df[corr_df['Factor'] != 'yield']
                
                fig = px.bar(
                    corr_df,
                    y='Factor',
                    x='Correlation',
                    orientation='h',
                    title='Correlation with Yield',
                    color='Correlation',
                    color_continuous_scale=px.colors.diverging.RdBu_r
                )
                
                fig.update_layout(height=500)
                st.plotly_chart(fig, use_container_width=True)
                
                # Analysis insights
                st.subheader("Insights")
                
                # Get top positive and negative factors
                top_positive = corr_df[corr_df['Correlation'] > 0].head(3)
                top_negative = corr_df[corr_df['Correlation'] < 0].head(3)
                
                if not top_positive.empty:
                    st.success("**Key Yield-Boosting Factors:**")
                    for i, row in top_positive.iterrows():
                        st.write(f"• **{row['Factor']}** - Correlation: {row['Correlation']:.2f}")
                
                if not top_negative.empty:
                    st.error("**Factors with Negative Impact on Yield:**")
                    for i, row in top_negative.iterrows():
                        st.write(f"• **{row['Factor']}** - Correlation: {row['Correlation']:.2f}")
                
                # Correlation matrix heatmap
                st.subheader("Correlation Matrix")
                # For a better approach, let's recalculate the full correlation matrix directly
                numeric_cols = sample_data.select_dtypes(include=[np.number]).columns
                correlation_matrix = sample_data[numeric_cols].corr()
                
                # Handle NaN values if any exist
                correlation_matrix = correlation_matrix.fillna(0)
                    
                fig = px.imshow(
                    correlation_matrix,
                    x=correlation_matrix.columns,
                    y=correlation_matrix.columns,
                    color_continuous_scale=px.colors.diverging.RdBu_r,
                    title='Correlation Matrix'
                )
                fig.update_layout(height=600)
                st.plotly_chart(fig, use_container_width=True)
        
        elif analysis_type == "Time Series Forecasting":
            st.write("Forecast future crop yields based on historical patterns.")
            
            # Input for time series analysis
            col1, col2 = st.columns(2)
            
            with col1:
                ts_crop = st.selectbox("Crop", ["Rice", "Wheat", "Corn", "Potato", "Tomato", "Cotton"], key="ts_crop")
                ts_location = st.selectbox("Location", ["Western", "Central", "Southern", "Northern", "Eastern", "North-Western", "North-Central", "Uva", "Sabaragamuwa"], key="ts_location")
            
            with col2:
                ts_period = st.slider("Historical Period (months)", 6, 36, 12)
                forecast_period = st.slider("Forecast Period (months)", 3, 12, 6)
            
            if st.button("Generate Forecast"):
                with st.spinner("Generating forecast..."):
                    # Calculate dates
                    end_date = datetime.now()
                    start_date = end_date - timedelta(days=30*ts_period)
                    
                    # Get historical data
                    historical_result = get_historical_data(
                        ts_location,
                        ts_crop,
                        start_date.strftime('%Y-%m-%d'),
                        end_date.strftime('%Y-%m-%d')
                    )
                    
                    # Check if we have monthly data
                    if isinstance(historical_result, tuple) and len(historical_result) == 2:
                        _, monthly_data = historical_result
                        
                        if not monthly_data.empty:
                            # Generate forecast (simple demo for MVP)
                            # In a real app, this would use actual time series forecasting
                            last_date = datetime.strptime(monthly_data['month'].iloc[-1], '%Y-%m')
                            last_yield = monthly_data['yield'].iloc[-1]
                            
                            # Generate future dates
                            future_dates = [(last_date + timedelta(days=30*i)).strftime('%Y-%m') for i in range(1, forecast_period+1)]
                            
                            # Generate forecast with some trend and randomness
                            trend = 0.05  # Slight upward trend
                            forecast_yields = [last_yield * (1 + trend * i + np.random.uniform(-0.1, 0.1)) for i in range(1, forecast_period+1)]
                            
                            # Calculate confidence intervals
                            upper_bounds = [y * 1.15 for y in forecast_yields]
                            lower_bounds = [y * 0.85 for y in forecast_yields]
                            
                            # Create forecast dataframe
                            forecast_df = pd.DataFrame({
                                'date': [datetime.strptime(d, '%Y-%m') for d in future_dates],
                                'month': future_dates,
                                'yield': forecast_yields,
                                'upper_bound': upper_bounds,
                                'lower_bound': lower_bounds
                            })
                            
                            # Prepare historical data for plotting
                            historical_plot_df = pd.DataFrame({
                                'date': [datetime.strptime(d, '%Y-%m') for d in monthly_data['month']],
                                'yield': monthly_data['yield']
                            })
                            
                            # Create visualization
                            st.subheader("Yield Forecast")
                            
                            # Create plot
                            fig = plot_time_series_forecast(historical_plot_df, forecast_df)
                            if fig:
                                st.plotly_chart(fig, use_container_width=True)
                            
                            # Display forecast data
                            st.subheader("Forecast Data")
                            display_forecast = pd.DataFrame({
                                'Month': forecast_df['month'],
                                'Predicted Yield (tons/ha)': np.round(forecast_df['yield'], 2),
                                'Lower Bound': np.round(forecast_df['lower_bound'], 2),
                                'Upper Bound': np.round(forecast_df['upper_bound'], 2)
                            })
                            st.dataframe(display_forecast)
                            
                            # Insights
                            st.subheader("Forecast Insights")
                            
                            avg_forecast = np.mean(forecast_yields)
                            max_forecast = np.max(forecast_yields)
                            min_forecast = np.min(forecast_yields)
                            
                            col1, col2, col3 = st.columns(3)
                            col1.metric("Average Projected Yield", f"{avg_forecast:.2f} tons/ha")
                            col2.metric("Maximum Projected Yield", f"{max_forecast:.2f} tons/ha")
                            col3.metric("Minimum Projected Yield", f"{min_forecast:.2f} tons/ha")
                            
                            # Trend analysis
                            if avg_forecast > last_yield:
                                st.success(f"The forecast indicates an **upward trend** with an average yield increase of {(avg_forecast/last_yield - 1)*100:.1f}%")
                            elif avg_forecast < last_yield:
                                st.warning(f"The forecast indicates a **downward trend** with an average yield decrease of {(1 - avg_forecast/last_yield)*100:.1f}%")
                            else:
                                st.info("The forecast indicates a **stable yield** with minimal change expected.")
                        else:
                            st.warning("Insufficient historical data for forecast.")
                    else:
                        st.warning("Monthly yield data not available for the selected parameters.")
        
        elif analysis_type == "Crop Suitability Analysis":
            st.write("Analyze which crops are most suitable for given conditions.")
            
            # Input parameters
            col1, col2 = st.columns(2)
            
            with col1:
                soil_type = st.selectbox("Soil Type", ["Clay", "Silt", "Sandy", "Peaty", "Chalky", "Loamy"])
                nitrogen = st.slider("Nitrogen Content (kg/ha)", 0, 200, 100, key="cs_n")
                phosphorus = st.slider("Phosphorus Content (kg/ha)", 0, 200, 50, key="cs_p")
                potassium = st.slider("Potassium Content (kg/ha)", 0, 200, 50, key="cs_k")
            
            with col2:
                temperature = st.slider("Average Temperature (°C)", 0.0, 40.0, 25.0, key="cs_temp")
                rainfall = st.slider("Annual Rainfall (mm)", 0, 3000, 1000, key="cs_rain")
                ph = st.slider("Soil pH", 3.0, 9.0, 6.5)
                location = st.text_input("Location", key="cs_location")
            
            if st.button("Analyze Crop Suitability"):
                with st.spinner("Analyzing crop suitability..."):
                    # Crops to analyze
                    crops = ["Rice", "Wheat", "Corn", "Potato", "Tomato", "Cotton"]
                    
                    # Generate suitability scores (for MVP this is simplified)
                    results = []
                    
                    for crop in crops:
                        # Prepare input data for each crop
                        input_data = pd.DataFrame({
                            'crop_type': [crop],
                            'soil_type': [soil_type],
                            'nitrogen': [nitrogen],
                            'phosphorus': [phosphorus],
                            'potassium': [potassium],
                            'temperature': [temperature],
                            'rainfall': [rainfall],
                            'ph': [ph],
                            'location': [location]
                        })
                        
                        # Calculate suitability (simplified for MVP)
                        suitability = calculate_crop_suitability(input_data)
                        
                        results.append({
                            'crop': crop,
                            'suitability_score': suitability['score'],
                            'recommendation': suitability['recommendation']
                        })
                    
                    # Create results dataframe
                    results_df = pd.DataFrame(results).sort_values('suitability_score', ascending=False)
                    
                    # Display results
                    st.success("Crop suitability analysis completed!")
                    
                    # Visualization
                    st.subheader("Crop Suitability Ranking")
                    
                    fig = px.bar(
                        results_df,
                        x='crop',
                        y='suitability_score',
                        title='Crop Suitability Scores',
                        color='suitability_score',
                        color_continuous_scale=px.colors.sequential.Viridis
                    )
                    
                    fig.update_layout(
                        xaxis_title="Crop",
                        yaxis_title="Suitability Score (%)",
                        yaxis=dict(range=[0, 100])
                    )
                    
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # Display recommendations
                    st.subheader("Recommendations")
                    
                    for i, row in results_df.head(3).iterrows():
                        score_color = "green" if row['suitability_score'] >= 75 else "orange" if row['suitability_score'] >= 50 else "red"
                        
                        st.markdown(f"### {i+1}. {row['crop']} - <span style='color:{score_color}'>{row['suitability_score']}%</span>", unsafe_allow_html=True)
                        st.markdown(f"**Recommendation:** {row['recommendation']}")
                        st.markdown("---")
        
        elif analysis_type == "Yield Gap Analysis":
            st.write("Compare actual yields to potential yields to identify improvement opportunities.")
            
            # Input parameters
            col1, col2 = st.columns(2)
            
            with col1:
                yg_crop = st.selectbox("Crop", ["Rice", "Wheat", "Corn", "Potato", "Tomato", "Cotton"], key="yg_crop")
                yg_location = st.selectbox("Location", ["Western", "Central", "Southern", "Northern", "Eastern", "North-Western", "North-Central", "Uva", "Sabaragamuwa"], key="yg_location")
            
            with col2:
                actual_yield = st.number_input("Actual Yield (tons/ha)", min_value=0.1, max_value=50.0, value=3.5)
                management_level = st.selectbox("Management Level", ["Basic", "Medium", "Advanced"])
            
            if st.button("Analyze Yield Gap"):
                with st.spinner("Analyzing yield gap..."):
                    # Calculate potential yield (simplified for MVP)
                    potential_yields = {
                        "Rice": {"Basic": 4.5, "Medium": 6.0, "Advanced": 7.5},
                        "Wheat": {"Basic": 3.0, "Medium": 4.5, "Advanced": 6.0},
                        "Corn": {"Basic": 5.0, "Medium": 8.0, "Advanced": 12.0},
                        "Potato": {"Basic": 20.0, "Medium": 30.0, "Advanced": 40.0},
                        "Tomato": {"Basic": 25.0, "Medium": 35.0, "Advanced": 45.0},
                        "Cotton": {"Basic": 2.0, "Medium": 3.0, "Advanced": 4.0}
                    }
                    
                    # Get potential yield for selected crop and management level
                    potential_yield = potential_yields.get(yg_crop, {}).get(management_level, 5.0)
                    
                    # Calculate yield gap
                    yield_gap = potential_yield - actual_yield
                    yield_gap_percentage = (yield_gap / potential_yield) * 100
                    
                    # Display results
                    st.success("Yield gap analysis completed!")
                    
                    # Metrics
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.metric("Actual Yield", f"{actual_yield:.2f} tons/ha")
                    
                    with col2:
                        st.metric("Potential Yield", f"{potential_yield:.2f} tons/ha")
                    
                    with col3:
                        st.metric("Yield Gap", f"{yield_gap:.2f} tons/ha", f"{yield_gap_percentage:.1f}%")
                    
                    # Visualization
                    st.subheader("Yield Gap Visualization")
                    
                    # Create data for the chart
                    data = pd.DataFrame({
                        'Category': ['Actual Yield', 'Yield Gap'],
                        'Value': [actual_yield, yield_gap]
                    })
                    
                    fig = px.bar(
                        data,
                        x='Category',
                        y='Value',
                        title='Actual Yield vs. Yield Gap',
                        color='Category',
                        color_discrete_map={'Actual Yield': '#4CAF50', 'Yield Gap': '#FF9800'}
                    )
                    
                    fig.add_shape(
                        type="line",
                        x0=-0.5,
                        x1=1.5,
                        y0=potential_yield,
                        y1=potential_yield,
                        line=dict(color="red", width=2, dash="dash"),
                        name="Potential Yield"
                    )
                    
                    fig.add_annotation(
                        x=0.5,
                        y=potential_yield + 0.5,
                        text=f"Potential Yield: {potential_yield} tons/ha",
                        showarrow=False,
                        font=dict(color="red")
                    )
                    
                    fig.update_layout(
                        xaxis_title="",
                        yaxis_title="Yield (tons/ha)"
                    )
                    
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # Recommendations
                    st.subheader("Recommendations to Close Yield Gap")
                    
                    if yield_gap_percentage <= 10:
                        st.success("Your yield is already close to the potential yield! Consider these fine-tuning options:")
                        recommendations = [
                            "Experiment with precision agriculture techniques",
                            "Consider investing in advanced technologies like drones for monitoring",
                            "Fine-tune irrigation timing for optimal water use efficiency"
                        ]
                    elif yield_gap_percentage <= 30:
                        st.warning("There is a moderate yield gap. Consider these improvements:")
                        recommendations = [
                            "Optimize fertilizer application timing and amounts",
                            "Implement improved pest and disease management",
                            "Evaluate seed quality and consider premium varieties",
                            "Review and adjust irrigation practices"
                        ]
                    else:
                        st.error("There is a significant yield gap. Focus on these fundamental improvements:")
                        recommendations = [
                            "Conduct comprehensive soil testing and address deficiencies",
                            "Implement basic water management systems",
                            "Address pest and disease pressures with integrated management",
                            "Consider basic mechanization for timely operations",
                            "Review and improve planting density and timing"
                        ]
                    
                    for rec in recommendations:
                        st.info(rec)

def calculate_crop_suitability(input_data):
    """
    Calculate crop suitability for given conditions (simplified for MVP)
    
    Args:
        input_data: DataFrame with crop and environmental data
    
    Returns:
        dict: Suitability score and recommendations
    """
    crop = input_data['crop_type'].iloc[0]
    soil = input_data['soil_type'].iloc[0]
    temp = input_data['temperature'].iloc[0]
    rain = input_data['rainfall'].iloc[0]
    
    # Optimal conditions (simplified)
    optimal_conditions = {
        "Rice": {
            "soil": ["Clay", "Loamy"],
            "temp_range": [22, 35],
            "rainfall": [1000, 2500]
        },
        "Wheat": {
            "soil": ["Loamy", "Clay"],
            "temp_range": [15, 24],
            "rainfall": [500, 1000]
        },
        "Corn": {
            "soil": ["Loamy", "Sandy"],
            "temp_range": [18, 32],
            "rainfall": [600, 1200]
        },
        "Potato": {
            "soil": ["Loamy", "Sandy"],
            "temp_range": [15, 25],
            "rainfall": [500, 1000]
        },
        "Tomato": {
            "soil": ["Loamy", "Sandy"],
            "temp_range": [20, 30],
            "rainfall": [600, 1200]
        },
        "Cotton": {
            "soil": ["Loamy", "Clay"],
            "temp_range": [20, 35],
            "rainfall": [700, 1500]
        }
    }
    
    # Default values if crop not found
    optimal = optimal_conditions.get(crop, {
        "soil": ["Loamy"],
        "temp_range": [20, 30],
        "rainfall": [800, 1500]
    })
    
    # Calculate scores for each factor
    soil_score = 100 if soil in optimal["soil"] else 60
    
    # Temperature score
    if optimal["temp_range"][0] <= temp <= optimal["temp_range"][1]:
        temp_score = 100
    else:
        distance = min(abs(temp - optimal["temp_range"][0]), abs(temp - optimal["temp_range"][1]))
        temp_score = max(0, 100 - (distance * 5))
    
    # Rainfall score
    if optimal["rainfall"][0] <= rain <= optimal["rainfall"][1]:
        rain_score = 100
    else:
        distance = min(abs(rain - optimal["rainfall"][0]), abs(rain - optimal["rainfall"][1]))
        rain_score = max(0, 100 - (distance * 0.1))
    
    # Overall score (weighted average)
    overall_score = int((soil_score * 0.3) + (temp_score * 0.4) + (rain_score * 0.3))
    
    # Generate recommendation
    if overall_score >= 80:
        recommendation = f"Excellent conditions for {crop} cultivation. Proceed with confidence."
    elif overall_score >= 60:
        recommendation = f"Good conditions for {crop}, but some factors could be improved."
    else:
        recommendation = f"Challenging conditions for {crop}. Consider alternative crops or significant soil/irrigation improvements."
    
    return {
        "score": overall_score,
        "recommendation": recommendation
    }

if __name__ == "__main__":
    app()
