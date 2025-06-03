import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import sys
import os
import json
import random
from streamlit_folium import folium_static
import folium

# Add parent directory to path to import utils
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.data_loader import get_default_locations

def app():
    st.title("Supply Chain Optimization")
    st.write("Track, optimize, and improve your agricultural supply chain from farm to market.")
    
    # Create tabs for different supply chain features
    tab1, tab2, tab3, tab4 = st.tabs(["Product Tracking", "Logistics Optimization", "Quality Control", "Analytics"])
    
    with tab1:
        render_product_tracking()
    
    with tab2:
        render_logistics_optimization()
    
    with tab3:
        render_quality_control()
    
    with tab4:
        render_supply_chain_analytics()

def render_product_tracking():
    st.subheader("Product Tracking System")
    st.write("Track agricultural products from farm to market with real-time updates.")
    
    # Sample product data for demonstration
    if 'tracked_products' not in st.session_state:
        st.session_state.tracked_products = [
            {
                "id": "PRD-001",
                "name": "Premium Rice",
                "origin": "Colombo Farm",
                "destination": "Colombo City Market",
                "quantity": "500 kg",
                "status": "In Transit",
                "current_location": "Distribution Center",
                "timestamp": "2025-04-27 08:15:00",
                "estimated_arrival": "2025-04-30 14:00:00",
                "journey": [
                    {"location": "Colombo Farm", "timestamp": "2025-04-25 09:00:00", "status": "Harvested"},
                    {"location": "Processing Facility", "timestamp": "2025-04-26 10:30:00", "status": "Processed"},
                    {"location": "Distribution Center", "timestamp": "2025-04-27 08:15:00", "status": "In Transit"},
                ]
            },
            {
                "id": "PRD-002",
                "name": "Organic Vegetables",
                "origin": "Nuwara Eliya Valley",
                "destination": "Kandy Market",
                "quantity": "300 kg",
                "status": "Delivered",
                "current_location": "Kandy Market",
                "timestamp": "2025-04-29 15:45:00",
                "estimated_arrival": "2025-04-29 14:00:00",
                "journey": [
                    {"location": "Nuwara Eliya Valley", "timestamp": "2025-04-27 07:30:00", "status": "Harvested"},
                    {"location": "Packing Facility", "timestamp": "2025-04-28 09:45:00", "status": "Packed"},
                    {"location": "In Transit", "timestamp": "2025-04-28 14:20:00", "status": "In Transit"},
                    {"location": "Kandy Market", "timestamp": "2025-04-29 15:45:00", "status": "Delivered"},
                ]
            },
            {
                "id": "PRD-003",
                "name": "Fresh Fruits",
                "origin": "Matara Farm",
                "destination": "Galle Market",
                "quantity": "450 kg",
                "status": "Processing",
                "current_location": "Packing Facility",
                "timestamp": "2025-04-29 11:30:00",
                "estimated_arrival": "2025-05-01 10:00:00",
                "journey": [
                    {"location": "Matara Farm", "timestamp": "2025-04-29 08:00:00", "status": "Harvested"},
                    {"location": "Packing Facility", "timestamp": "2025-04-29 11:30:00", "status": "Processing"},
                ]
            }
        ]
    
    # Product search and filtering
    search_col, filter_col = st.columns(2)
    
    with search_col:
        search_query = st.text_input("Search Products by ID or Name")
    
    with filter_col:
        status_filter = st.selectbox(
            "Filter by Status",
            ["All", "Harvested", "Processing", "In Transit", "Delivered"]
        )
    
    # Filter products based on search and filter criteria
    filtered_products = st.session_state.tracked_products
    
    if search_query:
        filtered_products = [p for p in filtered_products if search_query.lower() in p["id"].lower() or search_query.lower() in p["name"].lower()]
    
    if status_filter != "All":
        filtered_products = [p for p in filtered_products if p["status"] == status_filter]
    
    # Display filtered products
    if filtered_products:
        for product in filtered_products:
            with st.expander(f"{product['id']} - {product['name']} ({product['status']})"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**Origin:** {product['origin']}")
                    st.write(f"**Destination:** {product['destination']}")
                    st.write(f"**Quantity:** {product['quantity']}")
                    st.write(f"**Current Location:** {product['current_location']}")
                
                with col2:
                    st.write(f"**Status:** {product['status']}")
                    st.write(f"**Last Updated:** {product['timestamp']}")
                    st.write(f"**Estimated Arrival:** {product['estimated_arrival']}")
                
                # Journey timeline
                st.subheader("Journey Timeline")
                
                for step in product["journey"]:
                    st.info(f"**{step['location']}** - {step['timestamp']} - *{step['status']}*")
                
                # Map visualization of journey
                st.subheader("Journey Map")
                
                # Create a map centered at Sri Lanka
                m = folium.Map(location=[7.8731, 80.7718], zoom_start=8)
                
                # Get locations from the journey
                locations = get_default_locations()
                journey_points = []
                
                for step in product["journey"]:
                    location_name = step["location"]
                    # Handle special cases like "In Transit"
                    if location_name == "In Transit":
                        continue
                        
                    # Try to find the location in our default locations
                    location_found = False
                    for loc_name, coords in locations.items():
                        if location_name in loc_name:
                            journey_points.append({
                                "name": location_name,
                                "lat": coords["lat"],
                                "lon": coords["lon"],
                                "status": step["status"],
                                "timestamp": step["timestamp"]
                            })
                            location_found = True
                            break
                    
                    # If not found, use approximate coordinates
                    if not location_found:
                        if "Colombo" in location_name:
                            journey_points.append({
                                "name": location_name,
                                "lat": 6.9271,
                                "lon": 79.8612,
                                "status": step["status"],
                                "timestamp": step["timestamp"]
                            })
                        elif "Nuwara" in location_name:
                            journey_points.append({
                                "name": location_name,
                                "lat": 6.9497,
                                "lon": 80.7891,
                                "status": step["status"],
                                "timestamp": step["timestamp"]
                            })
                        elif "Matara" in location_name:
                            journey_points.append({
                                "name": location_name,
                                "lat": 5.9549,
                                "lon": 80.5550,
                                "status": step["status"],
                                "timestamp": step["timestamp"]
                            })
                        elif "Kandy" in location_name:
                            journey_points.append({
                                "name": location_name,
                                "lat": 7.2906,
                                "lon": 80.6337,
                                "status": step["status"],
                                "timestamp": step["timestamp"]
                            })
                        elif "Galle" in location_name:
                            journey_points.append({
                                "name": location_name,
                                "lat": 6.0535,
                                "lon": 80.2210,
                                "status": step["status"],
                                "timestamp": step["timestamp"]
                            })
                        else:
                            # Default to center of Sri Lanka if unknown
                            journey_points.append({
                                "name": location_name,
                                "lat": 7.8731 + random.uniform(-0.1, 0.1),
                                "lon": 80.7718 + random.uniform(-0.1, 0.1),
                                "status": step["status"],
                                "timestamp": step["timestamp"]
                            })
                
                # Add markers for each journey point
                for i, point in enumerate(journey_points):
                    # Use different colors based on status
                    if point["status"] == "Harvested":
                        color = "green"
                        icon = "leaf"
                    elif point["status"] == "Processing" or point["status"] == "Packed":
                        color = "blue"
                        icon = "cog"
                    elif point["status"] == "In Transit":
                        color = "orange"
                        icon = "truck"
                    elif point["status"] == "Delivered":
                        color = "red"
                        icon = "flag"
                    else:
                        color = "gray"
                        icon = "info-sign"
                    
                    # Create popup content
                    popup_html = f"""
                    <h4>{point['name']}</h4>
                    <b>Status:</b> {point['status']}<br>
                    <b>Time:</b> {point['timestamp']}<br>
                    """
                    
                    # Add marker
                    folium.Marker(
                        location=[point["lat"], point["lon"]],
                        popup=folium.Popup(popup_html, max_width=300),
                        tooltip=f"Step {i+1}: {point['name']}",
                        icon=folium.Icon(color=color, icon=icon)
                    ).add_to(m)
                
                # Add lines connecting the journey points in sequence
                if len(journey_points) > 1:
                    journey_line = [(point["lat"], point["lon"]) for point in journey_points]
                    folium.PolyLine(
                        journey_line,
                        color="blue",
                        weight=3,
                        opacity=0.7,
                        dash_array="5"
                    ).add_to(m)
                
                folium_static(m)
    else:
        st.warning("No products match your search criteria.")
    
    # Add new product tracking form
    st.subheader("Add New Product for Tracking")
    
    with st.form("add_product_form"):
        product_id = st.text_input("Product ID", value=f"PRD-{len(st.session_state.tracked_products) + 1:03d}")
        product_name = st.text_input("Product Name")
        
        col1, col2 = st.columns(2)
        with col1:
            origin = st.selectbox(
                "Origin",
                ["Colombo Farm", "Nuwara Eliya Valley", "Matara Farm", "Jaffna Agricultural Center", "Batticaloa Fields"]
            )
            quantity = st.text_input("Quantity (with units)", "100 kg")
        
        with col2:
            destination = st.selectbox(
                "Destination",
                ["Colombo City Market", "Kandy Market", "Galle Market", "Jaffna Market", "Export Terminal"]
            )
            status = st.selectbox(
                "Initial Status",
                ["Harvested", "Processing", "In Transit", "Delivered"]
            )
        
        submit_button = st.form_submit_button("Add Product for Tracking")
    
    if submit_button:
        if product_name and origin and destination and quantity:
            # Create a new product entry
            new_product = {
                "id": product_id,
                "name": product_name,
                "origin": origin,
                "destination": destination,
                "quantity": quantity,
                "status": status,
                "current_location": origin,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "estimated_arrival": (datetime.now() + timedelta(days=3)).strftime("%Y-%m-%d %H:%M:%S"),
                "journey": [
                    {"location": origin, "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "status": status}
                ]
            }
            
            # Add to tracked products
            st.session_state.tracked_products.append(new_product)
            st.success(f"Product {product_id} added for tracking successfully!")
            st.rerun()
        else:
            st.error("Please fill in all required fields.")

def render_logistics_optimization():
    st.subheader("Logistics Optimization")
    st.write("Optimize transportation routes, reduce costs, and improve delivery times using advanced algorithms.")
    
    # Create tabs for different optimization tools
    opt_tab1, opt_tab2, opt_tab3, opt_tab4 = st.tabs(["Route Optimization", "Inventory Optimization", "Network Planning", "Multi-Objective Optimization"])
    
    with opt_tab1:
        render_route_optimization()
    
    with opt_tab2:
        render_inventory_optimization()
    
    with opt_tab3:
        render_network_optimization()
        
    with opt_tab4:
        render_multi_objective_optimization()
        
def render_multi_objective_optimization():
    st.markdown("### Multi-Objective Supply Chain Optimization")
    st.write("Optimize your supply chain considering multiple competing objectives to find the best compromise solutions.")
    
    st.info("This optimization tool uses Pareto optimization to find the best trade-offs between different objectives like cost, time, and environmental impact.")
    
    # Create tabs for different multi-objective optimization use cases
    mo_tab1, mo_tab2 = st.tabs(["Vehicle Routing Optimization", "Supply Chain Resilience Analysis"])
    
    with mo_tab1:
        st.subheader("Vehicle Routing Optimization")
        st.write("Optimize delivery routes for multiple vehicles serving multiple destinations.")
        
        # Depot and delivery points setup
        col1, col2 = st.columns(2)
        
        with col1:
            depot_name = st.text_input("Distribution Center/Depot Name", "Central Warehouse")
            depot_lat = st.number_input("Depot Latitude", value=7.8731, format="%.4f")
            depot_lon = st.number_input("Depot Longitude", value=80.7718, format="%.4f")
        
        with col2:
            optimization_goal = st.selectbox(
                "Primary Optimization Goal",
                ["Balance (Cost, Time, Carbon)", "Lowest Cost", "Shortest Time", "Lowest Carbon Footprint"]
            )
            algorithm = st.selectbox(
                "Routing Algorithm",
                ["Clarke-Wright Savings", "Nearest Neighbor"]
            )
            
        # Convert the algorithm selection to the parameter name
        if algorithm == "Clarke-Wright Savings":
            algorithm_param = "savings"
        else:
            algorithm_param = "nearest_neighbor"
            
        # Vehicle configuration
        st.subheader("Vehicle Fleet")
        
        # Sample vehicles
        if 'fleet_vehicles' not in st.session_state:
            st.session_state.fleet_vehicles = pd.DataFrame({
                "Vehicle ID": ["V001", "V002", "V003", "V004"],
                "Type": ["Small Truck (1 ton)", "Medium Truck (5 tons)", "Large Truck (10 tons)", "Refrigerated Truck"],
                "Capacity": [1000, 5000, 10000, 4000],
                "Available": [True, True, True, False]
            })
        
        # Edit vehicles
        edited_vehicles = st.data_editor(
            st.session_state.fleet_vehicles,
            key="vehicle_editor",
            use_container_width=True,
            num_rows="dynamic",
            column_config={
                "Vehicle ID": st.column_config.TextColumn("Vehicle ID"),
                "Type": st.column_config.SelectboxColumn(
                    "Type",
                    options=["Small Truck (1 ton)", "Medium Truck (5 tons)", "Large Truck (10 tons)", "Refrigerated Truck", "Van (500 kg)"]
                ),
                "Capacity": st.column_config.NumberColumn("Capacity (kg)"),
                "Available": st.column_config.CheckboxColumn("Available")
            }
        )
        
        # Update the session state
        st.session_state.fleet_vehicles = edited_vehicles
        
        # Delivery points
        st.subheader("Delivery Points")
        
        # Sample delivery points
        if 'delivery_points' not in st.session_state:
            st.session_state.delivery_points = pd.DataFrame({
                "Location Name": ["Colombo Market", "Kandy Market", "Galle Market", "Jaffna Market", "Batticaloa Market"],
                "Latitude": [6.9271, 7.2906, 6.0535, 9.6615, 7.7102],
                "Longitude": [79.8612, 80.6337, 80.2210, 80.0255, 81.6924],
                "Demand (kg)": [500, 400, 300, 350, 250]
            })
        
        # Edit delivery points
        edited_delivery = st.data_editor(
            st.session_state.delivery_points,
            key="delivery_editor",
            use_container_width=True,
            num_rows="dynamic"
        )
        
        # Update the session state
        st.session_state.delivery_points = edited_delivery
        
        # Constraints
        with st.expander("Route Constraints (Optional)"):
            col1, col2 = st.columns(2)
            with col1:
                max_route_length = st.number_input("Maximum Route Length (km)", min_value=0, value=300)
            with col2:
                max_capacity = st.number_input("Maximum Vehicle Capacity (kg)", min_value=0, value=10000)
        
        # Run optimization
        if st.button("Optimize Vehicle Routes", key="optimize_vrp_btn"):
            # Prepare input data for the optimization
            depot = {
                "id": "depot",
                "name": depot_name,
                "lat": depot_lat,
                "lon": depot_lon
            }
            
            # Prepare delivery points
            delivery_points_list = []
            for _, row in edited_delivery.iterrows():
                delivery_points_list.append({
                    "id": f"loc_{row.name + 1}",
                    "name": row["Location Name"],
                    "lat": row["Latitude"],
                    "lon": row["Longitude"],
                    "demand": row["Demand (kg)"]
                })
            
            # Prepare vehicles
            vehicles_list = []
            for _, row in edited_vehicles.iterrows():
                if row["Available"]:
                    vehicles_list.append({
                        "id": row["Vehicle ID"],
                        "type": row["Type"],
                        "capacity": row["Capacity"]
                    })
            
            # Prepare constraints
            constraints = {
                "max_route_length": max_route_length,
                "max_capacity": max_capacity
            }
            
            # Run optimization only if we have vehicles and delivery points
            if vehicles_list and delivery_points_list:
                from utils.optimization import solve_vehicle_routing_problem
                
                with st.spinner("Calculating optimal routes..."):
                    # Call the optimization function
                    result = solve_vehicle_routing_problem(
                        depot=depot,
                        delivery_points=delivery_points_list,
                        vehicles=vehicles_list,
                        constraints=constraints,
                        algorithm=algorithm_param
                    )
                    
                    # Display results
                    st.success("Route optimization completed successfully!")
                    
                    # Summary metrics
                    st.subheader("Optimization Results")
                    
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Total Distance", f"{result['total_distance']:.1f} km")
                        st.metric("Number of Routes", result['metrics']['num_routes'])
                    with col2:
                        st.metric("Total Cost", f"Rs. {result['total_cost']:.2f}")
                        st.metric("Vehicles Used", result['metrics']['num_vehicles_used'])
                    with col3:
                        st.metric("Carbon Footprint", f"{result['carbon_footprint']:.1f} kg CO2")
                        st.metric("Avg. Stops per Route", f"{result['metrics']['avg_stops_per_route']:.1f}")
                    
                    # Display routes on map
                    st.subheader("Route Map")
                    
                    # Create a map centered at Sri Lanka
                    m = folium.Map(location=[7.8731, 80.7718], zoom_start=8)
                    
                    # Add depot marker
                    folium.Marker(
                        location=[depot["lat"], depot["lon"]],
                        popup=depot["name"],
                        tooltip="Depot",
                        icon=folium.Icon(color="red", icon="home")
                    ).add_to(m)
                    
                    # Define colors for different routes
                    route_colors = ['blue', 'green', 'purple', 'orange', 'darkred', 'darkblue', 'darkgreen', 'cadetblue']
                    
                    # Add routes and delivery points
                    for i, route in enumerate(result["routes"]):
                        route_color = route_colors[i % len(route_colors)]
                        
                        # Convert route indices to actual locations
                        route_points = []
                        for point_idx in route:
                            if point_idx == 0:
                                # Depot
                                route_points.append([depot["lat"], depot["lon"]])
                            else:
                                # Delivery point (subtract 1 as our indices are 1-based)
                                point = delivery_points_list[point_idx - 1]
                                route_points.append([point["lat"], point["lon"]])
                                
                                # Add marker for this delivery point
                                if point_idx == route[1]:  # First delivery point after depot
                                    # Special marker for first point
                                    folium.Marker(
                                        location=[point["lat"], point["lon"]],
                                        popup=f"{point['name']} (Demand: {point['demand']} kg)",
                                        tooltip=f"First Stop - {point['name']}",
                                        icon=folium.Icon(color=route_color, icon="play")
                                    ).add_to(m)
                                elif point_idx == route[-2]:  # Last delivery point before depot
                                    # Special marker for last point
                                    folium.Marker(
                                        location=[point["lat"], point["lon"]],
                                        popup=f"{point['name']} (Demand: {point['demand']} kg)",
                                        tooltip=f"Last Stop - {point['name']}",
                                        icon=folium.Icon(color=route_color, icon="flag")
                                    ).add_to(m)
                                else:
                                    # Regular marker
                                    folium.Marker(
                                        location=[point["lat"], point["lon"]],
                                        popup=f"{point['name']} (Demand: {point['demand']} kg)",
                                        tooltip=point["name"],
                                        icon=folium.Icon(color=route_color, icon="info-sign")
                                    ).add_to(m)
                        
                        # Draw the route line
                        vehicle_id = result["vehicle_assignments"].get(i, f"Vehicle {i+1}")
                        route_name = f"Route {i+1} - {vehicle_id}"
                        
                        folium.PolyLine(
                            route_points,
                            color=route_color,
                            weight=3,
                            opacity=0.7,
                            tooltip=route_name
                        ).add_to(m)
                    
                    # Display the map
                    folium_static(m)
                    
                    # Route details
                    st.subheader("Route Details")
                    
                    for i, route_metrics in enumerate(result["metrics"]["routes"]):
                        route = result["routes"][i]
                        vehicle_id = result["vehicle_assignments"].get(i, "Unassigned")
                        
                        with st.expander(f"Route {i+1} - Vehicle {vehicle_id}"):
                            col1, col2, col3 = st.columns(3)
                            with col1:
                                st.metric("Distance", f"{route_metrics['distance']:.1f} km")
                                st.metric("Number of Stops", route_metrics['stops'])
                            with col2:
                                st.metric("Cost", f"Rs. {route_metrics['cost']:.2f}")
                                st.metric("Total Demand", f"{route_metrics['demand']:.1f} kg")
                            with col3:
                                st.metric("Estimated Time", f"{route_metrics['time']:.1f} hours")
                                st.metric("Capacity Utilization", f"{route_metrics['utilization']:.1f}%")
                            
                            # Display route sequence
                            st.write("**Route Sequence:**")
                            
                            route_stops = []
                            for stop_idx in route:
                                if stop_idx == 0:
                                    location_name = depot["name"]
                                else:
                                    location_name = delivery_points_list[stop_idx - 1]["name"]
                                route_stops.append(location_name)
                            
                            st.write(" → ".join(route_stops))
            else:
                st.error("Please add at least one vehicle and one delivery point.")
    
    with mo_tab2:
        st.subheader("Supply Chain Resilience Analysis")
        st.write("Evaluate your supply chain's resilience against various disruption scenarios.")
        
        # Define disruption scenarios
        if 'disruption_scenarios' not in st.session_state:
            st.session_state.disruption_scenarios = pd.DataFrame({
                "Scenario Name": [
                    "Distribution Center Failure", 
                    "Transportation Route Disruption", 
                    "Demand Surge", 
                    "Supply Shortage"
                ],
                "Type": [
                    "node_failure", 
                    "connection_failure", 
                    "demand_surge", 
                    "supply_shortage"
                ],
                "Severity (%)": [75, 50, 30, 40],
                "Probability (%)": [10, 25, 35, 20],
                "Include in Analysis": [True, True, True, True]
            })
        
        # Display and edit scenarios
        st.write("**Define Disruption Scenarios**")
        edited_scenarios = st.data_editor(
            st.session_state.disruption_scenarios,
            key="scenario_editor",
            use_container_width=True,
            num_rows="dynamic",
            column_config={
                "Scenario Name": st.column_config.TextColumn("Scenario Name"),
                "Type": st.column_config.SelectboxColumn(
                    "Type",
                    options=["node_failure", "connection_failure", "demand_surge", "supply_shortage"]
                ),
                "Severity (%)": st.column_config.NumberColumn(
                    "Severity (%)",
                    min_value=0,
                    max_value=100
                ),
                "Probability (%)": st.column_config.NumberColumn(
                    "Probability (%)",
                    min_value=0,
                    max_value=100
                ),
                "Include in Analysis": st.column_config.CheckboxColumn("Include")
            }
        )
        
        # Update session state
        st.session_state.disruption_scenarios = edited_scenarios
        
        # Network configuration
        st.subheader("Supply Chain Network")
        
        # Add mock network data if not existing
        if 'network_nodes' not in st.session_state:
            # Import sample facility data
            from utils.optimization import get_sample_facilities
            
            # Get sample facilities data
            sample_facilities = get_sample_facilities()
            
            # Convert to dataframe
            node_data = []
            for facility in sample_facilities:
                node_data.append({
                    "Node ID": facility["id"],
                    "Name": facility["name"],
                    "Type": facility["type"],
                    "Latitude": facility["lat"],
                    "Longitude": facility["lon"],
                    "Capacity/Demand": facility.get("capacity", facility.get("demand", facility.get("production", 0)))
                })
            
            st.session_state.network_nodes = pd.DataFrame(node_data)
        
        # Display network nodes
        network_nodes = st.data_editor(
            st.session_state.network_nodes,
            key="network_editor",
            use_container_width=True,
            num_rows="dynamic"
        )
        
        # Update session state
        st.session_state.network_nodes = network_nodes
        
        # Run resilience analysis
        if st.button("Analyze Supply Chain Resilience", key="resilience_btn"):
            # Check if we have nodes
            if not network_nodes.empty:
                from utils.optimization import evaluate_supply_chain_resilience
                
                with st.spinner("Analyzing supply chain resilience..."):
                    # Prepare network
                    network = {"nodes": [], "connections": []}
                    
                    # Convert nodes to the format expected by the function
                    for _, row in network_nodes.iterrows():
                        node = {
                            "id": row["Node ID"],
                            "name": row["Name"],
                            "type": row["Type"],
                            "lat": row["Latitude"],
                            "lon": row["Longitude"]
                        }
                        
                        # Add capacity or demand based on node type
                        if row["Type"] in ["warehouse", "processing", "farm"]:
                            node["capacity"] = row["Capacity/Demand"]
                        elif row["Type"] == "market":
                            node["demand"] = row["Capacity/Demand"]
                        elif row["Type"] == "farm":
                            node["supply"] = row["Capacity/Demand"]
                        
                        network["nodes"].append(node)
                    
                    # Create connections between nodes
                    # For simplicity, we'll create connections between all nodes within a reasonable distance
                    for i, node1 in enumerate(network["nodes"]):
                        for j, node2 in enumerate(network["nodes"]):
                            if i < j:  # Avoid duplicate connections
                                # Calculate distance
                                from utils.optimization import calculate_distance
                                distance = calculate_distance(
                                    node1["lat"], node1["lon"],
                                    node2["lat"], node2["lon"]
                                )
                                
                                # Only connect if within reasonable distance
                                if distance < 150:  # km
                                    network["connections"].append({
                                        "source": node1["id"],
                                        "target": node2["id"],
                                        "distance": distance,
                                        "capacity": 1000,  # Default capacity
                                        "cost": distance * 100  # Simple cost model
                                    })
                    
                    # Prepare disruption scenarios
                    disruption_scenarios = []
                    
                    for _, row in edited_scenarios.iterrows():
                        if row["Include in Analysis"]:
                            # Create a scenario based on type
                            scenario = {
                                "name": row["Scenario Name"],
                                "type": row["Type"],
                                "description": f"{row['Scenario Name']} with {row['Severity (%)']}% severity",
                                "probability": row["Probability (%)"] / 100
                            }
                            
                            # Add type-specific parameters
                            if row["Type"] == "node_failure":
                                # Pick a random critical node (warehouse or processing)
                                critical_nodes = [n["id"] for n in network["nodes"] 
                                               if n["type"] in ["warehouse", "processing"]]
                                if critical_nodes:
                                    node_id = random.choice(critical_nodes)
                                    scenario["affected_nodes"] = [node_id]
                                    scenario["capacity_reduction"] = row["Severity (%)"] / 100
                                    scenario["complete_failure"] = row["Severity (%)"] > 90
                            
                            elif row["Type"] == "connection_failure":
                                # Pick a random connection
                                if network["connections"]:
                                    conn = random.choice(network["connections"])
                                    scenario["affected_connections"] = [(conn["source"], conn["target"])]
                                    scenario["capacity_reduction"] = row["Severity (%)"] / 100
                                    scenario["complete_failure"] = row["Severity (%)"] > 90
                            
                            elif row["Type"] == "demand_surge":
                                # Pick demand nodes (markets)
                                demand_nodes = [n["id"] for n in network["nodes"] if n["type"] == "market"]
                                if demand_nodes:
                                    # Select a subset of demand nodes
                                    affected = random.sample(demand_nodes, min(2, len(demand_nodes)))
                                    scenario["affected_nodes"] = affected
                                    scenario["demand_increase"] = row["Severity (%)"] / 100
                            
                            elif row["Type"] == "supply_shortage":
                                # Pick supply nodes (farms)
                                supply_nodes = [n["id"] for n in network["nodes"] if n["type"] == "farm"]
                                if supply_nodes:
                                    # Select a subset of supply nodes
                                    affected = random.sample(supply_nodes, min(2, len(supply_nodes)))
                                    scenario["affected_nodes"] = affected
                                    scenario["supply_reduction"] = row["Severity (%)"] / 100
                            
                            disruption_scenarios.append(scenario)
                    
                    # Run the analysis if we have scenarios
                    if disruption_scenarios:
                        # Set objectives
                        objectives = {
                            "recovery_time": 0.3,
                            "service_level": 0.4,
                            "cost": 0.3
                        }
                        
                        # Run the analysis
                        results = evaluate_supply_chain_resilience(
                            network=network,
                            disruption_scenarios=disruption_scenarios,
                            objectives=objectives
                        )
                        
                        # Display results
                        st.success("Supply chain resilience analysis completed!")
                        
                        # Overall resilience score
                        st.subheader("Overall Resilience Score")
                        
                        score = results["resilience_score"]
                        color = "green" if score > 70 else "orange" if score > 50 else "red"
                        
                        st.markdown(f"""
                        <div style="display: flex; align-items: center; justify-content: center; margin-bottom: 20px;">
                            <div style="width: 150px; height: 150px; border-radius: 50%; background-color: {color}; 
                                 display: flex; align-items: center; justify-content: center; color: white; font-size: 36px; font-weight: bold;">
                                {score:.1f}
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # Resilience metrics
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("Avg. Recovery Time", f"{results['overall_resilience']['avg_recovery_time']:.1f} hours")
                            st.metric("Avg. Service Level", f"{results['overall_resilience']['avg_service_level']:.1f}%")
                        with col2:
                            st.metric("Avg. Cost Increase", f"{results['overall_resilience']['avg_cost_increase']:.1f}%")
                            st.metric("Vulnerability Score", f"{results['overall_resilience']['vulnerability_score']:.1f}")
                        with col3:
                            st.metric("Avg. Performance Loss", f"{results['overall_resilience']['avg_performance_loss']:.1f}%")
                            st.metric("Critical Nodes", len(results['overall_resilience']['critical_nodes']))
                            
                        # Display critical nodes
                        if results['overall_resilience']['critical_nodes']:
                            st.write("**Critical Nodes:**")
                            critical_node_names = []
                            for node_id in results['overall_resilience']['critical_nodes']:
                                for node in network["nodes"]:
                                    if node["id"] == node_id:
                                        critical_node_names.append(node["name"])
                                        break
                            st.write(", ".join(critical_node_names))
                        
                        # Scenario results
                        st.subheader("Scenario Analysis")
                        
                        for i, scenario in enumerate(results["scenario_results"]):
                            with st.expander(f"Scenario {i+1}: {scenario['scenario']}"):
                                st.write(f"**Description:** {scenario['description']}")
                                
                                # Metrics
                                col1, col2, col3 = st.columns(3)
                                with col1:
                                    st.metric("Service Level", f"{scenario['metrics']['service_level']:.1f}%")
                                    st.metric("Performance Loss", f"{scenario['metrics']['performance_loss_pct']:.1f}%")
                                with col2:
                                    st.metric("Recovery Time", f"{scenario['metrics']['recovery_time']:.1f} hours")
                                    st.metric("Cost Increase", f"{scenario['metrics']['cost_increase_pct']:.1f}%")
                                with col3:
                                    flow_before = scenario['metrics']['original_flow']
                                    flow_after = scenario['metrics']['disrupted_flow']
                                    st.metric("Flow Before", f"{flow_before:.1f}")
                                    st.metric("Flow After", f"{flow_after:.1f}", delta=f"{flow_after - flow_before:.1f}")
                                
                                # Recovery options
                                st.write("**Recovery Options:**")
                                
                                for j, option in enumerate(scenario['recovery_options']):
                                    effectiveness_color = {
                                        "high": "green",
                                        "medium": "orange",
                                        "low": "red"
                                    }.get(option['effectiveness'], "gray")
                                    
                                    st.markdown(f"""
                                    <div style="padding: 10px; border-left: 5px solid {effectiveness_color}; margin-bottom: 10px;">
                                        <strong>{j+1}. {option['description']}</strong><br>
                                        Time: {option['estimated_time']:.1f} hours | 
                                        Cost: LKR {option['estimated_cost']:,.2f} | 
                                        Effectiveness: <span style="color: {effectiveness_color};">{option['effectiveness'].upper()}</span>
                                    </div>
                                    """, unsafe_allow_html=True)
                        
                        # Recommendations
                        st.subheader("Recommendations to Improve Resilience")
                        
                        for i, rec in enumerate(results["recommendations"]):
                            priority_color = {
                                "high": "red",
                                "medium": "orange",
                                "low": "blue"
                            }.get(rec['priority'], "gray")
                            
                            st.markdown(f"""
                            <div style="padding: 15px; border: 1px solid #ddd; border-left: 5px solid {priority_color}; margin-bottom: 15px; border-radius: 5px;">
                                <strong style="color: {priority_color};">{rec['priority'].upper()} PRIORITY</strong><br>
                                <strong>{rec['category'].replace('_', ' ').title()}</strong>: {rec['description']}<br>
                                <small>Implementation time: {rec['implementation_time']} | Cost: {rec['estimated_cost']}</small>
                            </div>
                            """, unsafe_allow_html=True)
                    else:
                        st.warning("Please include at least one disruption scenario in the analysis.")
            else:
                st.error("Please add supply chain network nodes to analyze.")

def render_inventory_optimization():
    st.markdown("### Inventory Optimization")
    st.write("Optimize inventory levels to minimize costs while maintaining service levels.")
    
    # Create tabs for different inventory optimization tools
    inv_tab1, inv_tab2 = st.tabs(["Product Inventory Analysis", "Multi-Product Optimization"])
    
    with inv_tab1:
        st.write("Optimize inventory parameters for a single product.")
        
        # Product selection
        product_type = st.selectbox(
            "Select Product",
            ["Rice", "Wheat", "Vegetables", "Fruits", "Fertilizer", "Seeds", "Pesticides"]
        )
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            unit_price = st.number_input("Unit Price (LKR)", min_value=10, max_value=10000, value=100)
            lead_time = st.number_input("Lead Time (days)", min_value=1, max_value=60, value=7)
        
        with col2:
            holding_cost_pct = st.slider("Holding Cost (%/year)", min_value=5, max_value=50, value=20)
            demand_variability = st.slider("Demand Variability (%)", min_value=5, max_value=100, value=30)
        
        with col3:
            avg_daily_demand = st.number_input("Average Daily Demand (units)", min_value=1, max_value=1000, value=50)
            service_level = st.selectbox("Target Service Level", ["90%", "95%", "98%", "99%"], index=1)
        
        # Advanced options
        show_advanced = st.checkbox("Show advanced inventory options", value=False)
        
        if show_advanced:
            col1, col2 = st.columns(2)
            with col1:
                order_cost = st.number_input("Order Cost (LKR)", min_value=100, max_value=10000, value=500)
                storage_space = st.number_input("Storage Space per Unit (m³)", min_value=0.01, max_value=10.0, value=0.1, format="%.2f")
            with col2:
                shelf_life = st.number_input("Shelf Life (days)", min_value=1, max_value=365, value=90)
                stockout_cost_pct = st.slider("Stockout Cost (% of unit price)", min_value=10, max_value=500, value=100)
        
        if st.button("Calculate Optimal Inventory Parameters", key="calc_inventory_btn"):
            from utils.optimization import optimize_inventory, generate_sample_product_data
            
            # Generate synthetic demand data based on parameters
            product_data = generate_sample_product_data(product_type, days=90)
            
            # Override mean and standard deviation based on user inputs
            product_data['demand'] = np.random.normal(
                avg_daily_demand, 
                avg_daily_demand * (demand_variability/100), 
                len(product_data)
            ).astype(int)
            product_data.loc[product_data['demand'] < 0, 'demand'] = 0  # No negative demand
            
            # Use fixed price
            product_data['price'] = unit_price
            
            # Extract service level as a float
            service_level_pct = float(service_level.strip('%')) / 100
            
            # Calculate optimal inventory parameters
            holding_cost_rate = holding_cost_pct / 100
            stockout_cost_rate = (stockout_cost_pct / 100) if show_advanced else 1.0
            
            inventory_params = optimize_inventory(
                product_data, 
                lead_time,
                holding_cost_rate, 
                stockout_cost_rate
            )
            
            # Display results
            st.success(f"Optimal inventory parameters calculated for {product_type}")
            
            # Parameter metrics
            st.subheader("Optimal Inventory Parameters")
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Economic Order Quantity (EOQ)", f"{inventory_params['economic_order_quantity']} units")
                st.metric("Reorder Point", f"{inventory_params['reorder_point']} units")
            with col2:
                st.metric("Safety Stock", f"{inventory_params['safety_stock']} units")
                st.metric("Service Level", inventory_params['service_level'])
            with col3:
                st.metric("Optimal Cycle Time", f"{inventory_params['optimal_cycle_time']} days")
                st.metric("Annual Total Cost", f"LKR {inventory_params['annual_total_cost']:,.2f}")
            
            # Inventory level simulation
            st.subheader("Inventory Level Simulation")
            
            # Create simulation data
            days = 90
            simulation_data = []
            
            # Initial inventory level
            inventory_level = inventory_params['economic_order_quantity'] + inventory_params['safety_stock']
            last_order_day = 0
            
            for day in range(days):
                # Daily demand with variability
                daily_demand = product_data.iloc[day % len(product_data)]['demand']
                
                # Reduce inventory by demand
                inventory_level = max(0, inventory_level - daily_demand)
                
                # Check if we need to place an order
                order_placed = False
                if inventory_level <= inventory_params['reorder_point'] and day - last_order_day >= lead_time:
                    order_placed = True
                    last_order_day = day
                
                # Check if an order arrives
                order_arrival = False
                if day - last_order_day == lead_time:
                    inventory_level += inventory_params['economic_order_quantity']
                    order_arrival = True
                
                # Record data point
                simulation_data.append({
                    'day': day + 1,
                    'inventory_level': inventory_level,
                    'demand': daily_demand,
                    'order_placed': order_placed,
                    'order_arrival': order_arrival,
                    'reorder_point': inventory_params['reorder_point'],
                    'safety_stock': inventory_params['safety_stock']
                })
            
            # Convert to dataframe
            sim_df = pd.DataFrame(simulation_data)
            
            # Plot inventory levels over time
            fig = px.line(
                sim_df, 
                x='day', 
                y='inventory_level', 
                title=f"90-Day Inventory Level Simulation for {product_type}"
            )
            
            # Add horizontal lines for reorder point and safety stock
            fig.add_hline(
                y=inventory_params['reorder_point'], 
                line_dash="dash", 
                line_color="red",
                annotation_text="Reorder Point"
            )
            
            fig.add_hline(
                y=inventory_params['safety_stock'], 
                line_dash="dash", 
                line_color="orange",
                annotation_text="Safety Stock"
            )
            
            # Mark order placements
            order_days = sim_df[sim_df['order_placed']]['day']
            order_levels = sim_df[sim_df['order_placed']]['inventory_level']
            
            fig.add_scatter(
                x=order_days, 
                y=order_levels,
                mode='markers',
                marker=dict(size=10, color='blue', symbol='triangle-up'),
                name='Order Placed',
                hoverinfo='text',
                text=[f"Order Placed on Day {day}" for day in order_days]
            )
            
            # Mark order arrivals
            arrival_days = sim_df[sim_df['order_arrival']]['day']
            arrival_levels = sim_df[sim_df['order_arrival']]['inventory_level']
            
            fig.add_scatter(
                x=arrival_days, 
                y=arrival_levels,
                mode='markers',
                marker=dict(size=10, color='green', symbol='triangle-down'),
                name='Order Arrival',
                hoverinfo='text',
                text=[f"Order Arrived on Day {day}" for day in arrival_days]
            )
            
            # Update layout
            fig.update_layout(
                xaxis_title="Day",
                yaxis_title="Inventory Level (units)",
                hovermode="x unified"
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
            # Inventory cost breakdown
            st.subheader("Cost Breakdown")
            
            # Calculate costs
            annual_ordering_cost = (avg_daily_demand * 365 / inventory_params['economic_order_quantity']) * (order_cost if show_advanced else 500)
            annual_holding_cost = (inventory_params['economic_order_quantity'] / 2 + inventory_params['safety_stock']) * unit_price * (holding_cost_pct / 100)
            
            # Create cost breakdown data
            cost_data = pd.DataFrame([
                {"Category": "Ordering Cost", "Cost": annual_ordering_cost},
                {"Category": "Holding Cost", "Cost": annual_holding_cost},
                {"Category": "Total Cost", "Cost": annual_ordering_cost + annual_holding_cost}
            ])
            
            # Plot cost breakdown
            cost_fig = px.bar(
                cost_data, 
                x='Category', 
                y='Cost',
                title="Annual Inventory Cost Breakdown",
                color='Category',
                text_auto='.2s'
            )
            
            cost_fig.update_layout(
                xaxis_title="",
                yaxis_title="Cost (LKR)",
                showlegend=False
            )
            
            st.plotly_chart(cost_fig, use_container_width=True)
            
            # Recommendations
            st.subheader("Recommendations")
            
            st.info(f"""
            **Optimal Order Strategy:**
            - Order {inventory_params['economic_order_quantity']} units when inventory drops to {inventory_params['reorder_point']} units
            - Maintain a safety stock of {inventory_params['safety_stock']} units to handle demand variability
            - Expected service level: {inventory_params['service_level']} (probability of no stockouts)
            """)
            
            # Additional recommendations based on parameters
            if inventory_params['economic_order_quantity'] > avg_daily_demand * 30:
                st.warning("Your optimal order quantity is greater than 30 days of demand. Consider negotiating better pricing or reducing order costs to decrease order size.")
            
            if holding_cost_pct > 30:
                st.warning("Your holding costs are high. Consider optimizing warehouse operations or negotiating better storage costs.")
            
            if demand_variability > 50:
                st.warning("Your demand variability is high. Consider implementing better forecasting methods or demand planning to reduce uncertainty.")
    
    with inv_tab2:
        st.write("Optimize inventory for multiple products with constraints (warehouse capacity and budget).")
        
        # Warehouse constraints
        col1, col2 = st.columns(2)
        with col1:
            warehouse_capacity = st.number_input("Warehouse Capacity (m³)", min_value=100, max_value=10000, value=1000)
        with col2:
            inventory_budget = st.number_input("Inventory Budget (LKR)", min_value=10000, max_value=10000000, value=500000)
        
        # Sample product portfolio
        st.subheader("Product Portfolio")
        
        # Create a dataframe for products
        if 'inventory_products' not in st.session_state:
            st.session_state.inventory_products = pd.DataFrame({
                "Product": ["Rice", "Wheat", "Vegetables", "Fruits", "Fertilizer"],
                "Unit Cost (LKR)": [80, 65, 120, 150, 200],
                "Selling Price (LKR)": [100, 85, 180, 250, 300],
                "Daily Demand": [200, 150, 80, 60, 40],
                "Demand StdDev": [40, 35, 25, 20, 10],
                "Lead Time (days)": [7, 10, 5, 4, 14],
                "Volume (m³)": [0.05, 0.04, 0.08, 0.10, 0.02]
            })
        
        edited_products = st.data_editor(
            st.session_state.inventory_products,
            use_container_width=True,
            num_rows="fixed",
            key="product_editor"
        )
        
        st.session_state.inventory_products = edited_products
        
        if st.button("Calculate Multi-Product Inventory Strategy", key="multi_product_btn"):
            from utils.optimization import generate_inventory_policy
            
            # Prepare product data for optimization
            products = []
            
            for _, row in edited_products.iterrows():
                products.append({
                    'id': row['Product'],
                    'unit_cost': row['Unit Cost (LKR)'],
                    'selling_price': row['Selling Price (LKR)'],
                    'avg_daily_demand': row['Daily Demand'],
                    'demand_stddev': row['Demand StdDev'],
                    'lead_time': row['Lead Time (days)'],
                    'unit_volume': row['Volume (m³)'],
                    'ordering_cost': 500,  # Fixed ordering cost
                    'holding_cost_rate': 0.20  # 20% annual holding cost
                })
            
            # Generate the optimal inventory policy
            policy = generate_inventory_policy(
                products, 
                warehouse_capacity, 
                inventory_budget, 
                service_level=0.95
            )
            
            # Display the results
            st.success("Multi-product inventory strategy calculated successfully!")
            
            # Calculate total metrics
            total_space = sum(policy[p]['max_inventory'] * next((prod['unit_volume'] for prod in products if prod['id'] == p), 0) for p in policy)
            total_cost = sum(policy[p]['order_quantity'] * next((prod['unit_cost'] for prod in products if prod['id'] == p), 0) for p in policy)
            capacity_utilization = (total_space / warehouse_capacity) * 100
            budget_utilization = (total_cost / inventory_budget) * 100
            
            # Display capacity and budget utilization
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Warehouse Capacity Utilization", f"{capacity_utilization:.1f}%")
                st.progress(min(capacity_utilization / 100, 1.0))
            with col2:
                st.metric("Budget Utilization", f"{budget_utilization:.1f}%")
                st.progress(min(budget_utilization / 100, 1.0))
            
            # Create table with results
            results_data = []
            
            for product_id, params in policy.items():
                product_data = next((p for p in products if p['id'] == product_id), None)
                if product_data:
                    results_data.append({
                        "Product": product_id,
                        "Order Quantity": params['order_quantity'],
                        "Reorder Point": params['reorder_point'],
                        "Safety Stock": params['safety_stock'],
                        "Max Inventory": params['max_inventory'],
                        "Space Required (m³)": params['max_inventory'] * product_data['unit_volume'],
                        "Inventory Cost (LKR)": params['order_quantity'] * product_data['unit_cost'],
                        "Service Level": params['service_level']
                    })
            
            results_df = pd.DataFrame(results_data)
            
            # Display results table
            st.subheader("Inventory Strategy by Product")
            st.dataframe(results_df, use_container_width=True)
            
            # Visualization of space allocation
            st.subheader("Warehouse Space Allocation")
            
            # Create space allocation chart
            space_data = results_df[['Product', 'Space Required (m³)']].copy()
            space_data['Percentage'] = space_data['Space Required (m³)'] / total_space * 100
            
            space_fig = px.pie(
                space_data,
                values='Space Required (m³)',
                names='Product',
                title="Warehouse Space Allocation by Product",
                hover_data=['Percentage'],
                labels={'Percentage': 'Percentage of Space'}
            )
            
            st.plotly_chart(space_fig, use_container_width=True)
            
            # Visualization of cost allocation
            st.subheader("Inventory Cost Allocation")
            
            # Create cost allocation chart
            cost_data = results_df[['Product', 'Inventory Cost (LKR)']].copy()
            cost_data['Percentage'] = cost_data['Inventory Cost (LKR)'] / total_cost * 100
            
            cost_fig = px.pie(
                cost_data,
                values='Inventory Cost (LKR)',
                names='Product',
                title="Inventory Cost Allocation by Product",
                hover_data=['Percentage'],
                labels={'Percentage': 'Percentage of Cost'}
            )
            
            st.plotly_chart(cost_fig, use_container_width=True)
            
            # Recommendations
            st.subheader("Recommendations")
            
            if capacity_utilization > 95:
                st.warning("⚠️ Warehouse capacity is nearly full. Consider expanding storage space or using faster inventory turnover strategies.")
            elif capacity_utilization < 60:
                st.info("ℹ️ Warehouse space is underutilized. Consider optimizing space usage or reducing storage facilities.")
            
            if budget_utilization > 95:
                st.warning("⚠️ Inventory budget is nearly exhausted. Consider allocating more funds or implementing just-in-time inventory strategies.")
            elif budget_utilization < 60:
                st.info("ℹ️ Budget is underutilized. Consider investing in higher quality inventory or negotiate bulk discounts.")
            
            # Product-specific recommendations
            st.markdown("#### Product-Specific Recommendations")
            
            for product_id, params in policy.items():
                product_data = next((p for p in products if p['id'] == product_id), None)
                if product_data:
                    margin = (product_data['selling_price'] - product_data['unit_cost']) / product_data['selling_price'] * 100
                    turnover = product_data['avg_daily_demand'] * 365 / params['max_inventory']
                    
                    if margin < 20 and turnover < 6:
                        st.warning(f"⚠️ **{product_id}**: Low margin ({margin:.1f}%) and low turnover ({turnover:.1f}x/year). Consider pricing adjustments or reducing inventory investment.")
                    elif margin > 40:
                        st.info(f"✓ **{product_id}**: High margin product ({margin:.1f}%). Consider investing in additional safety stock to avoid stockouts.")
                    elif turnover > 12:
                        st.info(f"✓ **{product_id}**: High turnover product ({turnover:.1f}x/year). Ensure timely reordering to prevent stockouts.")

def render_network_optimization():
    st.markdown("### Supply Chain Network Optimization")
    st.write("Design and optimize your agricultural supply chain network for maximum efficiency.")
    
    # Create tabs for different network optimization features
    net_tab1, net_tab2 = st.tabs(["Facility Location Optimization", "Distribution Network Design"])
    
    with net_tab1:
        st.write("Determine optimal locations for facilities (warehouses, processing centers) within your supply chain.")
        
        # Optimization objectives
        st.subheader("Optimization Objectives")
        st.write("Set the relative importance of different objectives:")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            cost_weight = st.slider("Cost Minimization", 0, 100, 33, key="cost_weight")
        with col2:
            time_weight = st.slider("Time Minimization", 0, 100, 33, key="time_weight")
        with col3:
            sustainability_weight = st.slider("Sustainability", 0, 100, 34, key="sustainability_weight")
        
        # Normalize weights to sum to 1
        total_weight = cost_weight + time_weight + sustainability_weight
        if total_weight > 0:
            cost_weight_norm = cost_weight / total_weight
            time_weight_norm = time_weight / total_weight
            sustainability_weight_norm = sustainability_weight / total_weight
        else:
            cost_weight_norm = time_weight_norm = sustainability_weight_norm = 1/3
        
        # Display the network setup
        st.subheader("Supply Chain Network")
        
        # Source nodes (production sites)
        st.write("**Source Locations (Production Sites)**")
        
        # Create expandable section for production sites
        with st.expander("Production Sites", expanded=False):
            # Sample production sites for Sri Lanka
            if 'production_sites' not in st.session_state:
                st.session_state.production_sites = pd.DataFrame({
                    "Site": ["Polonnaruwa Farm", "Anuradhapura Farm", "Jaffna Agricultural Zone", "Ampara Rice Fields", "Kurunegala Plantation"],
                    "Latitude": [7.9403, 8.3119, 9.6615, 7.2916, 7.4867],
                    "Longitude": [81.0188, 80.4037, 80.0255, 81.6796, 80.3643],
                    "Production Capacity (tons)": [1000, 800, 500, 700, 600],
                    "Product Type": ["Rice", "Rice", "Vegetables", "Rice", "Coconut"]
                })
            
            edited_production = st.data_editor(
                st.session_state.production_sites,
                use_container_width=True,
                num_rows="fixed",
                key="production_editor"
            )
            
            st.session_state.production_sites = edited_production
        
        # Potential facility locations
        st.write("**Potential Facility Locations**")
        
        with st.expander("Potential Facilities", expanded=False):
            # Sample facility locations
            if 'facilities' not in st.session_state:
                st.session_state.facilities = pd.DataFrame({
                    "Facility": ["Colombo Central Warehouse", "Kandy Distribution Center", "Galle Storage Hub", "Trincomalee Facility", "Ratnapura Warehouse"],
                    "Latitude": [6.9271, 7.2906, 6.0535, 8.5874, 6.6949],
                    "Longitude": [79.8612, 80.6337, 80.2210, 81.2152, 80.3855],
                    "Capacity (tons)": [2000, 1500, 1000, 1200, 800],
                    "Fixed Cost (LKR)": [500000, 350000, 300000, 320000, 280000]
                })
            
            edited_facilities = st.data_editor(
                st.session_state.facilities,
                use_container_width=True,
                num_rows="fixed",
                key="facilities_editor"
            )
            
            st.session_state.facilities = edited_facilities
        
        # Demand locations (markets)
        st.write("**Demand Locations (Markets)**")
        
        with st.expander("Market Locations", expanded=False):
            # Sample market locations
            if 'markets' not in st.session_state:
                st.session_state.markets = pd.DataFrame({
                    "Market": ["Colombo Market", "Kandy Market", "Galle Market", "Jaffna Market", "Batticaloa Market"],
                    "Latitude": [6.9271, 7.2906, 6.0535, 9.6615, 7.7102],
                    "Longitude": [79.8612, 80.6337, 80.2210, 80.0255, 81.6924],
                    "Demand (tons)": [1500, 800, 500, 400, 300],
                    "Priority": ["High", "Medium", "Medium", "Low", "Low"]
                })
            
            edited_markets = st.data_editor(
                st.session_state.markets,
                use_container_width=True,
                num_rows="fixed",
                key="markets_editor"
            )
            
            st.session_state.markets = edited_markets
        
        # Transportation options
        st.write("**Transportation Options**")
        
        with st.expander("Transportation Options", expanded=False):
            # Sample transportation options
            if 'transportation' not in st.session_state:
                st.session_state.transportation = pd.DataFrame({
                    "Type": ["Small Truck", "Medium Truck", "Large Truck", "Refrigerated Truck", "Van"],
                    "Capacity (tons)": [1, 5, 10, 3, 0.5],
                    "Cost per km (LKR)": [75, 100, 150, 120, 50],
                    "Speed (km/h)": [60, 55, 45, 50, 65],
                    "CO2 per km (kg)": [0.5, 0.8, 1.2, 1.0, 0.3]
                })
            
            edited_transportation = st.data_editor(
                st.session_state.transportation,
                use_container_width=True,
                num_rows="fixed",
                key="transportation_editor"
            )
            
            st.session_state.transportation = edited_transportation
        
        # Run optimization
        if st.button("Optimize Facility Locations", key="optimize_facilities_btn"):
            from utils.optimization import optimize_facility_location
            
            with st.spinner("Running multi-objective optimization algorithm..."):
                # Prepare data for optimization
                production_sites = []
                for _, row in st.session_state.production_sites.iterrows():
                    production_sites.append({
                        'id': row['Site'],
                        'lat': row['Latitude'],
                        'lon': row['Longitude'],
                        'capacity': row['Production Capacity (tons)'],
                        'product': row['Product Type']
                    })
                
                markets = []
                for _, row in st.session_state.markets.iterrows():
                    markets.append({
                        'id': row['Market'],
                        'lat': row['Latitude'],
                        'lon': row['Longitude'],
                        'demand': row['Demand (tons)'],
                        'priority': row['Priority']
                    })
                
                products = ["Rice", "Vegetables", "Fruits", "Coconut"]
                
                transport_options = []
                for _, row in st.session_state.transportation.iterrows():
                    transport_options.append({
                        'type': row['Type'],
                        'capacity': row['Capacity (tons)'],
                        'cost_per_km': row['Cost per km (LKR)'],
                        'speed': row['Speed (km/h)'],
                        'co2_per_km': row['CO2 per km (kg)']
                    })
                
                objectives = {
                    'cost': cost_weight_norm,
                    'time': time_weight_norm,
                    'sustainability': sustainability_weight_norm
                }
                
                # Run optimization algorithm
                optimization_result = optimize_facility_location(
                    production_sites, 
                    markets, 
                    products, 
                    transport_options, 
                    objectives
                )
                
                # Display results
                st.success("Optimization completed successfully!")
                
                # Display key metrics
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total Transportation Cost", f"LKR {optimization_result['total_cost']:,.2f}")
                with col2:
                    st.metric("Average Transportation Time", f"{optimization_result['total_time'] / len(optimization_result['assignments']):,.1f} hours")
                with col3:
                    st.metric("Total Carbon Footprint", f"{optimization_result['total_carbon']:,.1f} kg CO2")
                
                # Display optimized assignments
                st.subheader("Optimized Supply Chain Assignments")
                
                assignments_df = pd.DataFrame(optimization_result['assignments'])
                assignments_df['distance'] = assignments_df['distance'].round(1)
                assignments_df['cost'] = assignments_df['cost'].round(2)
                assignments_df['time'] = assignments_df['time'].round(2)
                assignments_df['carbon'] = assignments_df['carbon'].round(2)
                
                st.dataframe(assignments_df, use_container_width=True)
                
                # Visualize the optimized network on a map
                st.subheader("Optimized Supply Chain Network Map")
                
                # Create a map centered at Sri Lanka
                m = folium.Map(location=[7.8731, 80.7718], zoom_start=8)
                
                # Add markers for production sites
                for site in production_sites:
                    folium.Marker(
                        location=[site['lat'], site['lon']],
                        popup=folium.Popup(f"<h4>{site['id']}</h4><b>Production:</b> {site['capacity']} tons<br><b>Product:</b> {site['product']}", max_width=300),
                        tooltip=f"Production: {site['id']}",
                        icon=folium.Icon(color="green", icon="leaf")
                    ).add_to(m)
                
                # Add markers for markets
                for market in markets:
                    folium.Marker(
                        location=[market['lat'], market['lon']],
                        popup=folium.Popup(f"<h4>{market['id']}</h4><b>Demand:</b> {market['demand']} tons<br><b>Priority:</b> {market['priority']}", max_width=300),
                        tooltip=f"Market: {market['id']}",
                        icon=folium.Icon(color="red", icon="shopping-cart")
                    ).add_to(m)
                
                # Add lines for assignments
                for assignment in optimization_result['assignments']:
                    # Get coordinates
                    prod_site = next((s for s in production_sites if s['id'] == assignment['production_site']), None)
                    market_site = next((m for m in markets if m['id'] == assignment['market']), None)
                    
                    if prod_site and market_site:
                        # Add a line with popup showing details
                        popup_html = f"""
                        <h4>Route Details</h4>
                        <b>From:</b> {assignment['production_site']}<br>
                        <b>To:</b> {assignment['market']}<br>
                        <b>Distance:</b> {assignment['distance']:.1f} km<br>
                        <b>Cost:</b> LKR {assignment['cost']:.2f}<br>
                        <b>Time:</b> {assignment['time']:.2f} hours<br>
                        <b>Carbon:</b> {assignment['carbon']:.2f} kg CO2
                        """
                        
                        folium.PolyLine(
                            locations=[[prod_site['lat'], prod_site['lon']], [market_site['lat'], market_site['lon']]],
                            color="blue",
                            weight=2,
                            opacity=0.7,
                            popup=folium.Popup(popup_html, max_width=300)
                        ).add_to(m)
                
                folium_static(m)
                
                # Recommendations
                st.subheader("Recommendations")
                
                # Calculate metrics for recommendations
                total_demand = sum(m['demand'] for m in markets)
                total_production = sum(s['capacity'] for s in production_sites)
                avg_distance = optimization_result['average_distance']
                
                # Generate recommendations
                recommendations = []
                
                if total_production < total_demand * 1.2:
                    recommendations.append("⚠️ **Production Capacity:** Current production capacity is less than 120% of demand. Consider increasing production capacity to provide a safety margin.")
                
                if avg_distance > 100:
                    recommendations.append("⚠️ **Transportation Distances:** Average transportation distance is high. Consider adding intermediate storage facilities to reduce transportation costs and times.")
                
                if cost_weight_norm > 0.5:
                    recommendations.append("💡 **Cost Optimization:** Since cost is your primary objective, consider using larger vehicles for longer routes to benefit from economies of scale.")
                
                if time_weight_norm > 0.5:
                    recommendations.append("💡 **Time Optimization:** Since time is your primary objective, consider implementing just-in-time delivery systems and prioritize faster transportation methods.")
                
                if sustainability_weight_norm > 0.5:
                    recommendations.append("💡 **Sustainability:** Since sustainability is your primary objective, consider investing in more fuel-efficient vehicles and optimizing load factors to reduce emissions per ton-km.")
                
                for rec in recommendations:
                    st.markdown(rec)
    
    with net_tab2:
        st.write("Design and optimize your distribution network flow for maximum efficiency and minimum cost.")
        
        # Network flow optimization
        st.subheader("Distribution Network Flow Optimization")
        
        # Distribution targets
        col1, col2 = st.columns(2)
        with col1:
            optimization_target = st.selectbox(
                "Optimization Target",
                ["Minimize Cost", "Minimize Time", "Minimize Carbon Footprint", "Balance All Factors"]
            )
        with col2:
            service_level_target = st.selectbox(
                "Service Level Target",
                ["95% of demand fulfilled", "98% of demand fulfilled", "100% of demand fulfilled"]
            )
        
        # Network complexity
        col1, col2 = st.columns(2)
        with col1:
            include_intermediate = st.checkbox("Include Intermediate Distribution Centers", value=True)
        with col2:
            enable_multi_modal = st.checkbox("Enable Multi-Modal Transportation", value=False)
        
        # Budget constraint
        budget_constraint = st.slider("Distribution Budget Constraint (Million LKR)", 1.0, 50.0, 10.0, step=0.5)
        
        # Run network optimization
        if st.button("Optimize Distribution Network", key="optimize_network_btn"):
            from utils.optimization import optimize_distribution_network
            
            with st.spinner("Running network flow optimization algorithm..."):
                # Prepare data for optimization
                # Get data from previous tab if available
                nodes = []
                
                # Add production sites as supply nodes
                for _, row in st.session_state.production_sites.iterrows():
                    nodes.append({
                        'id': row['Site'],
                        'lat': row['Latitude'],
                        'lon': row['Longitude'],
                        'type': 'supply'
                    })
                
                # Add potential facilities as potential facility nodes
                for _, row in st.session_state.facilities.iterrows():
                    nodes.append({
                        'id': row['Facility'],
                        'lat': row['Latitude'],
                        'lon': row['Longitude'],
                        'type': 'potential_facility'
                    })
                
                # Add markets as demand nodes
                for _, row in st.session_state.markets.iterrows():
                    nodes.append({
                        'id': row['Market'],
                        'lat': row['Latitude'],
                        'lon': row['Longitude'],
                        'type': 'demand'
                    })
                
                # Create transport costs dictionary
                transport_costs = {}
                for i, node1 in enumerate(nodes):
                    for j, node2 in enumerate(nodes):
                        if i != j:
                            # Calculate distance
                            from utils.optimization import calculate_distance
                            distance = calculate_distance(
                                node1['lat'], node1['lon'],
                                node2['lat'], node2['lon']
                            )
                            
                            # Calculate base transport cost (simplified)
                            base_cost = distance * 100  # 100 LKR per km
                            
                            # Add to transport costs dictionary
                            transport_costs[(node1['id'], node2['id'])] = base_cost
                
                # Create fixed costs dictionary
                fixed_costs = {}
                for node in nodes:
                    if node['type'] == 'potential_facility':
                        matching_row = st.session_state.facilities[st.session_state.facilities['Facility'] == node['id']]
                        if not matching_row.empty:
                            fixed_costs[node['id']] = matching_row['Fixed Cost (LKR)'].values[0]
                        else:
                            fixed_costs[node['id']] = 300000  # Default cost
                
                # Create capacities dictionary
                capacities = {}
                for node in nodes:
                    if node['type'] == 'potential_facility':
                        matching_row = st.session_state.facilities[st.session_state.facilities['Facility'] == node['id']]
                        if not matching_row.empty:
                            capacities[node['id']] = matching_row['Capacity (tons)'].values[0]
                        else:
                            capacities[node['id']] = 1000  # Default capacity
                
                # Create demands dictionary
                demands = {}
                for node in nodes:
                    if node['type'] == 'demand':
                        matching_row = st.session_state.markets[st.session_state.markets['Market'] == node['id']]
                        if not matching_row.empty:
                            demands[node['id']] = matching_row['Demand (tons)'].values[0]
                        else:
                            demands[node['id']] = 500  # Default demand
                
                # Run optimization
                network_result = optimize_distribution_network(
                    nodes, 
                    transport_costs, 
                    fixed_costs, 
                    capacities, 
                    demands
                )
                
                # Display results
                st.success("Distribution network optimization completed successfully!")
                
                # Display key metrics
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total Network Cost", f"LKR {network_result['total_cost']:,.2f}")
                with col2:
                    fulfilled_percent = (network_result['total_satisfied_demand'] / sum(demands.values())) * 100
                    st.metric("Demand Fulfillment", f"{fulfilled_percent:.1f}%")
                with col3:
                    facility_count = len(network_result['open_facilities'])
                    st.metric("Open Facilities", facility_count)
                
                # Display open facilities
                st.subheader("Optimized Facility Locations")
                
                # Create a DataFrame for open facilities
                open_facilities_data = []
                for facility_id in network_result['open_facilities']:
                    # Find facility in our nodes list
                    facility = next((n for n in nodes if n['id'] == facility_id), None)
                    if facility:
                        capacity = capacities.get(facility_id, 0)
                        fixed_cost = fixed_costs.get(facility_id, 0)
                        
                        # Calculate utilization
                        total_flow = 0
                        for demand_node, assignments in network_result['assignments'].items():
                            for assignment in assignments:
                                if assignment['facility'] == facility_id:
                                    total_flow += assignment['quantity']
                        
                        utilization = (total_flow / capacity) * 100 if capacity > 0 else 0
                        
                        open_facilities_data.append({
                            "Facility": facility_id,
                            "Capacity (tons)": capacity,
                            "Fixed Cost (LKR)": fixed_cost,
                            "Utilization (%)": utilization
                        })
                
                open_facilities_df = pd.DataFrame(open_facilities_data)
                st.dataframe(open_facilities_df, use_container_width=True)
                
                # Display flow assignments
                st.subheader("Product Flow Assignments")
                
                # Create a DataFrame for assignments
                assignments_data = []
                for demand_node, assignments in network_result['assignments'].items():
                    for assignment in assignments:
                        # Find the facility and demand node
                        facility = next((n for n in nodes if n['id'] == assignment['facility']), None)
                        demand = next((n for n in nodes if n['id'] == demand_node), None)
                        
                        if facility and demand:
                            # Calculate distance
                            distance = calculate_distance(
                                facility['lat'], facility['lon'],
                                demand['lat'], demand['lon']
                            )
                            
                            assignments_data.append({
                                "From": assignment['facility'],
                                "To": demand_node,
                                "Quantity (tons)": assignment['quantity'],
                                "Distance (km)": round(distance, 1),
                                "Transportation Cost": round(assignment['cost'], 2)
                            })
                
                assignments_df = pd.DataFrame(assignments_data)
                st.dataframe(assignments_df, use_container_width=True)
                
                # Visualize the optimized network on a map
                st.subheader("Optimized Distribution Network Map")
                
                # Create a map centered at Sri Lanka
                m = folium.Map(location=[7.8731, 80.7718], zoom_start=8)
                
                # Add markers for all nodes
                for node in nodes:
                    if node['type'] == 'supply':
                        # Production site
                        folium.Marker(
                            location=[node['lat'], node['lon']],
                            popup=node['id'],
                            tooltip=f"Production: {node['id']}",
                            icon=folium.Icon(color="green", icon="leaf")
                        ).add_to(m)
                    elif node['type'] == 'demand':
                        # Market
                        folium.Marker(
                            location=[node['lat'], node['lon']],
                            popup=node['id'],
                            tooltip=f"Market: {node['id']}",
                            icon=folium.Icon(color="red", icon="shopping-cart")
                        ).add_to(m)
                    elif node['type'] == 'potential_facility' and node['id'] in network_result['open_facilities']:
                        # Open facility
                        folium.Marker(
                            location=[node['lat'], node['lon']],
                            popup=node['id'],
                            tooltip=f"Facility: {node['id']}",
                            icon=folium.Icon(color="blue", icon="industry")
                        ).add_to(m)
                
                # Add lines for product flows
                for demand_node, assignments in network_result['assignments'].items():
                    for assignment in assignments:
                        facility_id = assignment['facility']
                        
                        # Find facility and demand node
                        facility = next((n for n in nodes if n['id'] == facility_id), None)
                        demand = next((n for n in nodes if n['id'] == demand_node), None)
                        
                        if facility and demand:
                            # Line thickness based on quantity
                            thickness = max(1, min(10, assignment['quantity'] / 100))
                            
                            # Popup info
                            popup_html = f"""
                            <h4>Flow Details</h4>
                            <b>From:</b> {facility_id}<br>
                            <b>To:</b> {demand_node}<br>
                            <b>Quantity:</b> {assignment['quantity']} tons<br>
                            <b>Cost:</b> LKR {assignment['cost']:.2f}
                            """
                            
                            folium.PolyLine(
                                locations=[[facility['lat'], facility['lon']], [demand['lat'], demand['lon']]],
                                color="blue",
                                weight=thickness,
                                opacity=0.7,
                                popup=folium.Popup(popup_html, max_width=300)
                            ).add_to(m)
                
                folium_static(m)
                
                # Recommendations
                st.subheader("Distribution Network Recommendations")
                
                # Generate recommendations
                recommendations = []
                
                # Facility recommendations
                facility_utilization = sum(row['Utilization (%)'] for _, row in open_facilities_df.iterrows()) / len(open_facilities_df) if len(open_facilities_df) > 0 else 0
                
                if facility_utilization < 70:
                    recommendations.append("⚠️ **Facility Utilization:** Average facility utilization is low. Consider consolidating shipments or reducing the number of open facilities.")
                
                if facility_utilization > 90:
                    recommendations.append("⚠️ **Facility Capacity:** Facilities are running near capacity. Consider expanding capacity or opening additional facilities to avoid bottlenecks.")
                
                # Cost recommendations
                budget_usage = network_result['total_cost'] / (budget_constraint * 1000000) * 100
                
                if budget_usage > 95:
                    recommendations.append("⚠️ **Budget:** Your distribution network is using almost all of your budget. Consider prioritizing high-margin products or exploring cost-saving measures.")
                
                # Service level recommendations
                if network_result['total_unsatisfied_demand'] > 0:
                    recommendations.append(f"⚠️ **Demand Coverage:** {network_result['total_unsatisfied_demand']} tons of demand could not be satisfied with current constraints. Consider increasing capacity or budget.")
                
                # General recommendations
                recommendations.append("💡 **Seasonal Planning:** Consider seasonal variations in demand when planning facility operations and transportation capacity.")
                
                recommendations.append("💡 **Risk Management:** Evaluate contingency plans for supply chain disruptions at critical facilities.")
                
                # Display recommendations
                for rec in recommendations:
                    st.markdown(rec)

def render_network_optimization():
    st.markdown("### Supply Chain Network Optimization")
    st.write("Design and optimize your agricultural supply chain network for maximum efficiency.")
    
    # Create tabs for different network optimization features
    net_tab1, net_tab2 = st.tabs(["Facility Location Optimization", "Distribution Network Design"])
    
    with net_tab1:
        st.write("Determine optimal locations for facilities (warehouses, processing centers) within your supply chain.")
        
        # Optimization objectives
        st.subheader("Optimization Objectives")
        st.write("Set the relative importance of different objectives:")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            cost_weight = st.slider("Cost Minimization", 0, 100, 33, key="cost_weight")
        with col2:
            time_weight = st.slider("Time Minimization", 0, 100, 33, key="time_weight")
        with col3:
            sustainability_weight = st.slider("Sustainability", 0, 100, 34, key="sustainability_weight")
        
        # Normalize weights to sum to 1
        total_weight = cost_weight + time_weight + sustainability_weight
        if total_weight > 0:
            cost_weight_norm = cost_weight / total_weight
            time_weight_norm = time_weight / total_weight
            sustainability_weight_norm = sustainability_weight / total_weight
        else:
            cost_weight_norm = time_weight_norm = sustainability_weight_norm = 1/3
        
        # Display the network setup
        st.subheader("Supply Chain Network")
        
        # Source nodes (production sites)
        st.write("**Source Locations (Production Sites)**")
        
        # Create expandable section for production sites
        with st.expander("Production Sites", expanded=False):
            # Sample production sites for Sri Lanka
            if 'production_sites' not in st.session_state:
                st.session_state.production_sites = pd.DataFrame({
                    "Site": ["Polonnaruwa Farm", "Anuradhapura Farm", "Jaffna Agricultural Zone", "Ampara Rice Fields", "Kurunegala Plantation"],
                    "Latitude": [7.9403, 8.3119, 9.6615, 7.2916, 7.4867],
                    "Longitude": [81.0188, 80.4037, 80.0255, 81.6796, 80.3643],
                    "Production Capacity (tons)": [1000, 800, 500, 700, 600],
                    "Product Type": ["Rice", "Rice", "Vegetables", "Rice", "Coconut"]
                })
            
            edited_production = st.data_editor(
                st.session_state.production_sites,
                use_container_width=True,
                num_rows="fixed",
                key="production_editor"
            )
            
            st.session_state.production_sites = edited_production
        
        # Potential facility locations
        st.write("**Potential Facility Locations**")
        
        with st.expander("Potential Facilities", expanded=False):
            # Sample facility locations
            if 'facilities' not in st.session_state:
                st.session_state.facilities = pd.DataFrame({
                    "Facility": ["Colombo Central Warehouse", "Kandy Distribution Center", "Galle Storage Hub", "Trincomalee Facility", "Ratnapura Warehouse"],
                    "Latitude": [6.9271, 7.2906, 6.0535, 8.5874, 6.6949],
                    "Longitude": [79.8612, 80.6337, 80.2210, 81.2152, 80.3855],
                    "Capacity (tons)": [2000, 1500, 1000, 1200, 800],
                    "Fixed Cost (LKR)": [500000, 350000, 300000, 320000, 280000]
                })
            
            edited_facilities = st.data_editor(
                st.session_state.facilities,
                use_container_width=True,
                num_rows="fixed",
                key="facilities_editor"
            )
            
            st.session_state.facilities = edited_facilities
        
        # Demand locations (markets)
        st.write("**Demand Locations (Markets)**")
        
        with st.expander("Market Locations", expanded=False):
            # Sample market locations
            if 'markets' not in st.session_state:
                st.session_state.markets = pd.DataFrame({
                    "Market": ["Colombo Market", "Kandy Market", "Galle Market", "Jaffna Market", "Batticaloa Market"],
                    "Latitude": [6.9271, 7.2906, 6.0535, 9.6615, 7.7102],
                    "Longitude": [79.8612, 80.6337, 80.2210, 80.0255, 81.6924],
                    "Demand (tons)": [1500, 800, 500, 400, 300],
                    "Priority": ["High", "Medium", "Medium", "Low", "Low"]
                })
            
            edited_markets = st.data_editor(
                st.session_state.markets,
                use_container_width=True,
                num_rows="fixed",
                key="markets_editor"
            )
            
            st.session_state.markets = edited_markets
        
        # Transportation options
        st.write("**Transportation Options**")
        
        with st.expander("Transportation Options", expanded=False):
            # Sample transportation options
            if 'transportation' not in st.session_state:
                st.session_state.transportation = pd.DataFrame({
                    "Type": ["Small Truck", "Medium Truck", "Large Truck", "Refrigerated Truck", "Van"],
                    "Capacity (tons)": [1, 5, 10, 3, 0.5],
                    "Cost per km (LKR)": [75, 100, 150, 120, 50],
                    "Speed (km/h)": [60, 55, 45, 50, 65],
                    "CO2 per km (kg)": [0.5, 0.8, 1.2, 1.0, 0.3]
                })
            
            edited_transportation = st.data_editor(
                st.session_state.transportation,
                use_container_width=True,
                num_rows="fixed",
                key="transportation_editor"
            )
            
            st.session_state.transportation = edited_transportation
        
        # Run optimization
        if st.button("Optimize Facility Locations", key="optimize_facilities_btn"):
            from utils.optimization import optimize_facility_location
            
            with st.spinner("Running multi-objective optimization algorithm..."):
                # Prepare data for optimization
                production_sites = []
                for _, row in edited_production.iterrows():
                    production_sites.append({
                        'id': row['Site'],
                        'lat': row['Latitude'],
                        'lon': row['Longitude'],
                        'capacity': row['Production Capacity (tons)'],
                        'product': row['Product Type']
                    })
                
                markets = []
                for _, row in edited_markets.iterrows():
                    markets.append({
                        'id': row['Market'],
                        'lat': row['Latitude'],
                        'lon': row['Longitude'],
                        'demand': row['Demand (tons)'],
                        'priority': row['Priority']
                    })
                
                products = ["Rice", "Vegetables", "Fruits", "Coconut"]
                
                transport_options = []
                for _, row in edited_transportation.iterrows():
                    transport_options.append({
                        'type': row['Type'],
                        'capacity': row['Capacity (tons)'],
                        'cost_per_km': row['Cost per km (LKR)'],
                        'speed': row['Speed (km/h)'],
                        'co2_per_km': row['CO2 per km (kg)']
                    })
                
                objectives = {
                    'cost': cost_weight_norm,
                    'time': time_weight_norm,
                    'sustainability': sustainability_weight_norm
                }
                
                # Run optimization algorithm
                optimization_result = optimize_facility_location(
                    production_sites, 
                    markets, 
                    products, 
                    transport_options, 
                    objectives
                )
                
                # Display results
                st.success("Optimization completed successfully!")
                
                # Display key metrics
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total Transportation Cost", f"LKR {optimization_result['total_cost']:,.2f}")
                with col2:
                    st.metric("Average Transportation Time", f"{optimization_result['total_time'] / len(optimization_result['assignments']):,.1f} hours")
                with col3:
                    st.metric("Total Carbon Footprint", f"{optimization_result['total_carbon']:,.1f} kg CO2")
                
                # Display optimized assignments
                st.subheader("Optimized Supply Chain Assignments")
                
                assignments_df = pd.DataFrame(optimization_result['assignments'])
                assignments_df['distance'] = assignments_df['distance'].round(1)
                assignments_df['cost'] = assignments_df['cost'].round(2)
                assignments_df['time'] = assignments_df['time'].round(2)
                assignments_df['carbon'] = assignments_df['carbon'].round(2)
                
                st.dataframe(assignments_df, use_container_width=True)
                
                # Visualize the optimized network on a map
                st.subheader("Optimized Supply Chain Network Map")
                
                # Create a map centered at Sri Lanka
                m = folium.Map(location=[7.8731, 80.7718], zoom_start=8)
                
                # Add markers for production sites
                for site in production_sites:
                    folium.Marker(
                        location=[site['lat'], site['lon']],
                        popup=folium.Popup(f"<h4>{site['id']}</h4><b>Production:</b> {site['capacity']} tons<br><b>Product:</b> {site['product']}", max_width=300),
                        tooltip=f"Production: {site['id']}",
                        icon=folium.Icon(color="green", icon="leaf")
                    ).add_to(m)
                
                # Add markers for markets
                for market in markets:
                    folium.Marker(
                        location=[market['lat'], market['lon']],
                        popup=folium.Popup(f"<h4>{market['id']}</h4><b>Demand:</b> {market['demand']} tons<br><b>Priority:</b> {market['priority']}", max_width=300),
                        tooltip=f"Market: {market['id']}",
                        icon=folium.Icon(color="red", icon="shopping-cart")
                    ).add_to(m)
                
                # Add lines for assignments
                for assignment in optimization_result['assignments']:
                    # Get coordinates
                    prod_site = next((s for s in production_sites if s['id'] == assignment['production_site']), None)
                    market_site = next((m for m in markets if m['id'] == assignment['market']), None)
                    
                    if prod_site and market_site:
                        # Add a line with popup showing details
                        popup_html = f"""
                        <h4>Route Details</h4>
                        <b>From:</b> {assignment['production_site']}<br>
                        <b>To:</b> {assignment['market']}<br>
                        <b>Distance:</b> {assignment['distance']:.1f} km<br>
                        <b>Cost:</b> LKR {assignment['cost']:.2f}<br>
                        <b>Time:</b> {assignment['time']:.2f} hours<br>
                        <b>Carbon:</b> {assignment['carbon']:.2f} kg CO2
                        """
                        
                        folium.PolyLine(
                            locations=[[prod_site['lat'], prod_site['lon']], [market_site['lat'], market_site['lon']]],
                            color="blue",
                            weight=2,
                            opacity=0.7,
                            popup=folium.Popup(popup_html, max_width=300)
                        ).add_to(m)
                
                folium_static(m)
                
                # Recommendations
                st.subheader("Recommendations")
                
                # Calculate metrics for recommendations
                total_demand = sum(m['demand'] for m in markets)
                total_production = sum(s['capacity'] for s in production_sites)
                avg_distance = optimization_result['average_distance']
                
                # Generate recommendations
                recommendations = []
                
                if total_production < total_demand * 1.2:
                    recommendations.append("⚠️ **Production Capacity:** Current production capacity is less than 120% of demand. Consider increasing production capacity to provide a safety margin.")
                
                if avg_distance > 100:
                    recommendations.append("⚠️ **Transportation Distances:** Average transportation distance is high. Consider adding intermediate storage facilities to reduce transportation costs and times.")
                
                if cost_weight_norm > 0.5:
                    recommendations.append("💡 **Cost Optimization:** Since cost is your primary objective, consider using larger vehicles for longer routes to benefit from economies of scale.")
                
                if time_weight_norm > 0.5:
                    recommendations.append("💡 **Time Optimization:** Since time is your primary objective, consider implementing just-in-time delivery systems and prioritize faster transportation methods.")
                
                if sustainability_weight_norm > 0.5:
                    recommendations.append("💡 **Sustainability:** Since sustainability is your primary objective, consider investing in more fuel-efficient vehicles and optimizing load factors to reduce emissions per ton-km.")
                
                for rec in recommendations:
                    st.markdown(rec)
    
    with net_tab2:
        st.write("Design and optimize your distribution network flow for maximum efficiency and minimum cost.")
        
        # Network flow optimization
        st.subheader("Distribution Network Flow Optimization")
        
        # Distribution targets
        col1, col2 = st.columns(2)
        with col1:
            optimization_target = st.selectbox(
                "Optimization Target",
                ["Minimize Cost", "Minimize Time", "Minimize Carbon Footprint", "Balance All Factors"]
            )
        with col2:
            service_level_target = st.selectbox(
                "Service Level Target",
                ["95% of demand fulfilled", "98% of demand fulfilled", "100% of demand fulfilled"]
            )
        
        # Network complexity
        col1, col2 = st.columns(2)
        with col1:
            include_intermediate = st.checkbox("Include Intermediate Distribution Centers", value=True)
        with col2:
            enable_multi_modal = st.checkbox("Enable Multi-Modal Transportation", value=False)
        
        # Budget constraint
        budget_constraint = st.slider("Distribution Budget Constraint (Million LKR)", 1.0, 50.0, 10.0, step=0.5)
        
        # Run network optimization
        if st.button("Optimize Distribution Network", key="optimize_network_btn"):
            from utils.optimization import optimize_distribution_network, calculate_distance
            
            with st.spinner("Running network flow optimization algorithm..."):
                # Prepare data for optimization
                # Get data from previous tab if available
                nodes = []
                
                # Add production sites as supply nodes
                for _, row in st.session_state.production_sites.iterrows():
                    nodes.append({
                        'id': row['Site'],
                        'lat': row['Latitude'],
                        'lon': row['Longitude'],
                        'type': 'supply'
                    })
                
                # Add potential facilities as potential facility nodes
                for _, row in st.session_state.facilities.iterrows():
                    nodes.append({
                        'id': row['Facility'],
                        'lat': row['Latitude'],
                        'lon': row['Longitude'],
                        'type': 'potential_facility'
                    })
                
                # Add markets as demand nodes
                for _, row in st.session_state.markets.iterrows():
                    nodes.append({
                        'id': row['Market'],
                        'lat': row['Latitude'],
                        'lon': row['Longitude'],
                        'type': 'demand'
                    })
                
                # Create transport costs dictionary
                transport_costs = {}
                for i, node1 in enumerate(nodes):
                    for j, node2 in enumerate(nodes):
                        if i != j:
                            # Calculate distance
                            distance = calculate_distance(
                                node1['lat'], node1['lon'],
                                node2['lat'], node2['lon']
                            )
                            
                            # Calculate base transport cost (simplified)
                            base_cost = distance * 100  # 100 LKR per km
                            
                            # Add to transport costs dictionary
                            transport_costs[(node1['id'], node2['id'])] = base_cost
                
                # Create fixed costs dictionary
                fixed_costs = {}
                for node in nodes:
                    if node['type'] == 'potential_facility':
                        matching_row = st.session_state.facilities[st.session_state.facilities['Facility'] == node['id']]
                        if not matching_row.empty:
                            fixed_costs[node['id']] = matching_row['Fixed Cost (LKR)'].values[0]
                        else:
                            fixed_costs[node['id']] = 300000  # Default cost
                
                # Create capacities dictionary
                capacities = {}
                for node in nodes:
                    if node['type'] == 'potential_facility':
                        matching_row = st.session_state.facilities[st.session_state.facilities['Facility'] == node['id']]
                        if not matching_row.empty:
                            capacities[node['id']] = matching_row['Capacity (tons)'].values[0]
                        else:
                            capacities[node['id']] = 1000  # Default capacity
                
                # Create demands dictionary
                demands = {}
                for node in nodes:
                    if node['type'] == 'demand':
                        matching_row = st.session_state.markets[st.session_state.markets['Market'] == node['id']]
                        if not matching_row.empty:
                            demands[node['id']] = matching_row['Demand (tons)'].values[0]
                        else:
                            demands[node['id']] = 500  # Default demand
                
                # Run optimization
                network_result = optimize_distribution_network(
                    nodes, 
                    transport_costs, 
                    fixed_costs, 
                    capacities, 
                    demands
                )
                
                # Display results
                st.success("Distribution network optimization completed successfully!")
                
                # Display key metrics
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total Network Cost", f"LKR {network_result['total_cost']:,.2f}")
                with col2:
                    fulfilled_percent = (network_result['total_satisfied_demand'] / sum(demands.values())) * 100
                    st.metric("Demand Fulfillment", f"{fulfilled_percent:.1f}%")
                with col3:
                    facility_count = len(network_result['open_facilities'])
                    st.metric("Open Facilities", facility_count)
                
                # Display open facilities
                st.subheader("Optimized Facility Locations")
                
                # Create a DataFrame for open facilities
                open_facilities_data = []
                for facility_id in network_result['open_facilities']:
                    # Find facility in our nodes list
                    facility = next((n for n in nodes if n['id'] == facility_id), None)
                    if facility:
                        capacity = capacities.get(facility_id, 0)
                        fixed_cost = fixed_costs.get(facility_id, 0)
                        
                        # Calculate utilization
                        total_flow = 0
                        for demand_node, assignments in network_result['assignments'].items():
                            for assignment in assignments:
                                if assignment['facility'] == facility_id:
                                    total_flow += assignment['quantity']
                        
                        utilization = (total_flow / capacity) * 100 if capacity > 0 else 0
                        
                        open_facilities_data.append({
                            "Facility": facility_id,
                            "Capacity (tons)": capacity,
                            "Fixed Cost (LKR)": fixed_cost,
                            "Utilization (%)": utilization
                        })
                
                open_facilities_df = pd.DataFrame(open_facilities_data)
                st.dataframe(open_facilities_df, use_container_width=True)
                
                # Display flow assignments
                st.subheader("Product Flow Assignments")
                
                # Create a DataFrame for assignments
                assignments_data = []
                for demand_node, assignments in network_result['assignments'].items():
                    for assignment in assignments:
                        # Find the facility and demand node
                        facility = next((n for n in nodes if n['id'] == assignment['facility']), None)
                        demand = next((n for n in nodes if n['id'] == demand_node), None)
                        
                        if facility and demand:
                            # Calculate distance
                            distance = calculate_distance(
                                facility['lat'], facility['lon'],
                                demand['lat'], demand['lon']
                            )
                            
                            assignments_data.append({
                                "From": assignment['facility'],
                                "To": demand_node,
                                "Quantity (tons)": assignment['quantity'],
                                "Distance (km)": round(distance, 1),
                                "Transportation Cost": round(assignment['cost'], 2)
                            })
                
                assignments_df = pd.DataFrame(assignments_data)
                st.dataframe(assignments_df, use_container_width=True)
                
                # Visualize the optimized network on a map
                st.subheader("Optimized Distribution Network Map")
                
                # Create a map centered at Sri Lanka
                m = folium.Map(location=[7.8731, 80.7718], zoom_start=8)
                
                # Add markers for all nodes
                for node in nodes:
                    if node['type'] == 'supply':
                        # Production site
                        folium.Marker(
                            location=[node['lat'], node['lon']],
                            popup=node['id'],
                            tooltip=f"Production: {node['id']}",
                            icon=folium.Icon(color="green", icon="leaf")
                        ).add_to(m)
                    elif node['type'] == 'demand':
                        # Market
                        folium.Marker(
                            location=[node['lat'], node['lon']],
                            popup=node['id'],
                            tooltip=f"Market: {node['id']}",
                            icon=folium.Icon(color="red", icon="shopping-cart")
                        ).add_to(m)
                    elif node['type'] == 'potential_facility' and node['id'] in network_result['open_facilities']:
                        # Open facility
                        folium.Marker(
                            location=[node['lat'], node['lon']],
                            popup=node['id'],
                            tooltip=f"Facility: {node['id']}",
                            icon=folium.Icon(color="blue", icon="industry")
                        ).add_to(m)
                
                # Add lines for product flows
                for demand_node, assignments in network_result['assignments'].items():
                    for assignment in assignments:
                        facility_id = assignment['facility']
                        
                        # Find facility and demand node
                        facility = next((n for n in nodes if n['id'] == facility_id), None)
                        demand = next((n for n in nodes if n['id'] == demand_node), None)
                        
                        if facility and demand:
                            # Line thickness based on quantity
                            thickness = max(1, min(10, assignment['quantity'] / 100))
                            
                            # Popup info
                            popup_html = f"""
                            <h4>Flow Details</h4>
                            <b>From:</b> {facility_id}<br>
                            <b>To:</b> {demand_node}<br>
                            <b>Quantity:</b> {assignment['quantity']} tons<br>
                            <b>Cost:</b> LKR {assignment['cost']:.2f}
                            """
                            
                            folium.PolyLine(
                                locations=[[facility['lat'], facility['lon']], [demand['lat'], demand['lon']]],
                                color="blue",
                                weight=thickness,
                                opacity=0.7,
                                popup=folium.Popup(popup_html, max_width=300)
                            ).add_to(m)
                
                folium_static(m)
                
                # Recommendations
                st.subheader("Distribution Network Recommendations")
                
                # Generate recommendations
                recommendations = []
                
                # Facility recommendations
                facility_utilization = sum(row['Utilization (%)'] for _, row in open_facilities_df.iterrows()) / len(open_facilities_df) if len(open_facilities_df) > 0 else 0
                
                if facility_utilization < 70:
                    recommendations.append("⚠️ **Facility Utilization:** Average facility utilization is low. Consider consolidating shipments or reducing the number of open facilities.")
                
                if facility_utilization > 90:
                    recommendations.append("⚠️ **Facility Capacity:** Facilities are running near capacity. Consider expanding capacity or opening additional facilities to avoid bottlenecks.")
                
                # Cost recommendations
                budget_usage = network_result['total_cost'] / (budget_constraint * 1000000) * 100
                
                if budget_usage > 95:
                    recommendations.append("⚠️ **Budget:** Your distribution network is using almost all of your budget. Consider prioritizing high-margin products or exploring cost-saving measures.")
                
                # Service level recommendations
                if network_result['total_unsatisfied_demand'] > 0:
                    recommendations.append(f"⚠️ **Demand Coverage:** {network_result['total_unsatisfied_demand']} tons of demand could not be satisfied with current constraints. Consider increasing capacity or budget.")
                
                # General recommendations
                recommendations.append("💡 **Seasonal Planning:** Consider seasonal variations in demand when planning facility operations and transportation capacity.")
                
                recommendations.append("💡 **Risk Management:** Evaluate contingency plans for supply chain disruptions at critical facilities.")
                
                # Display recommendations
                for rec in recommendations:
                    st.markdown(rec)

def render_route_optimization():
    st.markdown("### Route Optimization")
    st.write("Calculate the most efficient routes based on different optimization criteria.")
    
    col1, col2 = st.columns(2)
    
    with col1:
        origin = st.selectbox(
            "Starting Point",
            ["Colombo Farm", "Nuwara Eliya Valley", "Matara Farm", "Jaffna Agricultural Center", "Batticaloa Fields"],
            key="route_origin"
        )
    
    with col2:
        destination = st.selectbox(
            "Destination",
            ["Colombo City Market", "Kandy Market", "Galle Market", "Jaffna Market", "Export Terminal"],
            key="route_destination"
        )
    
    # Transportation options
    transport_type = st.selectbox(
        "Transportation Type",
        ["Small Truck (1 ton)", "Medium Truck (5 tons)", "Large Truck (10 tons)", "Refrigerated Truck", "Van (500 kg)"]
    )
    
    optimize_for = st.radio(
        "Optimize For",
        ["Shortest Time", "Lowest Cost", "Lowest Carbon Footprint", "Balance"]
    )

    st.markdown("##### Advanced Options")
    show_advanced = st.checkbox("Show advanced routing options", value=False)
    
    if show_advanced:
        col1, col2 = st.columns(2)
        with col1:
            departure_time = st.time_input("Departure Time", value=datetime.now().replace(hour=8, minute=0))
            avoid_tolls = st.checkbox("Avoid Toll Roads", value=False)
        with col2:
            max_stops = st.number_input("Maximum Intermediate Stops", min_value=0, max_value=5, value=2)
            consider_weather = st.checkbox("Consider Weather Conditions", value=True)
    
    if st.button("Calculate Optimal Route", key="calc_route_btn"):
        with st.spinner("Calculating optimal route using advanced algorithms..."):
            # Import the routing algorithm
            from utils.optimization import calculate_optimal_route
            
            # Get default locations
            locations = get_default_locations()
            
            # Calculate the route using our optimization algorithm
            route_info = calculate_optimal_route(origin, destination, transport_type, optimize_for, locations)
            
            if "error" in route_info:
                st.error(route_info["error"])
            else:
                st.success("Route calculated successfully!")
                
                # Display route information
                st.subheader("Route Details")
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Distance", route_info["distance"])
                    st.metric("Estimated Time", route_info["estimated_time"])
                with col2:
                    st.metric("Estimated Cost", route_info["estimated_cost"])
                    st.metric("Fuel Consumption", route_info["fuel_consumption"])
                with col3:
                    st.metric("Carbon Footprint", route_info["carbon_footprint"])
                    st.metric("Optimal Departure", route_info["optimal_departure"])
                
                # Display optimization explanation
                with st.expander("Why is this route optimal?"):
                    if optimize_for == "Shortest Time":
                        st.write("""
                        This route was optimized to minimize travel time by:
                        - Prioritizing roads with higher speed limits
                        - Avoiding areas with known traffic congestion
                        - Considering vehicle characteristics that affect speed
                        """)
                    elif optimize_for == "Lowest Cost":
                        st.write("""
                        This route was optimized to minimize total cost by:
                        - Balancing fuel consumption and distance
                        - Selecting roads with better fuel efficiency (less hills/stops)
                        - Considering additional costs like tolls and maintenance
                        """)
                    elif optimize_for == "Lowest Carbon Footprint":
                        st.write("""
                        This route was optimized to minimize environmental impact by:
                        - Prioritizing roads with fewer stops/starts to reduce emissions
                        - Considering elevation profiles to minimize fuel consumption
                        - Selecting more direct routes where possible
                        """)
                    else:  # Balance
                        st.write("""
                        This route was optimized with a balanced approach:
                        - 33% weight to time optimization
                        - 33% weight to cost optimization
                        - 34% weight to environmental impact
                        
                        This results in a compromise solution that performs reasonably well across all objectives.
                        """)
                
                # Route map
                st.subheader("Route Map")
                
                # Create a map with the route
                m = folium.Map(location=[7.8731, 80.7718], zoom_start=8)
                
                # Find coordinates for origin and destination
                origin_coords = None
                dest_coords = None
                
                # Try to find the origin and destination in our default locations
                for loc_name, coords in locations.items():
                    if origin.split(" ")[0] in loc_name:
                        origin_coords = [coords["lat"], coords["lon"]]
                    if destination.split(" ")[0] in loc_name:
                        dest_coords = [coords["lat"], coords["lon"]]
            
            # If not found, use approximate coordinates
            if not origin_coords:
                if "Colombo" in origin:
                    origin_coords = [6.9271, 79.8612]
                elif "Nuwara" in origin:
                    origin_coords = [6.9497, 80.7891]
                elif "Matara" in origin:
                    origin_coords = [5.9549, 80.5550]
                elif "Jaffna" in origin:
                    origin_coords = [9.6615, 80.0255]
                elif "Batticaloa" in origin:
                    origin_coords = [7.7941, 81.5390]
                else:
                    origin_coords = [7.8731, 80.7718]  # Default to center of Sri Lanka
            
            if not dest_coords:
                if "Colombo" in destination:
                    dest_coords = [6.9271, 79.8612]
                elif "Kandy" in destination:
                    dest_coords = [7.2906, 80.6337]
                elif "Galle" in destination:
                    dest_coords = [6.0535, 80.2210]
                elif "Jaffna" in destination:
                    dest_coords = [9.6615, 80.0255]
                elif "Export" in destination:
                    dest_coords = [6.9271, 79.8612]  # Assume Export Terminal is in Colombo
                else:
                    dest_coords = [7.8731, 80.7718]  # Default to center of Sri Lanka
            
            # Add markers for origin and destination
            folium.Marker(
                location=origin_coords,
                popup=folium.Popup(f"<h4>{origin}</h4><b>Start Point</b>", max_width=300),
                tooltip=f"Origin: {origin}",
                icon=folium.Icon(color="green", icon="play")
            ).add_to(m)
            
            folium.Marker(
                location=dest_coords,
                popup=folium.Popup(f"<h4>{destination}</h4><b>Destination</b>", max_width=300),
                tooltip=f"Destination: {destination}",
                icon=folium.Icon(color="red", icon="flag")
            ).add_to(m)
            
            # Create waypoints for a more realistic route (simplified)
            waypoints = []
            
            # Add a few waypoints based on the distance between origin and destination
            o_lat, o_lon = origin_coords
            d_lat, d_lon = dest_coords
            
            # Calculate number of waypoints based on distance
            lat_diff = d_lat - o_lat
            lon_diff = d_lon - o_lon
            distance = (lat_diff**2 + lon_diff**2)**0.5
            num_waypoints = max(1, min(5, int(distance * 100)))
            
            for i in range(1, num_waypoints + 1):
                # Create waypoints along a slightly curved path
                progress = i / (num_waypoints + 1)
                lat = o_lat + lat_diff * progress
                lon = o_lon + lon_diff * progress
                
                # Add some randomness to create a more realistic route
                if i != num_waypoints:  # Don't randomize the last point
                    curve_factor = max(abs(lat_diff), abs(lon_diff)) * 0.1
                    rand_lat = random.uniform(-curve_factor, curve_factor)
                    rand_lon = random.uniform(-curve_factor, curve_factor)
                    lat += rand_lat
                    lon += rand_lon
                
                waypoints.append([lat, lon])
            
            # Create the full route path
            route_path = [origin_coords] + waypoints + [dest_coords]
            
            # Add the route line
            folium.PolyLine(
                route_path,
                color="blue",
                weight=4,
                opacity=0.8
            ).add_to(m)
            
            # Add mid-route waypoint markers
            for i, waypoint in enumerate(waypoints, 1):
                folium.CircleMarker(
                    location=waypoint,
                    radius=5,
                    color="orange",
                    fill=True,
                    fill_color="orange",
                    fill_opacity=0.7,
                    tooltip=f"Waypoint {i}"
                ).add_to(m)
            
            folium_static(m)
            
            # Route optimization tips
            st.subheader("Optimization Tips")
            st.info("🕒 **Timing:** Departing at the suggested optimal time can reduce travel time by up to 25% by avoiding traffic congestion.")
            st.info("💰 **Consolidation:** Combining this shipment with others heading to the same region could reduce costs by up to 30%.")
            st.info("🌱 **Sustainability:** Using a fuller truck load would reduce the carbon footprint per kg of product transported.")
    
    # Fleet management section
    st.markdown("---")
    st.subheader("Fleet Management")
    st.write("Monitor and manage your transportation fleet for optimal efficiency.")
    
    # Sample fleet data
    fleet_data = pd.DataFrame({
        "Vehicle ID": ["TRK-001", "TRK-002", "VAN-001", "TRK-003", "TRK-004"],
        "Type": ["Medium Truck", "Large Truck", "Delivery Van", "Refrigerated Truck", "Small Truck"],
        "Capacity": ["5 tons", "10 tons", "500 kg", "3 tons", "1 ton"],
        "Current Location": ["Colombo", "In Transit", "Kandy", "Matara", "Jaffna"],
        "Status": ["Available", "In Use", "Available", "Maintenance", "In Use"],
        "Fuel Level": [85, 45, 90, 70, 60],
        "Last Maintenance": ["2025-03-15", "2025-04-10", "2025-04-22", "2025-02-28", "2025-04-05"]
    })
    
    # Filter options
    fleet_status = st.selectbox(
        "Filter by Status",
        ["All", "Available", "In Use", "Maintenance"]
    )
    
    if fleet_status != "All":
        filtered_fleet = fleet_data[fleet_data["Status"] == fleet_status]
    else:
        filtered_fleet = fleet_data
    
    # Display fleet data
    st.dataframe(filtered_fleet)
    
    # Vehicle utilization chart
    st.subheader("Vehicle Utilization")
    
    utilization_data = pd.DataFrame({
        "Vehicle": ["TRK-001", "TRK-002", "VAN-001", "TRK-003", "TRK-004"],
        "Utilization Rate (%)": [75, 90, 60, 45, 85]
    })
    
    fig = px.bar(
        utilization_data,
        x="Vehicle",
        y="Utilization Rate (%)",
        color="Utilization Rate (%)",
        color_continuous_scale=px.colors.sequential.Viridis,
        title="Fleet Utilization Rate"
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Fuel efficiency chart
    st.subheader("Fuel Efficiency")
    
    fuel_data = pd.DataFrame({
        "Vehicle": ["TRK-001", "TRK-002", "VAN-001", "TRK-003", "TRK-004"],
        "Fuel Efficiency (km/l)": [5.2, 3.8, 10.5, 4.2, 8.3],
        "Average for Type (km/l)": [5.0, 4.0, 11.0, 4.5, 8.0]
    })
    
    fig = px.bar(
        fuel_data,
        x="Vehicle",
        y=["Fuel Efficiency (km/l)", "Average for Type (km/l)"],
        barmode="group",
        title="Fuel Efficiency Comparison"
    )
    
    st.plotly_chart(fig, use_container_width=True)

def render_quality_control():
    st.subheader("Quality Control System")
    st.write("Monitor and manage product quality throughout the supply chain.")
    
    # Quality control checkpoints
    st.markdown("### Quality Control Checkpoints")
    
    # Sample quality control data
    if 'quality_checkpoints' not in st.session_state:
        st.session_state.quality_checkpoints = [
            {
                "id": "QC-001",
                "product_id": "PRD-001",
                "checkpoint": "Harvest Inspection",
                "location": "Colombo Farm",
                "inspector": "K. Perera",
                "timestamp": "2025-04-25 09:30:00",
                "status": "Passed",
                "quality_score": 92,
                "parameters": {
                    "moisture": "12.5%",
                    "purity": "98.2%",
                    "damage": "1.2%",
                    "foreign_matter": "0.6%"
                },
                "notes": "Good quality harvest. Minor moisture variations in some batches."
            },
            {
                "id": "QC-002",
                "product_id": "PRD-001",
                "checkpoint": "Processing Check",
                "location": "Processing Facility",
                "inspector": "S. Fernando",
                "timestamp": "2025-04-26 11:15:00",
                "status": "Passed",
                "quality_score": 88,
                "parameters": {
                    "moisture": "11.8%",
                    "purity": "99.1%",
                    "damage": "0.8%",
                    "foreign_matter": "0.1%"
                },
                "notes": "Processing completed successfully. Moisture levels within acceptable range."
            },
            {
                "id": "QC-003",
                "product_id": "PRD-002",
                "checkpoint": "Harvest Inspection",
                "location": "Nuwara Eliya Valley",
                "inspector": "R. Gunawardena",
                "timestamp": "2025-04-27 08:00:00",
                "status": "Passed with Concerns",
                "quality_score": 78,
                "parameters": {
                    "freshness": "Good",
                    "appearance": "Variable",
                    "size_consistency": "85%",
                    "pest_damage": "5.2%"
                },
                "notes": "Some pest damage noted. Batch segregation recommended for premium and standard quality."
            },
            {
                "id": "QC-004",
                "product_id": "PRD-002",
                "checkpoint": "Packing Inspection",
                "location": "Packing Facility",
                "inspector": "D. Silva",
                "timestamp": "2025-04-28 10:30:00",
                "status": "Passed",
                "quality_score": 85,
                "parameters": {
                    "freshness": "Good",
                    "appearance": "Good",
                    "size_consistency": "90%",
                    "packaging_integrity": "100%"
                },
                "notes": "Lower quality items separated. Packaging completed according to standards."
            },
            {
                "id": "QC-005",
                "product_id": "PRD-003",
                "checkpoint": "Harvest Inspection",
                "location": "Matara Farm",
                "inspector": "A. Wickramasinghe",
                "timestamp": "2025-04-29 08:30:00",
                "status": "Passed",
                "quality_score": 94,
                "parameters": {
                    "ripeness": "Optimal",
                    "appearance": "Excellent",
                    "size_consistency": "92%",
                    "pest_damage": "0.8%"
                },
                "notes": "Excellent quality harvest. Optimal ripeness achieved."
            }
        ]
    
    # Filter by product and checkpoint
    col1, col2 = st.columns(2)
    
    with col1:
        product_filter = st.selectbox(
            "Filter by Product",
            ["All", "PRD-001", "PRD-002", "PRD-003"]
        )
    
    with col2:
        checkpoint_filter = st.selectbox(
            "Filter by Checkpoint",
            ["All", "Harvest Inspection", "Processing Check", "Packing Inspection", "Transport Check", "Arrival Inspection"]
        )
    
    # Apply filters
    filtered_checkpoints = st.session_state.quality_checkpoints
    
    if product_filter != "All":
        filtered_checkpoints = [qc for qc in filtered_checkpoints if qc["product_id"] == product_filter]
    
    if checkpoint_filter != "All":
        filtered_checkpoints = [qc for qc in filtered_checkpoints if qc["checkpoint"] == checkpoint_filter]
    
    # Display filtered checkpoints
    if filtered_checkpoints:
        for checkpoint in filtered_checkpoints:
            # Color-code based on status
            if checkpoint["status"] == "Passed":
                header_color = "green"
            elif checkpoint["status"] == "Passed with Concerns":
                header_color = "orange"
            elif checkpoint["status"] == "Failed":
                header_color = "red"
            else:
                header_color = "blue"
            
            st.markdown(f"<div style='border-left: 5px solid {header_color}; padding-left: 10px;'>", unsafe_allow_html=True)
            
            # Checkpoint header
            st.markdown(f"#### {checkpoint['id']} - {checkpoint['checkpoint']} ({checkpoint['product_id']})")
            st.markdown(f"**Status:** {checkpoint['status']} | **Quality Score:** {checkpoint['quality_score']}/100 | **Location:** {checkpoint['location']}")
            st.markdown(f"**Inspector:** {checkpoint['inspector']} | **Timestamp:** {checkpoint['timestamp']}")
            
            # Parameters measured
            st.markdown("##### Quality Parameters")
            params_df = pd.DataFrame({
                "Parameter": list(checkpoint["parameters"].keys()),
                "Value": list(checkpoint["parameters"].values())
            })
            st.dataframe(params_df)
            
            # Notes
            st.markdown(f"**Notes:** {checkpoint['notes']}")
            st.markdown("</div>", unsafe_allow_html=True)
            st.markdown("---")
    else:
        st.warning("No quality checkpoints match your filter criteria.")
    
    # Add new quality checkpoint form
    st.subheader("Add New Quality Checkpoint")
    
    with st.form("add_checkpoint_form"):
        # Basic information
        checkpoint_id = st.text_input("Checkpoint ID", value=f"QC-{len(st.session_state.quality_checkpoints) + 1:03d}")
        product_id = st.selectbox("Product ID", ["PRD-001", "PRD-002", "PRD-003"])
        checkpoint_type = st.selectbox(
            "Checkpoint Type",
            ["Harvest Inspection", "Processing Check", "Packing Inspection", "Transport Check", "Arrival Inspection"]
        )
        
        col1, col2 = st.columns(2)
        with col1:
            location = st.text_input("Location")
            inspector = st.text_input("Inspector Name")
        
        with col2:
            status = st.selectbox(
                "Status",
                ["Passed", "Passed with Concerns", "Failed", "Pending"]
            )
            quality_score = st.slider("Quality Score", 0, 100, 85)
        
        # Quality parameters (dynamic based on checkpoint type)
        st.markdown("#### Quality Parameters")
        
        if checkpoint_type == "Harvest Inspection":
            param1 = st.text_input("Moisture (%)", "12.0%")
            param2 = st.text_input("Purity (%)", "98.0%")
            param3 = st.text_input("Damage (%)", "1.5%")
            param4 = st.text_input("Foreign Matter (%)", "0.5%")
            
            parameters = {
                "moisture": param1,
                "purity": param2,
                "damage": param3,
                "foreign_matter": param4
            }
        elif checkpoint_type in ["Processing Check", "Packing Inspection"]:
            param1 = st.text_input("Appearance", "Good")
            param2 = st.text_input("Size Consistency (%)", "90%")
            param3 = st.text_input("Packaging Integrity", "100%")
            param4 = st.text_input("Weight Accuracy", "±0.5%")
            
            parameters = {
                "appearance": param1,
                "size_consistency": param2,
                "packaging_integrity": param3,
                "weight_accuracy": param4
            }
        else:  # Transport or Arrival
            param1 = st.text_input("Temperature", "24°C")
            param2 = st.text_input("Humidity", "65%")
            param3 = st.text_input("Physical Damage", "None")
            param4 = st.text_input("Shipping Conditions", "Good")
            
            parameters = {
                "temperature": param1,
                "humidity": param2,
                "physical_damage": param3,
                "shipping_conditions": param4
            }
        
        notes = st.text_area("Notes and Observations")
        
        submit_button = st.form_submit_button("Add Quality Checkpoint")
    
    if submit_button:
        if location and inspector:
            # Create a new quality checkpoint
            new_checkpoint = {
                "id": checkpoint_id,
                "product_id": product_id,
                "checkpoint": checkpoint_type,
                "location": location,
                "inspector": inspector,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "status": status,
                "quality_score": quality_score,
                "parameters": parameters,
                "notes": notes if notes else "No additional notes."
            }
            
            # Add to quality checkpoints
            st.session_state.quality_checkpoints.append(new_checkpoint)
            st.success(f"Quality checkpoint {checkpoint_id} added successfully!")
            st.rerun()
        else:
            st.error("Please fill in all required fields.")
    
    # Quality trends analysis
    st.markdown("---")
    st.subheader("Quality Trends Analysis")
    
    # Prepare data for trends
    if st.session_state.quality_checkpoints:
        quality_data = []
        for checkpoint in st.session_state.quality_checkpoints:
            quality_data.append({
                "id": checkpoint["id"],
                "product_id": checkpoint["product_id"],
                "checkpoint": checkpoint["checkpoint"],
                "timestamp": checkpoint["timestamp"],
                "quality_score": checkpoint["quality_score"]
            })
        
        quality_df = pd.DataFrame(quality_data)
        quality_df["timestamp"] = pd.to_datetime(quality_df["timestamp"])
        quality_df = quality_df.sort_values("timestamp")
        
        # Quality score by product
        st.subheader("Quality Score by Product")
        fig = px.box(
            quality_df,
            x="product_id",
            y="quality_score",
            color="product_id",
            title="Quality Score Distribution by Product"
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Quality score by checkpoint type
        st.subheader("Quality Score by Checkpoint")
        fig = px.bar(
            quality_df.groupby("checkpoint")["quality_score"].mean().reset_index(),
            x="checkpoint",
            y="quality_score",
            color="quality_score",
            color_continuous_scale=px.colors.sequential.Viridis,
            title="Average Quality Score by Checkpoint"
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Not enough quality data to generate trends.")

def render_supply_chain_analytics():
    st.subheader("Supply Chain Analytics")
    st.write("Analyze your supply chain performance and identify opportunities for improvement.")
    
    # Time period selection
    time_period = st.selectbox(
        "Select Time Period",
        ["Last Week", "Last Month", "Last Quarter", "Last Year", "All Time"]
    )
    
    # KPI metrics
    st.markdown("### Key Performance Indicators")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("On-Time Delivery", "92%", "+5%")
    with col2:
        st.metric("Order Accuracy", "98.5%", "+1.2%")
    with col3:
        st.metric("Inventory Turnover", "12.3", "+0.8")
    with col4:
        st.metric("Average Lead Time", "2.3 days", "-0.5 days")
    
    # Supply chain visualization
    st.markdown("### Supply Chain Visualization")
    
    # Create a Sankey diagram of the supply chain flow
    fig = go.Figure(go.Sankey(
        node=dict(
            pad=15,
            thickness=20,
            line=dict(color="black", width=0.5),
            label=["Farms", "Processing Centers", "Distribution Centers", "Retailers", "Exporters", 
                   "Direct Consumers", "Food Services"],
            color=["green", "blue", "orange", "red", "purple", "cyan", "magenta"]
        ),
        link=dict(
            source=[0, 0, 0, 1, 1, 2, 2, 2],
            target=[1, 2, 4, 2, 4, 3, 5, 6],
            value=[80, 10, 10, 70, 10, 50, 20, 10],
            color=["rgba(0,255,0,0.4)", "rgba(0,255,0,0.4)", "rgba(0,255,0,0.4)", 
                   "rgba(0,0,255,0.4)", "rgba(0,0,255,0.4)", "rgba(255,165,0,0.4)", 
                   "rgba(255,165,0,0.4)", "rgba(255,165,0,0.4)"]
        )
    ))
    
    fig.update_layout(
        title_text="Product Flow Across Supply Chain", 
        font_size=12,
        height=500
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Lead time analysis
    st.markdown("### Lead Time Analysis")
    
    # Sample lead time data
    lead_time_data = pd.DataFrame({
        "Supply Chain Stage": ["Farm to Processing", "Processing Time", "Processing to Distribution", 
                              "Distribution to Retailer", "Distribution to Exporter"],
        "Average Time (Days)": [0.8, 1.2, 0.6, 0.9, 1.5],
        "Min Time (Days)": [0.5, 0.8, 0.4, 0.5, 1.0],
        "Max Time (Days)": [1.2, 2.0, 1.0, 1.5, 2.5]
    })
    
    # Create range bar chart for lead times
    fig = go.Figure()
    
    for i, row in lead_time_data.iterrows():
        fig.add_trace(go.Bar(
            name=row["Supply Chain Stage"],
            y=[row["Supply Chain Stage"]],
            x=[row["Average Time (Days)"]],
            orientation='h',
            marker=dict(color='rgba(0, 123, 255, 0.6)')
        ))
        
        # Add error bars for min/max
        fig.add_trace(go.Scatter(
            x=[row["Min Time (Days)"], row["Max Time (Days)"]],
            y=[row["Supply Chain Stage"], row["Supply Chain Stage"]],
            mode='markers',
            marker=dict(color='rgba(0, 0, 0, 0.6)', size=8, symbol='line-ns-open'),
            showlegend=False
        ))
        
        # Add connecting line
        fig.add_trace(go.Scatter(
            x=[row["Min Time (Days)"], row["Max Time (Days)"]],
            y=[row["Supply Chain Stage"], row["Supply Chain Stage"]],
            mode='lines',
            line=dict(color='rgba(0, 0, 0, 0.4)', width=2),
            showlegend=False
        ))
    
    fig.update_layout(
        title="Lead Time Analysis by Supply Chain Stage",
        xaxis_title="Time (Days)",
        barmode='group',
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Bottleneck analysis
    st.markdown("### Bottleneck Analysis")
    
    bottleneck_data = pd.DataFrame({
        "Stage": ["Harvesting", "Processing", "Quality Control", "Packaging", "Transport", "Distribution", "Retail Delivery"],
        "Bottleneck Score": [25, 65, 40, 30, 75, 35, 20],
        "Improvement Potential": ["Low", "High", "Medium", "Low", "High", "Medium", "Low"]
    })
    
    # Create color mapping for improvement potential
    color_map = {"Low": "green", "Medium": "orange", "High": "red"}
    bottleneck_data["Color"] = bottleneck_data["Improvement Potential"].map(color_map)
    
    fig = px.bar(
        bottleneck_data,
        x="Stage",
        y="Bottleneck Score",
        color="Improvement Potential",
        color_discrete_map=color_map,
        title="Supply Chain Bottleneck Analysis"
    )
    
    fig.update_layout(
        xaxis_title="Supply Chain Stage",
        yaxis_title="Bottleneck Score (Higher = More Critical)",
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Cost breakdown analysis
    st.markdown("### Cost Breakdown Analysis")
    
    cost_data = pd.DataFrame({
        "Category": ["Raw Materials", "Labor", "Processing", "Packaging", "Transportation", "Storage", "Administrative"],
        "Percentage": [30, 15, 12, 8, 18, 10, 7]
    })
    
    fig = px.pie(
        cost_data,
        names="Category",
        values="Percentage",
        title="Supply Chain Cost Breakdown"
    )
    
    fig.update_traces(textposition='inside', textinfo='percent+label')
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Recommendations
    st.markdown("### Recommendations for Improvement")
    
    st.info("🚚 **Transportation Optimization:** Our analysis shows that transportation is a major bottleneck. Consider consolidating shipments and optimizing routes to reduce lead time by up to 20%.")
    
    st.info("⚙️ **Processing Efficiency:** The processing stage has high improvement potential. Implementing lean processes could reduce processing time by 25% and costs by 15%.")
    
    st.info("📦 **Inventory Management:** Current inventory turnover ratio is good but could be improved. Consider just-in-time inventory practices for perishable goods to reduce waste and storage costs.")
    
    st.info("🔄 **Order Cycle Optimization:** Reducing the order cycle time can improve customer satisfaction. Consider implementing automated order processing to reduce cycle time by 30%.")