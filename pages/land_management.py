import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import folium
from streamlit_folium import folium_static
import sys
import os

# Add parent directory to path to import utils
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.data_loader import get_default_locations
from utils.data_processor import analyze_crop_suitability

def app():
    st.title("Land Management")
    st.write("Manage and analyze agricultural lands.")
    
    # Tabs for different land management functions
    tab1, tab2, tab3, tab4 = st.tabs(["Land Registry", "Land Analysis", "Geographic View", "Land Planning"])
    
    with tab1:
        st.subheader("Land Registry")
        
        # Land registration form
        with st.form("land_registration_form"):
            st.write("Register a new land plot")
            
            col1, col2 = st.columns(2)
            
            with col1:
                land_name = st.text_input("Land Name/ID")
                owner_name = st.text_input("Owner Name")
                land_size = st.number_input("Size (hectares)", min_value=0.1, value=1.0)
            
            with col2:
                land_type = st.selectbox("Land Type", ["Agricultural", "Commercial", "Residential", "Mixed Use"])
                current_usage = st.selectbox("Current Usage", ["Cultivated", "Fallow", "Unused", "Other"])
                location = st.selectbox("Location", ["Western", "Central", "Southern", "Northern", "Eastern", "North-Western", "North-Central", "Uva", "Sabaragamuwa", "Other"])
            
            soil_type = st.selectbox("Soil Type", ["Clay", "Silt", "Sandy", "Peaty", "Chalky", "Loamy"])
            additional_notes = st.text_area("Additional Notes")
            
            submit_land = st.form_submit_button("Register Land")
        
        if submit_land:
            # In a real app, this would save to a database
            if land_name and owner_name and location:
                st.success(f"Land '{land_name}' registered successfully!")
                
                # Store in session state
                if 'registered_lands' not in st.session_state:
                    st.session_state.registered_lands = []
                
                # Add new land to the list
                st.session_state.registered_lands.append({
                    "id": f"L{len(st.session_state.registered_lands) + 1:03d}",
                    "name": land_name,
                    "owner": owner_name,
                    "size": land_size,
                    "type": land_type,
                    "usage": current_usage,
                    "location": location,
                    "soil_type": soil_type,
                    "notes": additional_notes
                })
                
                # Display the registered land info
                st.subheader("Registered Land Details")
                land_data = {
                    "Land Name": land_name,
                    "Owner": owner_name,
                    "Size": f"{land_size} hectares",
                    "Type": land_type,
                    "Usage": current_usage,
                    "Location": location,
                    "Soil Type": soil_type,
                    "Notes": additional_notes
                }
                
                for key, value in land_data.items():
                    st.write(f"**{key}:** {value}")
            else:
                st.error("Please fill in the required fields: Land Name, Owner Name, and Location.")
        
        # View registered lands
        if 'registered_lands' in st.session_state and st.session_state.registered_lands:
            st.subheader("Registered Lands")
            lands_df = pd.DataFrame(st.session_state.registered_lands)
            st.dataframe(lands_df)
        else:
            # Sample lands for the MVP
            st.subheader("Sample Lands")
            sample_lands = [
                {"id": "L001", "name": "Colombo Farm", "size": 15.3, "type": "Agricultural", "owner": "Sunil Fernando", "location": "Western", "soil_type": "Loamy", "usage": "Cultivated"},
                {"id": "L002", "name": "Nuwara Eliya Valley", "size": 8.7, "type": "Agricultural", "owner": "Maria Perera", "location": "Central", "usage": "Cultivated", "soil_type": "Clay"},
                {"id": "L003", "name": "Matara Farm", "size": 12.0, "type": "Agricultural", "owner": "Robert Fernando", "location": "Southern", "usage": "Fallow", "soil_type": "Sandy"}
            ]
            
            # Store sample lands in session state if not already present
            if 'registered_lands' not in st.session_state:
                st.session_state.registered_lands = sample_lands
            
            # Display lands in a table
            land_df = pd.DataFrame(sample_lands)
            st.dataframe(land_df)
    
    with tab2:
        st.subheader("Land Analysis")
        
        # Get lands from session state or use sample lands
        lands = st.session_state.registered_lands if 'registered_lands' in st.session_state else [
            {"id": "L001", "name": "Anuradhapura Farm", "size": 15.3, "type": "Agricultural", "owner": "Sunil Perera", "location": "North-Central", "soil_type": "Loamy", "usage": "Cultivated"},
            {"id": "L002", "name": "Kandy Valley", "size": 8.7, "type": "Agricultural", "owner": "Maria Dias", "location": "Central", "usage": "Cultivated", "soil_type": "Clay"},
            {"id": "L003", "name": "Matara Farm", "size": 12.0, "type": "Agricultural", "owner": "Ranjith Silva", "location": "Southern", "usage": "Fallow", "soil_type": "Sandy"}
        ]
        
        # Display lands in a table
        land_df = pd.DataFrame(lands)
        st.dataframe(land_df)
        
        # Analysis options
        selected_land = st.selectbox("Select Land for Analysis", [land["name"] for land in lands])
        
        # Find the selected land
        selected_land_data = next((land for land in lands if land["name"] == selected_land), None)
        
        if selected_land_data:
            analysis_type = st.selectbox(
                "Analysis Type",
                ["Soil Quality", "Crop Suitability", "Yield Potential", "Resource Requirements"]
            )
            
            if st.button("Analyze Selected Land"):
                st.info(f"Analyzing {selected_land}...")
                
                if analysis_type == "Soil Quality":
                    # Soil quality analysis
                    soil_type = selected_land_data.get("soil_type", "Unknown")
                    
                    # Create soil quality metrics based on soil type
                    if soil_type == "Loamy":
                        quality_score = 85
                        water_retention = 80
                        nutrient_content = 90
                        drainage = 85
                    elif soil_type == "Clay":
                        quality_score = 75
                        water_retention = 95
                        nutrient_content = 85
                        drainage = 60
                    elif soil_type == "Sandy":
                        quality_score = 65
                        water_retention = 50
                        nutrient_content = 60
                        drainage = 95
                    elif soil_type == "Silt":
                        quality_score = 80
                        water_retention = 85
                        nutrient_content = 80
                        drainage = 70
                    elif soil_type == "Peaty":
                        quality_score = 70
                        water_retention = 90
                        nutrient_content = 75
                        drainage = 65
                    elif soil_type == "Chalky":
                        quality_score = 60
                        water_retention = 55
                        nutrient_content = 65
                        drainage = 80
                    else:
                        quality_score = 70
                        water_retention = 70
                        nutrient_content = 70
                        drainage = 70
                    
                    # Display soil quality metrics
                    st.subheader("Soil Quality Analysis")
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.metric("Overall Soil Quality", f"{quality_score}/100")
                        st.metric("Water Retention", f"{water_retention}/100")
                    
                    with col2:
                        st.metric("Nutrient Content", f"{nutrient_content}/100")
                        st.metric("Drainage", f"{drainage}/100")
                    
                    # Create radar chart for soil properties
                    categories = ['Water Retention', 'Nutrient Content', 'Drainage', 'Aeration', 'pH Balance']
                    
                    # Generate additional metrics
                    aeration = 100 - water_retention + 10  # Inverse of water retention with offset
                    ph_balance = np.random.randint(65, 95)  # Random pH balance score
                    
                    values = [water_retention, nutrient_content, drainage, aeration, ph_balance]
                    
                    fig = go.Figure()
                    
                    fig.add_trace(go.Scatterpolar(
                        r=values,
                        theta=categories,
                        fill='toself',
                        name='Soil Properties'
                    ))
                    
                    fig.update_layout(
                        polar=dict(
                            radialaxis=dict(
                                visible=True,
                                range=[0, 100]
                            )),
                        showlegend=False,
                        title="Soil Properties Radar Chart"
                    )
                    
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # Recommendations based on soil type
                    st.subheader("Recommendations")
                    
                    if soil_type == "Loamy":
                        st.success("Loamy soil is excellent for most crops! Consider these tips:")
                        st.info("• Maintain organic matter through regular addition of compost")
                        st.info("• Practice crop rotation to maintain soil health")
                        st.info("• Monitor nutrient levels annually")
                    elif soil_type == "Clay":
                        st.warning("Clay soil retains water and nutrients well but has drainage issues:")
                        st.info("• Improve drainage with organic matter and avoid overwatering")
                        st.info("• Consider raised beds for better drainage")
                        st.info("• Add gypsum to improve soil structure")
                    elif soil_type == "Sandy":
                        st.warning("Sandy soil drains well but doesn't retain water or nutrients:")
                        st.info("• Add organic matter to improve water and nutrient retention")
                        st.info("• Use mulch to reduce evaporation")
                        st.info("• Consider drip irrigation for efficient water use")
                    else:
                        st.info("• Conduct a detailed soil test for specific recommendations")
                        st.info("• Add organic matter to improve overall soil quality")
                        st.info("• Consider cover crops to improve soil health")
                
                elif analysis_type == "Crop Suitability":
                    # Crop suitability analysis
                    soil_type = selected_land_data.get("soil_type", "Loamy")
                    location = selected_land_data.get("location", "Western")
                    
                    # Get weather data for location (simplified for MVP)
                    weather_data = {
                        "Western": {"temperature": 28, "rainfall": 2400},
                        "Central": {"temperature": 24, "rainfall": 2000},
                        "Southern": {"temperature": 27, "rainfall": 2300},
                        "Northern": {"temperature": 29, "rainfall": 1200},
                        "Eastern": {"temperature": 30, "rainfall": 1500},
                        "North-Western": {"temperature": 27, "rainfall": 1900},
                        "North-Central": {"temperature": 29, "rainfall": 1300},
                        "Uva": {"temperature": 23, "rainfall": 1800},
                        "Sabaragamuwa": {"temperature": 25, "rainfall": 2500}
                    }
                    
                    # Get weather data for the location or use default
                    loc_weather = weather_data.get(location, {"temperature": 28, "rainfall": 1000})
                    
                    # Create location data for crop suitability analysis
                    location_data = {
                        "soil_type": soil_type,
                        "temperature": loc_weather["temperature"],
                        "rainfall": loc_weather["rainfall"]
                    }
                    
                    # Analyze suitability for different crops
                    crops = ["Rice", "Wheat", "Corn", "Potato", "Tomato", "Cotton"]
                    suitability_results = []
                    
                    for crop in crops:
                        suitability = analyze_crop_suitability(location_data, crop)
                        suitability_results.append({
                            "crop": crop,
                            "suitability_score": suitability["suitability_score"],
                            "recommendations": suitability["recommendations"]
                        })
                    
                    # Sort by suitability score
                    suitability_results.sort(key=lambda x: x["suitability_score"], reverse=True)
                    
                    # Display results
                    st.subheader("Crop Suitability Analysis")
                    
                    # Create bar chart
                    suitability_df = pd.DataFrame(suitability_results)
                    
                    fig = px.bar(
                        suitability_df,
                        x="crop",
                        y="suitability_score",
                        title="Crop Suitability Scores",
                        color="suitability_score",
                        color_continuous_scale=px.colors.sequential.Viridis
                    )
                    
                    fig.update_layout(
                        xaxis_title="Crop",
                        yaxis_title="Suitability Score (%)",
                        yaxis=dict(range=[0, 100])
                    )
                    
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # Display top 3 most suitable crops with recommendations
                    st.subheader("Top Crop Recommendations")
                    
                    for i, result in enumerate(suitability_results[:3]):
                        st.markdown(f"### {i+1}. {result['crop']} - {result['suitability_score']}%")
                        
                        if result["recommendations"]:
                            for rec in result["recommendations"]:
                                st.info(rec)
                        else:
                            st.success(f"{result['crop']} is well-suited to the conditions of this land.")
                
                elif analysis_type == "Yield Potential":
                    # Yield potential analysis
                    soil_type = selected_land_data.get("soil_type", "Loamy")
                    land_size = selected_land_data.get("size", 1.0)
                    
                    # Base yield potential by crop and soil type (tons/hectare)
                    yield_potentials = {
                        "Rice": {"Loamy": 4.5, "Clay": 5.0, "Sandy": 3.5, "Silt": 4.2, "Peaty": 3.8, "Chalky": 3.2},
                        "Wheat": {"Loamy": 3.8, "Clay": 3.5, "Sandy": 2.8, "Silt": 3.6, "Peaty": 3.0, "Chalky": 2.7},
                        "Corn": {"Loamy": 9.5, "Clay": 8.8, "Sandy": 7.5, "Silt": 9.0, "Peaty": 8.0, "Chalky": 7.0},
                        "Potato": {"Loamy": 28.0, "Clay": 24.0, "Sandy": 26.0, "Silt": 25.0, "Peaty": 23.0, "Chalky": 20.0},
                        "Tomato": {"Loamy": 35.0, "Clay": 30.0, "Sandy": 32.0, "Silt": 33.0, "Peaty": 28.0, "Chalky": 25.0},
                        "Cotton": {"Loamy": 3.0, "Clay": 2.8, "Sandy": 2.5, "Silt": 2.7, "Peaty": 2.3, "Chalky": 2.0}
                    }
                    
                    # Calculate yield potential for each crop based on soil type
                    yield_results = []
                    
                    for crop, soils in yield_potentials.items():
                        # Get yield potential for this crop and soil
                        base_yield = soils.get(soil_type, soils["Loamy"])
                        
                        # Add some variation
                        yield_range_low = base_yield * 0.9
                        yield_range_high = base_yield * 1.1
                        
                        # Calculate total production
                        total_production_low = yield_range_low * land_size
                        total_production_high = yield_range_high * land_size
                        
                        yield_results.append({
                            "crop": crop,
                            "yield_low": yield_range_low,
                            "yield_high": yield_range_high,
                            "total_low": total_production_low,
                            "total_high": total_production_high
                        })
                    
                    # Display results
                    st.subheader("Yield Potential Analysis")
                    
                    # Create a dataframe for display
                    display_df = pd.DataFrame({
                        "Crop": [r["crop"] for r in yield_results],
                        "Yield Range (tons/ha)": [f"{r['yield_low']:.1f} - {r['yield_high']:.1f}" for r in yield_results],
                        "Total Production (tons)": [f"{r['total_low']:.1f} - {r['total_high']:.1f}" for r in yield_results]
                    })
                    
                    st.dataframe(display_df)
                    
                    # Create comparison chart
                    fig = go.Figure()
                    
                    crops = [r["crop"] for r in yield_results]
                    
                    # Add bars for each yield range
                    fig.add_trace(go.Bar(
                        name="Minimum Yield",
                        x=crops,
                        y=[r["yield_low"] for r in yield_results],
                        marker_color="#1E88E5"
                    ))
                    
                    fig.add_trace(go.Bar(
                        name="Maximum Yield",
                        x=crops,
                        y=[r["yield_high"] - r["yield_low"] for r in yield_results],
                        base=[r["yield_low"] for r in yield_results],
                        marker_color="#4CAF50"
                    ))
                    
                    fig.update_layout(
                        title="Yield Potential by Crop",
                        xaxis_title="Crop",
                        yaxis_title="Yield (tons/hectare)",
                        barmode="stack"
                    )
                    
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # Additional insights
                    st.subheader("Yield Insights")
                    
                    # Find highest yielding crop
                    highest_yield = max(yield_results, key=lambda x: x["yield_high"])
                    highest_total = max(yield_results, key=lambda x: x["total_high"])
                    
                    st.info(f"**Highest Yield Potential:** {highest_yield['crop']} with up to {highest_yield['yield_high']:.1f} tons/ha")
                    st.info(f"**Highest Total Production:** {highest_total['crop']} with up to {highest_total['total_high']:.1f} tons on this land")
                    
                    # Market value estimate (simplified)
                    market_prices = {
                        "Rice": 400,
                        "Wheat": 350,
                        "Corn": 300,
                        "Potato": 200,
                        "Tomato": 350,
                        "Cotton": 800
                    }
                    
                    # Calculate potential revenue
                    revenue_results = []
                    
                    for r in yield_results:
                        crop = r["crop"]
                        price = market_prices.get(crop, 300)  # Default price if not found
                        revenue_low = r["total_low"] * price
                        revenue_high = r["total_high"] * price
                        
                        revenue_results.append({
                            "crop": crop,
                            "revenue_low": revenue_low,
                            "revenue_high": revenue_high
                        })
                    
                    # Find highest revenue crop
                    highest_revenue = max(revenue_results, key=lambda x: x["revenue_high"])
                    
                    st.success(f"**Highest Revenue Potential:** {highest_revenue['crop']} with estimated revenue of ${highest_revenue['revenue_high']:,.0f}")
                
                elif analysis_type == "Resource Requirements":
                    # Resource requirements analysis
                    land_size = selected_land_data.get("size", 1.0)
                    
                    # Create form for crop selection
                    crop_for_resources = st.selectbox(
                        "Select Crop for Resource Analysis",
                        ["Rice", "Wheat", "Corn", "Potato", "Tomato", "Cotton"]
                    )
                    
                    # Base resource requirements per hectare
                    resource_requirements = {
                        "Rice": {
                            "water_liters_per_day": 55000,
                            "fertilizer_kg": 350,
                            "seeds_kg": 60,
                            "labor_hours": 250,
                            "machinery_hours": 40
                        },
                        "Wheat": {
                            "water_liters_per_day": 45000,
                            "fertilizer_kg": 250,
                            "seeds_kg": 120,
                            "labor_hours": 200,
                            "machinery_hours": 35
                        },
                        "Corn": {
                            "water_liters_per_day": 50000,
                            "fertilizer_kg": 300,
                            "seeds_kg": 25,
                            "labor_hours": 220,
                            "machinery_hours": 38
                        },
                        "Potato": {
                            "water_liters_per_day": 40000,
                            "fertilizer_kg": 400,
                            "seeds_kg": 2000,
                            "labor_hours": 300,
                            "machinery_hours": 45
                        },
                        "Tomato": {
                            "water_liters_per_day": 45000,
                            "fertilizer_kg": 350,
                            "seeds_kg": 0.3,
                            "labor_hours": 350,
                            "machinery_hours": 30
                        },
                        "Cotton": {
                            "water_liters_per_day": 55000,
                            "fertilizer_kg": 250,
                            "seeds_kg": 15,
                            "labor_hours": 280,
                            "machinery_hours": 42
                        }
                    }
                    
                    # Get resource requirements for selected crop
                    resources = resource_requirements.get(crop_for_resources, resource_requirements["Rice"])
                    
                    # Calculate total requirements
                    total_resources = {k: v * land_size for k, v in resources.items()}
                    
                    # Add some derived calculations
                    total_resources["water_liters_per_season"] = total_resources["water_liters_per_day"] * 90  # Assuming 90 days season
                    
                    # Estimate costs (simplified)
                    costs = {
                        "water_cost": total_resources["water_liters_per_season"] / 1000 * 0.5,  # $0.5 per cubic meter
                        "fertilizer_cost": total_resources["fertilizer_kg"] * 0.8,  # $0.8 per kg
                        "seeds_cost": total_resources["seeds_kg"] * resources.get("seed_cost_per_kg", 5),  # Default $5 per kg
                        "labor_cost": total_resources["labor_hours"] * 10,  # $10 per hour
                        "machinery_cost": total_resources["machinery_hours"] * 50,  # $50 per hour
                    }
                    
                    total_resources["total_cost"] = sum(costs.values())
                    
                    # Display results
                    st.subheader(f"Resource Requirements for {crop_for_resources}")
                    
                    # Main resources
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.metric("Water", f"{total_resources['water_liters_per_day']:,.0f} L/day")
                        st.metric("Water (Season)", f"{total_resources['water_liters_per_season']:,.0f} L")
                        st.metric("Fertilizer", f"{total_resources['fertilizer_kg']:,.0f} kg")
                    
                    with col2:
                        st.metric("Seeds", f"{total_resources['seeds_kg']:,.1f} kg")
                        st.metric("Labor", f"{total_resources['labor_hours']:,.0f} hours")
                        st.metric("Machinery", f"{total_resources['machinery_hours']:,.0f} hours")
                    
                    # Cost breakdown
                    st.subheader("Cost Breakdown")
                    
                    # Create data for pie chart
                    cost_labels = ["Water", "Fertilizer", "Seeds", "Labor", "Machinery"]
                    cost_values = [costs["water_cost"], costs["fertilizer_cost"], costs["seeds_cost"], costs["labor_cost"], costs["machinery_cost"]]
                    
                    fig = px.pie(
                        names=cost_labels,
                        values=cost_values,
                        title="Cost Distribution"
                    )
                    
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # Total cost
                    st.metric("Total Estimated Cost", f"${total_resources['total_cost']:,.2f}")
                    st.metric("Cost per Hectare", f"${total_resources['total_cost']/land_size:,.2f}/ha")
    
    with tab3:
        st.subheader("Geographic View")
        
        # Display a map of lands
        # Get default locations
        default_locations = get_default_locations()
        
        # Create a map centered at a default location
        map_center = [7.8731, 80.7718]  # Center of Sri Lanka
        m = folium.Map(location=map_center, zoom_start=5)
        
        # Get lands from session state or use sample lands
        lands = st.session_state.registered_lands if 'registered_lands' in st.session_state else [
            {"id": "L001", "name": "Anuradhapura Farm", "size": 15.3, "type": "Agricultural", "owner": "Sunil Perera", "location": "North-Central", "soil_type": "Loamy", "usage": "Cultivated"},
            {"id": "L002", "name": "Kandy Valley", "size": 8.7, "type": "Agricultural", "owner": "Maria Dias", "location": "Central", "usage": "Cultivated", "soil_type": "Clay"},
            {"id": "L003", "name": "Matara Farm", "size": 12.0, "type": "Agricultural", "owner": "Ranjith Silva", "location": "Southern", "usage": "Fallow", "soil_type": "Sandy"}
        ]
        
        # Create a marker cluster
        marker_cluster = folium.plugins.MarkerCluster().add_to(m)
        
        # Add markers for each land
        for land in lands:
            location_name = land.get("location", "Unknown")
            
            # Get coordinates for the location
            location_coords = default_locations.get(location_name, {"lat": 7.8731, "lon": 80.7718})
            
            # Add some randomness to prevent exact overlapping
            lat = location_coords["lat"] + np.random.uniform(-0.5, 0.5, 1)[0]
            lon = location_coords["lon"] + np.random.uniform(-0.5, 0.5, 1)[0]
            
            # Create popup content
            popup_html = f"""
            <b>Name:</b> {land.get('name', 'Unknown')}<br>
            <b>Owner:</b> {land.get('owner', 'Unknown')}<br>
            <b>Size:</b> {land.get('size', 0):.1f} hectares<br>
            <b>Type:</b> {land.get('type', 'Unknown')}<br>
            <b>Soil:</b> {land.get('soil_type', 'Unknown')}<br>
            <b>Usage:</b> {land.get('usage', 'Unknown')}<br>
            """
            
            # Determine icon color based on land type
            if land.get("type") == "Agricultural":
                icon_color = "green"
            elif land.get("type") == "Commercial":
                icon_color = "red"
            elif land.get("type") == "Residential":
                icon_color = "blue"
            else:
                icon_color = "gray"
            
            # Add marker
            folium.Marker(
                location=[lat, lon],
                popup=folium.Popup(popup_html, max_width=300),
                tooltip=land.get("name", "Land"),
                icon=folium.Icon(color=icon_color, icon="leaf" if land.get("type") == "Agricultural" else "home")
            ).add_to(marker_cluster)
        
        # Display the map
        folium_static(m)
        
        st.info("Click on markers to view land details.")
        
        # Option to search for a specific location
        st.subheader("Search Location")
        
        search_location = st.selectbox(
            "Search for a location", 
            ["Western", "Central", "Southern", "Northern", "Eastern", "North-Western", "North-Central", "Uva", "Sabaragamuwa"]
        )
        
        if st.button("Go to Location"):
            # Get coordinates for the location
            location_coords = default_locations.get(search_location, {"lat": 7.8731, "lon": 80.7718})
            
            # Create a new map centered at the selected location
            m2 = folium.Map(location=[location_coords["lat"], location_coords["lon"]], zoom_start=7)
            
            # Add markers for lands in this location
            lands_in_location = [land for land in lands if land.get("location") == search_location]
            
            if lands_in_location:
                for land in lands_in_location:
                    # Add some randomness to prevent exact overlapping
                    lat = location_coords["lat"] + np.random.uniform(-0.3, 0.3, 1)[0]
                    lon = location_coords["lon"] + np.random.uniform(-0.3, 0.3, 1)[0]
                    
                    # Create popup content
                    popup_html = f"""
                    <b>Name:</b> {land.get('name', 'Unknown')}<br>
                    <b>Owner:</b> {land.get('owner', 'Unknown')}<br>
                    <b>Size:</b> {land.get('size', 0):.1f} hectares<br>
                    <b>Type:</b> {land.get('type', 'Unknown')}<br>
                    <b>Soil:</b> {land.get('soil_type', 'Unknown')}<br>
                    <b>Usage:</b> {land.get('usage', 'Unknown')}<br>
                    """
                    
                    # Add marker
                    folium.Marker(
                        location=[lat, lon],
                        popup=folium.Popup(popup_html, max_width=300),
                        tooltip=land.get("name", "Land"),
                        icon=folium.Icon(color="green", icon="leaf")
                    ).add_to(m2)
                
                st.success(f"Found {len(lands_in_location)} lands in {search_location}")
            else:
                # Just show the location
                folium.Marker(
                    location=[location_coords["lat"], location_coords["lon"]],
                    tooltip=search_location,
                    icon=folium.Icon(color="blue", icon="info-sign")
                ).add_to(m2)
                
                st.info(f"No registered lands found in {search_location}")
            
            # Display the map
            folium_static(m2)
            
            # Show satellite imagery option
            st.info("For detailed satellite imagery, use external services like Google Earth or Sentinel Hub.")
    
    with tab4:
        st.subheader("Land Planning")
        st.write("Plan and optimize land usage for different crops.")
        
        # Get lands from session state or use sample lands
        lands = st.session_state.registered_lands if 'registered_lands' in st.session_state else [
            {"id": "L001", "name": "Anuradhapura Farm", "size": 15.3, "type": "Agricultural", "owner": "Sunil Perera", "location": "North-Central", "soil_type": "Loamy", "usage": "Cultivated"},
            {"id": "L002", "name": "Kandy Valley", "size": 8.7, "type": "Agricultural", "owner": "Maria Dias", "location": "Central", "usage": "Cultivated", "soil_type": "Clay"},
            {"id": "L003", "name": "Matara Farm", "size": 12.0, "type": "Agricultural", "owner": "Ranjith Silva", "location": "Southern", "usage": "Fallow", "soil_type": "Sandy"}
        ]
        
        # Land planning form
        with st.form("land_planning_form"):
            st.write("Create a land usage plan")
            
            # Select land
            selected_land_for_planning = st.selectbox(
                "Select Land",
                [land["name"] for land in lands],
                key="plan_land"
            )
            
            # Find the selected land
            selected_land_data = next((land for land in lands if land["name"] == selected_land_for_planning), None)
            
            if selected_land_data:
                land_size = selected_land_data.get("size", 1.0)
                
                st.write(f"Land Size: {land_size:.1f} hectares")
                
                # Crop allocation
                st.subheader("Crop Allocation")
                st.write("Allocate land area to different crops")
                
                # Create columns for crops
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    rice_area = st.slider("Rice (hectares)", 0.0, land_size, 0.0, 0.1)
                    wheat_area = st.slider("Wheat (hectares)", 0.0, land_size - rice_area, 0.0, 0.1)
                
                with col2:
                    corn_area = st.slider("Corn (hectares)", 0.0, land_size - rice_area - wheat_area, 0.0, 0.1)
                    potato_area = st.slider("Potato (hectares)", 0.0, land_size - rice_area - wheat_area - corn_area, 0.0, 0.1)
                
                with col3:
                    tomato_area = st.slider("Tomato (hectares)", 0.0, land_size - rice_area - wheat_area - corn_area - potato_area, 0.0, 0.1)
                    cotton_area = st.slider("Cotton (hectares)", 0.0, land_size - rice_area - wheat_area - corn_area - potato_area - tomato_area, 0.0, 0.1)
                
                # Calculate remaining area
                remaining_area = land_size - rice_area - wheat_area - corn_area - potato_area - tomato_area - cotton_area
                
                st.info(f"Remaining Unallocated Area: {remaining_area:.1f} hectares")
                
                # Seasonal planning
                st.subheader("Seasonal Planning")
                
                planning_approach = st.selectbox(
                    "Planning Approach",
                    ["Year-round Cultivation", "Seasonal Rotation", "Intercropping"]
                )
                
                # Additional planning parameters
                if planning_approach == "Seasonal Rotation":
                    st.write("Select crops for each season")
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        kharif_crop = st.selectbox("Kharif Season (Jun-Oct)", ["Rice", "Cotton", "Corn"])
                        rabi_crop = st.selectbox("Rabi Season (Nov-Mar)", ["Wheat", "Potato", "Tomato"])
                    
                    with col2:
                        zaid_crop = st.selectbox("Zaid Season (Apr-Jun)", ["Vegetables", "Pulses", "Fodder"])
                        fallow_period = st.checkbox("Include fallow period for soil recovery")
                
                elif planning_approach == "Intercropping":
                    st.write("Select primary and secondary crops")
                    
                    primary_crop = st.selectbox("Primary Crop", ["Rice", "Wheat", "Corn", "Cotton"])
                    secondary_crop = st.selectbox("Secondary Crop", ["Pulses", "Oilseeds", "Vegetables"])
                    
                    row_ratio = st.selectbox("Row Ratio (Primary:Secondary)", ["2:1", "3:1", "4:1"])
            
            # Submit button
            submit_plan = st.form_submit_button("Create Land Plan")
        
        if submit_plan and selected_land_data:
            st.success(f"Land plan created for {selected_land_for_planning}!")
            
            # Create allocation data
            allocations = [
                {"crop": "Rice", "area": rice_area},
                {"crop": "Wheat", "area": wheat_area},
                {"crop": "Corn", "area": corn_area},
                {"crop": "Potato", "area": potato_area},
                {"crop": "Tomato", "area": tomato_area},
                {"crop": "Cotton", "area": cotton_area}
            ]
            
            # Filter out zero allocations
            allocations = [a for a in allocations if a["area"] > 0]
            
            if allocations:
                # Create a pie chart of allocations
                fig = px.pie(
                    names=[a["crop"] for a in allocations],
                    values=[a["area"] for a in allocations],
                    title="Land Allocation by Crop"
                )
                
                st.plotly_chart(fig, use_container_width=True)
                
                # Calculate yield and revenue estimates
                yield_estimates = []
                total_revenue = 0
                
                # Base yield per hectare and prices
                base_yields = {
                    "Rice": 4.5,
                    "Wheat": 3.2,
                    "Corn": 8.7,
                    "Potato": 25.3,
                    "Tomato": 32.1,
                    "Cotton": 2.8
                }
                
                prices = {
                    "Rice": 400,
                    "Wheat": 350,
                    "Corn": 300,
                    "Potato": 200,
                    "Tomato": 350,
                    "Cotton": 800
                }
                
                for allocation in allocations:
                    crop = allocation["crop"]
                    area = allocation["area"]
                    
                    # Calculate yield and revenue
                    base_yield = base_yields.get(crop, 4.0)
                    price = prices.get(crop, 300)
                    
                    # Adjust yield based on soil type
                    soil_type = selected_land_data.get("soil_type", "Loamy")
                    soil_multipliers = {
                        "Loamy": 1.0,
                        "Clay": 0.95,
                        "Sandy": 0.9,
                        "Silt": 0.98,
                        "Peaty": 0.92,
                        "Chalky": 0.85
                    }
                    soil_multiplier = soil_multipliers.get(soil_type, 1.0)
                    
                    # Calculate yield and revenue
                    yield_estimate = base_yield * soil_multiplier * area
                    revenue = yield_estimate * price
                    
                    yield_estimates.append({
                        "crop": crop,
                        "area": area,
                        "yield": yield_estimate,
                        "revenue": revenue
                    })
                    
                    total_revenue += revenue
                
                # Display estimates
                st.subheader("Yield and Revenue Estimates")
                
                # Create dataframe for display
                display_df = pd.DataFrame({
                    "Crop": [y["crop"] for y in yield_estimates],
                    "Area (ha)": [f"{y['area']:.1f}" for y in yield_estimates],
                    "Estimated Yield (tons)": [f"{y['yield']:.1f}" for y in yield_estimates],
                    "Estimated Revenue ($)": [f"${y['revenue']:,.0f}" for y in yield_estimates]
                })
                
                st.dataframe(display_df)
                
                # Show total revenue
                st.metric("Total Estimated Revenue", f"${total_revenue:,.0f}")
                
                # Display planning approach details
                st.subheader("Planning Approach Details")
                
                if planning_approach == "Year-round Cultivation":
                    st.write("Your selected crops will be cultivated throughout the year as appropriate for each crop's growing season.")
                    st.info("Ensure proper crop management practices including irrigation, fertilization, and pest control.")
                
                elif planning_approach == "Seasonal Rotation":
                    st.write(f"**Kharif Season (Jun-Oct):** {kharif_crop}")
                    st.write(f"**Rabi Season (Nov-Mar):** {rabi_crop}")
                    st.write(f"**Zaid Season (Apr-Jun):** {zaid_crop}")
                    
                    if fallow_period:
                        st.info("A fallow period will be included for soil recovery, which may reduce annual yield but improve long-term sustainability.")
                
                elif planning_approach == "Intercropping":
                    st.write(f"**Primary Crop:** {primary_crop}")
                    st.write(f"**Secondary Crop:** {secondary_crop}")
                    st.write(f"**Row Ratio:** {row_ratio}")
                    
                    st.info("Intercropping can improve land use efficiency and natural pest control, but requires careful management.")
                
                # Calendar visualization for seasonal planning
                if planning_approach == "Seasonal Rotation":
                    st.subheader("Seasonal Calendar")
                    
                    # Create data for calendar
                    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
                    
                    # Determine crop for each month
                    month_crops = []
                    
                    for month in months:
                        if month in ["Jun", "Jul", "Aug", "Sep", "Oct"]:
                            month_crops.append({"month": month, "crop": kharif_crop})
                        elif month in ["Nov", "Dec", "Jan", "Feb", "Mar"]:
                            month_crops.append({"month": month, "crop": rabi_crop})
                        else:  # Apr, May
                            month_crops.append({"month": month, "crop": zaid_crop})
                    
                    # Create dataframe
                    calendar_df = pd.DataFrame(month_crops)
                    
                    # Create heatmap-style calendar
                    crop_to_color = {
                        "Rice": "#81C784",
                        "Cotton": "#64B5F6",
                        "Corn": "#FFD54F",
                        "Wheat": "#FFB74D",
                        "Potato": "#A1887F",
                        "Tomato": "#E57373",
                        "Vegetables": "#AED581",
                        "Pulses": "#9575CD",
                        "Fodder": "#4DB6AC"
                    }
                    
                    # Create colors list
                    colors = [crop_to_color.get(row["crop"], "#BDBDBD") for _, row in calendar_df.iterrows()]
                    
                    # Create figure
                    fig = go.Figure()
                    
                    fig.add_trace(go.Bar(
                        x=calendar_df["month"],
                        y=[1] * len(calendar_df),
                        text=calendar_df["crop"],
                        textposition="inside",
                        marker_color=colors,
                        hoverinfo="text",
                        hovertext=[f"{row['month']}: {row['crop']}" for _, row in calendar_df.iterrows()]
                    ))
                    
                    fig.update_layout(
                        title="Annual Crop Calendar",
                        xaxis_title="Month",
                        yaxis_title="",
                        yaxis=dict(showticklabels=False),
                        height=300
                    )
                    
                    st.plotly_chart(fig, use_container_width=True)
            else:
                st.warning("No crops were allocated. Please allocate land to at least one crop.")

if __name__ == "__main__":
    app()
