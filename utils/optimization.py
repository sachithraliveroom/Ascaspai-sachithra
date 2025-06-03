"""
Supply Chain Optimization Algorithms

This module contains algorithms for optimizing various aspects of the agricultural supply chain:
- Route optimization for transportation
- Inventory management optimization
- Demand forecasting
- Multi-objective optimization for balancing competing objectives
- Vehicle routing problem (VRP) solutions
- Supply chain network design
- Resilience and risk assessment
"""

import numpy as np
import pandas as pd
import networkx as nx
from scipy.optimize import linear_sum_assignment
from datetime import datetime, timedelta
from statsmodels.tsa.holtwinters import ExponentialSmoothing
import random
import heapq
from collections import defaultdict, deque
from itertools import combinations, permutations
import math

# =============================================================================
# Transportation Route Optimization
# =============================================================================

def calculate_optimal_route(origin, destination, transport_type, optimize_for="Lowest Cost", locations=None):
    """
    Calculate the optimal route between origin and destination based on optimization criteria.
    
    Args:
        origin (str): Starting location
        destination (str): Ending location
        transport_type (str): Type of transportation vehicle
        optimize_for (str): Optimization criterion (Shortest Time, Lowest Cost, Lowest Carbon Footprint, Balance)
        locations (dict): Dictionary of locations with their coordinates
        
    Returns:
        dict: Route information including distance, time, cost, waypoints, etc.
    """
    # If no locations provided, use default Sri Lanka coordinates for demonstration
    if locations is None:
        # Default coordinates for major locations in Sri Lanka
        locations = {
            "Colombo": {"lat": 6.9271, "lon": 79.8612},
            "Kandy": {"lat": 7.2906, "lon": 80.6337},
            "Galle": {"lat": 6.0535, "lon": 80.2210},
            "Jaffna": {"lat": 9.6695, "lon": 80.0089},
            "Batticaloa": {"lat": 7.7102, "lon": 81.6924},
            "Nuwara Eliya": {"lat": 6.9497, "lon": 80.7891},
            "Matara": {"lat": 5.9549, "lon": 80.5550},
            "Anuradhapura": {"lat": 8.3119, "lon": 80.4037},
            "Trincomalee": {"lat": 8.5874, "lon": 81.2152},
            "Ratnapura": {"lat": 6.6949, "lon": 80.3855}
        }
    
    # Extract the main city names from origin and destination
    origin_city = get_city_from_location(origin)
    destination_city = get_city_from_location(destination)
    
    # Create a weighted graph using NetworkX
    G = create_transportation_graph(locations, transport_type, optimize_for)
    
    # Find the shortest path using Dijkstra's algorithm
    if origin_city in G.nodes and destination_city in G.nodes:
        try:
            # Calculate the optimal path based on selected weights
            path = nx.shortest_path(G, origin_city, destination_city, weight='weight')
            path_length = nx.shortest_path_length(G, origin_city, destination_city, weight='weight')
            
            # Calculate other metrics based on the path
            distance, time, cost, carbon, waypoints = extract_path_metrics(G, path, transport_type)
            
            # Return the route information
            route_info = {
                "path": path,
                "distance": f"{distance:.1f} km",
                "estimated_time": format_time(time),
                "estimated_cost": f"Rs. {cost:.2f}",
                "fuel_consumption": f"{distance * get_fuel_consumption_rate(transport_type):.1f} liters",
                "carbon_footprint": f"{carbon:.1f} kg CO2",
                "optimal_departure": calculate_optimal_departure_time(time),
                "waypoints": waypoints
            }
            
            return route_info
        except nx.NetworkXNoPath:
            return {"error": "No path found between the specified locations."}
    else:
        return {"error": "Origin or destination not found in the transportation network."}

def get_city_from_location(location):
    """Extract the main city name from a location string"""
    # Handle different location formats
    if "Farm" in location or "Market" in location or "Terminal" in location or "Center" in location or "Fields" in location:
        return location.split(" ")[0]  # "Colombo Farm" -> "Colombo"
    return location

def create_transportation_graph(locations, transport_type, optimize_for):
    """Create a weighted graph for transportation network"""
    G = nx.Graph()
    
    # Add nodes for each location
    for location in locations:
        G.add_node(location, pos=(locations[location]["lon"], locations[location]["lat"]))
    
    # Add edges between locations with appropriate weights
    for origin in locations:
        for destination in locations:
            if origin != destination:
                # Calculate distance in kilometers using Haversine formula
                distance = calculate_distance(
                    locations[origin]["lat"], locations[origin]["lon"],
                    locations[destination]["lat"], locations[destination]["lon"]
                )
                
                # Skip if locations are too far apart (direct connection not feasible)
                if distance > 150:  # Skip connections longer than 150km
                    continue
                
                # Calculate metrics based on distance and vehicle type
                time_hours = distance / get_avg_speed(transport_type)
                cost = calculate_transport_cost(distance, transport_type)
                carbon = calculate_carbon_footprint(distance, transport_type)
                
                # Set edge weight based on optimization criteria
                if optimize_for == "Shortest Time":
                    weight = time_hours
                elif optimize_for == "Lowest Cost":
                    weight = cost / 5000  # Normalize cost
                elif optimize_for == "Lowest Carbon Footprint":
                    weight = carbon / 100  # Normalize carbon footprint
                else:  # Balance
                    # Normalize and combine all factors
                    norm_time = time_hours / 5  # Assuming 5 hours is a reference
                    norm_cost = cost / 10000  # Assuming 10,000 LKR is a reference
                    norm_carbon = carbon / 200  # Assuming 200kg CO2 is a reference
                    weight = (norm_time + norm_cost + norm_carbon) / 3
                
                # Add edge with all relevant attributes
                G.add_edge(
                    origin, destination, 
                    weight=weight,
                    distance=distance,
                    time=time_hours,
                    cost=cost,
                    carbon=carbon
                )
    
    return G

def calculate_distance(lat1, lon1, lat2, lon2):
    """Calculate the distance between two points using Haversine formula"""
    import math
    
    # Convert latitude and longitude from degrees to radians
    lat1 = math.radians(lat1)
    lon1 = math.radians(lon1)
    lat2 = math.radians(lat2)
    lon2 = math.radians(lon2)
    
    # Haversine formula
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    r = 6371  # Radius of earth in kilometers
    return c * r

def get_avg_speed(transport_type):
    """Get average speed for different transport types in km/h"""
    speeds = {
        "Small Truck (1 ton)": 60,
        "Medium Truck (5 tons)": 55,
        "Large Truck (10 tons)": 45,
        "Refrigerated Truck": 50,
        "Van (500 kg)": 65
    }
    return speeds.get(transport_type, 50)

def get_fuel_consumption_rate(transport_type):
    """Get fuel consumption rate in liters per km"""
    rates = {
        "Small Truck (1 ton)": 0.15,
        "Medium Truck (5 tons)": 0.25,
        "Large Truck (10 tons)": 0.35,
        "Refrigerated Truck": 0.30,
        "Van (500 kg)": 0.10
    }
    return rates.get(transport_type, 0.20)

def calculate_transport_cost(distance, transport_type):
    """Calculate transportation cost based on distance and vehicle type"""
    # Base cost per km for different transport types (in LKR)
    base_cost_per_km = {
        "Small Truck (1 ton)": 75,
        "Medium Truck (5 tons)": 100,
        "Large Truck (10 tons)": 150,
        "Refrigerated Truck": 120,
        "Van (500 kg)": 50
    }
    
    # Fuel cost calculation
    fuel_price_per_liter = 350  # LKR
    fuel_consumption = distance * get_fuel_consumption_rate(transport_type)
    fuel_cost = fuel_consumption * fuel_price_per_liter
    
    # Driver and maintenance costs
    base_cost = base_cost_per_km.get(transport_type, 100) * distance
    
    # Total cost with some randomness to simulate real-world variations
    random_factor = random.uniform(0.95, 1.05)
    total_cost = (fuel_cost + base_cost) * random_factor
    
    return total_cost

def calculate_carbon_footprint(distance, transport_type):
    """Calculate carbon footprint in kg CO2 based on distance and vehicle type"""
    # CO2 emissions in kg per km for different transport types
    emissions_per_km = {
        "Small Truck (1 ton)": 0.5,
        "Medium Truck (5 tons)": 0.8,
        "Large Truck (10 tons)": 1.2,
        "Refrigerated Truck": 1.0,
        "Van (500 kg)": 0.3
    }
    
    return distance * emissions_per_km.get(transport_type, 0.7)

def extract_path_metrics(G, path, transport_type):
    """Extract metrics from the calculated path"""
    total_distance = 0
    total_time = 0
    total_cost = 0
    total_carbon = 0
    waypoints = []
    
    # Calculate cumulative metrics along the path
    for i in range(len(path) - 1):
        origin = path[i]
        destination = path[i+1]
        
        # Get edge data
        edge_data = G.get_edge_data(origin, destination)
        
        # Accumulate metrics
        total_distance += edge_data["distance"]
        total_time += edge_data["time"]
        total_cost += edge_data["cost"]
        total_carbon += edge_data["carbon"]
        
        # Add waypoint information
        waypoints.append({
            "location": destination,
            "distance_from_previous": edge_data["distance"],
            "time_from_previous": edge_data["time"]
        })
    
    return total_distance, total_time, total_cost, total_carbon, waypoints

def format_time(hours):
    """Format time in hours to a readable string"""
    total_minutes = int(hours * 60)
    h = total_minutes // 60
    m = total_minutes % 60
    return f"{h} hours {m} minutes"

def calculate_optimal_departure_time(travel_time):
    """Calculate the optimal departure time to arrive during working hours"""
    # Assume markets open at 8 AM and we want to arrive between 8 AM and 10 AM
    target_arrival = datetime.now().replace(hour=8, minute=0, second=0, microsecond=0) + timedelta(days=1)
    
    # Convert travel time from hours to a timedelta
    travel_timedelta = timedelta(hours=travel_time)
    
    # Calculate departure time
    departure_time = target_arrival - travel_timedelta
    
    # If departure is between 10 PM and 5 AM, adjust to 5 AM
    if departure_time.hour >= 22 or departure_time.hour < 5:
        departure_time = departure_time.replace(hour=5, minute=0, second=0, microsecond=0)
        if departure_time.hour >= 22:
            departure_time += timedelta(days=1)
    
    return departure_time.strftime("%I:%M %p")

# =============================================================================
# Inventory Optimization Algorithms
# =============================================================================

def optimize_inventory(product_data, lead_time, holding_cost_rate, stockout_cost_rate):
    """
    Calculate the optimal inventory levels using Economic Order Quantity (EOQ) model
    and safety stock calculations.
    
    Args:
        product_data (pd.DataFrame): Historical demand data for the product
        lead_time (int): Lead time in days for replenishing inventory
        holding_cost_rate (float): Inventory holding cost as a percentage of item value
        stockout_cost_rate (float): Stockout cost as a percentage of item value
        
    Returns:
        dict: Optimal inventory parameters including EOQ, reorder point, safety stock, etc.
    """
    # Calculate key demand statistics
    avg_daily_demand = product_data['demand'].mean()
    demand_stddev = product_data['demand'].std()
    
    # Extract product information
    product_price = product_data['price'].mean()
    order_cost = 500  # Fixed cost per order in LKR
    
    # Calculate Economic Order Quantity (EOQ)
    annual_demand = avg_daily_demand * 365
    holding_cost = product_price * holding_cost_rate
    eoq = np.sqrt((2 * annual_demand * order_cost) / holding_cost)
    
    # Calculate safety stock for 95% service level (z-score = 1.645)
    service_level_z = 1.645
    safety_stock = service_level_z * demand_stddev * np.sqrt(lead_time)
    
    # Calculate reorder point
    reorder_point = (avg_daily_demand * lead_time) + safety_stock
    
    # Calculate expected inventory costs
    annual_ordering_cost = (annual_demand / eoq) * order_cost
    annual_holding_cost = (eoq / 2) * holding_cost
    annual_total_cost = annual_ordering_cost + annual_holding_cost
    
    # Calculate optimal cycle time (in days)
    optimal_cycle_time = (eoq / avg_daily_demand)
    
    return {
        "economic_order_quantity": round(eoq, 1),
        "reorder_point": round(reorder_point, 1),
        "safety_stock": round(safety_stock, 1),
        "avg_daily_demand": round(avg_daily_demand, 2),
        "lead_time_demand": round(avg_daily_demand * lead_time, 1),
        "optimal_cycle_time": round(optimal_cycle_time, 1),
        "annual_total_cost": round(annual_total_cost, 2),
        "service_level": "95%"
    }

def generate_inventory_policy(products, warehouse_capacity, budget_constraint, service_level=0.95):
    """
    Generate optimal inventory policy for multiple products given capacity and budget constraints.
    
    Args:
        products (list): List of product dictionaries with demand and cost information
        warehouse_capacity (float): Total warehouse capacity in cubic meters
        budget_constraint (float): Total available budget for inventory
        service_level (float): Desired service level (0-1)
        
    Returns:
        dict: Inventory policy including order quantities and reorder points for each product
    """
    # Calculate initial EOQ and reorder points for each product
    for product in products:
        # Calculate EOQ (Economic Order Quantity)
        annual_demand = product['avg_daily_demand'] * 365
        ordering_cost = product['ordering_cost']
        holding_cost = product['unit_cost'] * product['holding_cost_rate']
        
        product['eoq'] = np.sqrt((2 * annual_demand * ordering_cost) / holding_cost)
        
        # Calculate safety stock and reorder point
        z_score = {0.90: 1.28, 0.95: 1.645, 0.98: 2.05, 0.99: 2.33}.get(service_level, 1.645)
        lead_time = product['lead_time']
        demand_stddev = product['demand_stddev']
        
        product['safety_stock'] = z_score * demand_stddev * np.sqrt(lead_time)
        product['reorder_point'] = (product['avg_daily_demand'] * lead_time) + product['safety_stock']
    
    # Check capacity and budget constraints
    total_volume = sum(p['eoq'] * p['unit_volume'] for p in products)
    total_cost = sum(p['eoq'] * p['unit_cost'] for p in products)
    
    # If constraints are violated, use Lagrangian optimization
    if total_volume > warehouse_capacity or total_cost > budget_constraint:
        adjusted_policy = optimize_with_constraints(
            products, warehouse_capacity, budget_constraint
        )
        return adjusted_policy
    
    # If no constraints are violated, return the optimal unconstrained policy
    return {
        p['id']: {
            'order_quantity': round(p['eoq'], 1),
            'reorder_point': round(p['reorder_point'], 1),
            'safety_stock': round(p['safety_stock'], 1),
            'max_inventory': round(p['eoq'] + p['safety_stock'], 1),
            'avg_inventory': round(p['eoq']/2 + p['safety_stock'], 1),
            'service_level': f"{service_level*100:.0f}%"
        } for p in products
    }

def optimize_with_constraints(products, warehouse_capacity, budget_constraint):
    """
    Optimize inventory policy when capacity or budget constraints are binding.
    Uses an approximation to the constrained optimization problem.
    
    Args:
        products (list): List of product dictionaries with demand and cost information
        warehouse_capacity (float): Total warehouse capacity in cubic meters
        budget_constraint (float): Total available budget for inventory
        
    Returns:
        dict: Constrained optimal inventory policy
    """
    # Calculate importance metric for each product
    for product in products:
        # Profit margin per unit volume
        margin_per_volume = (product['selling_price'] - product['unit_cost']) / product['unit_volume']
        # Demand variability adjustment
        cv = product['demand_stddev'] / product['avg_daily_demand'] if product['avg_daily_demand'] > 0 else 1
        # Combined importance score (higher is more important)
        product['importance'] = margin_per_volume * product['avg_daily_demand'] / (cv + 0.1)
    
    # Sort products by importance (descending)
    sorted_products = sorted(products, key=lambda p: p['importance'], reverse=True)
    
    # Initialize allocated capacity and budget
    allocated_capacity = 0
    allocated_budget = 0
    constrained_policy = {}
    
    # Allocate to products in order of importance
    for product in sorted_products:
        # Calculate maximum possible order quantity given remaining constraints
        max_qty_capacity = (warehouse_capacity - allocated_capacity) / product['unit_volume']
        max_qty_budget = (budget_constraint - allocated_budget) / product['unit_cost']
        max_qty = min(product['eoq'], max_qty_capacity, max_qty_budget)
        
        # If we can't allocate anything, set to minimum order quantity
        order_qty = max(max_qty, 1)
        
        # Update allocated resources
        allocated_capacity += order_qty * product['unit_volume']
        allocated_budget += order_qty * product['unit_cost']
        
        # Update policy for this product
        constrained_policy[product['id']] = {
            'order_quantity': round(order_qty, 1),
            'reorder_point': round(product['reorder_point'], 1),
            'safety_stock': round(product['safety_stock'], 1),
            'max_inventory': round(order_qty + product['safety_stock'], 1),
            'avg_inventory': round(order_qty/2 + product['safety_stock'], 1),
            'service_level': "95%"
        }
    
    return constrained_policy

# =============================================================================
# Demand Forecasting
# =============================================================================

def forecast_demand(historical_demand, periods=12, seasonality=4):
    """
    Forecast future demand using Holt-Winters exponential smoothing.
    
    Args:
        historical_demand (pd.DataFrame): Historical demand data with date and quantity
        periods (int): Number of periods to forecast
        seasonality (int): Seasonality period (e.g., 4 for quarterly, 12 for monthly)
        
    Returns:
        pd.DataFrame: Forecasted demand with prediction intervals
    """
    # Ensure we have enough data for seasonality
    if len(historical_demand) < seasonality * 2:
        # If not enough data, use simple moving average
        return forecast_with_moving_average(historical_demand, periods)
    
    # Prepare the time series data
    historical_demand = historical_demand.sort_values('date')
    ts_data = historical_demand.set_index('date')['quantity']
    
    try:
        # Fit Holt-Winters model
        model = ExponentialSmoothing(
            ts_data,
            trend='add',
            seasonal='add',
            seasonal_periods=seasonality
        ).fit()
        
        # Generate forecast
        forecast = model.forecast(periods)
        
        # Calculate prediction intervals
        residuals = model.resid
        residual_std = residuals.std()
        
        # Create forecast DataFrame with prediction intervals
        forecast_df = pd.DataFrame({
            'date': pd.date_range(start=ts_data.index[-1] + pd.Timedelta(days=30), periods=periods, freq='M'),
            'forecast': forecast.values,
            'lower_bound': forecast.values - 1.96 * residual_std,
            'upper_bound': forecast.values + 1.96 * residual_std
        })
        
        return forecast_df
    
    except Exception as e:
        # Fallback to moving average if exponential smoothing fails
        print(f"Error in exponential smoothing: {e}. Falling back to moving average.")
        return forecast_with_moving_average(historical_demand, periods)

def forecast_with_moving_average(historical_demand, periods):
    """Simple moving average forecast when we don't have enough data for Holt-Winters"""
    avg_demand = historical_demand['quantity'].mean()
    std_demand = historical_demand['quantity'].std() if len(historical_demand) > 1 else avg_demand * 0.2
    
    last_date = historical_demand['date'].max()
    
    # Create forecast
    forecast_df = pd.DataFrame({
        'date': pd.date_range(start=last_date + pd.Timedelta(days=30), periods=periods, freq='M'),
        'forecast': [avg_demand] * periods,
        'lower_bound': [max(0, avg_demand - 1.96 * std_demand)] * periods,
        'upper_bound': [avg_demand + 1.96 * std_demand] * periods
    })
    
    return forecast_df

# =============================================================================
# Multi-Objective Optimization for Supply Chain Design
# =============================================================================

def optimize_facility_location(production_sites, markets, products, transport_options, objectives):
    """
    Optimize facility locations (e.g., warehouses) considering multiple objectives.
    
    Args:
        production_sites (list): List of production sites with location and capacity
        markets (list): List of markets with location and demand
        products (list): List of products with volume and value
        transport_options (list): List of transportation options
        objectives (dict): Weights for different objectives (cost, time, sustainability)
        
    Returns:
        dict: Optimal facility locations and assignments
    """
    # Calculate distance matrix between all sites and markets
    distance_matrix = {}
    for site in production_sites:
        for market in markets:
            distance = calculate_distance(
                site['lat'], site['lon'], market['lat'], market['lon']
            )
            distance_matrix[(site['id'], market['id'])] = distance
    
    # Calculate costs for each possible site-market assignment
    cost_matrix = {}
    time_matrix = {}
    carbon_matrix = {}
    
    for site in production_sites:
        for market in markets:
            dist = distance_matrix[(site['id'], market['id'])]
            
            # Select best transport option for each site-market pair
            best_cost = float('inf')
            best_time = float('inf')
            best_carbon = float('inf')
            
            for transport in transport_options:
                cost = calculate_transport_cost(dist, transport['type'])
                time = dist / get_avg_speed(transport['type'])
                carbon = calculate_carbon_footprint(dist, transport['type'])
                
                if cost < best_cost:
                    best_cost = cost
                if time < best_time:
                    best_time = time
                if carbon < best_carbon:
                    best_carbon = carbon
            
            cost_matrix[(site['id'], market['id'])] = best_cost
            time_matrix[(site['id'], market['id'])] = best_time
            carbon_matrix[(site['id'], market['id'])] = best_carbon
    
    # Create combined objective matrix
    combined_matrix = np.zeros((len(production_sites), len(markets)))
    
    for i, site in enumerate(production_sites):
        for j, market in enumerate(markets):
            # Normalize and weight each objective
            norm_cost = cost_matrix[(site['id'], market['id'])] / max(cost_matrix.values())
            norm_time = time_matrix[(site['id'], market['id'])] / max(time_matrix.values())
            norm_carbon = carbon_matrix[(site['id'], market['id'])] / max(carbon_matrix.values())
            
            # Combined weighted objective (lower is better)
            combined_matrix[i, j] = (
                objectives.get('cost', 0.33) * norm_cost +
                objectives.get('time', 0.33) * norm_time +
                objectives.get('sustainability', 0.34) * norm_carbon
            )
    
    # Solve assignment problem using Hungarian algorithm
    row_ind, col_ind = linear_sum_assignment(combined_matrix)
    
    # Create assignment results
    assignments = []
    total_cost = 0
    total_time = 0
    total_carbon = 0
    
    for i, j in zip(row_ind, col_ind):
        site = production_sites[i]
        market = markets[j]
        
        assignment = {
            'production_site': site['id'],
            'market': market['id'],
            'distance': distance_matrix[(site['id'], market['id'])],
            'cost': cost_matrix[(site['id'], market['id'])],
            'time': time_matrix[(site['id'], market['id'])],
            'carbon': carbon_matrix[(site['id'], market['id'])]
        }
        
        assignments.append(assignment)
        total_cost += assignment['cost']
        total_time += assignment['time']
        total_carbon += assignment['carbon']
    
    return {
        'assignments': assignments,
        'total_cost': total_cost,
        'total_time': total_time,
        'total_carbon': total_carbon,
        'average_distance': sum(a['distance'] for a in assignments) / len(assignments)
    }

def optimize_distribution_network(nodes, transport_costs, fixed_costs, capacities, demands):
    """
    Optimize a distribution network structure.
    Uses a greedy algorithm for the facility location problem.
    
    Args:
        nodes (list): List of node dictionaries with locations
        transport_costs (dict): Dictionary of transportation costs between nodes
        fixed_costs (dict): Dictionary of fixed costs for opening facilities
        capacities (dict): Dictionary of capacities for each potential facility
        demands (dict): Dictionary of demand at each customer node
        
    Returns:
        dict: Optimized distribution network
    """
    # Classify nodes as supply (production), potential facilities, and demand nodes
    supply_nodes = [n for n in nodes if n['type'] == 'supply']
    facility_nodes = [n for n in nodes if n['type'] == 'potential_facility']
    demand_nodes = [n for n in nodes if n['type'] == 'demand']
    
    # Initialize empty solution
    open_facilities = []
    assignments = {}
    total_cost = 0
    
    # Loop until all demand is satisfied or we can't open more facilities
    remaining_demand = {n['id']: demands[n['id']] for n in demand_nodes}
    
    # Sort facility nodes by fixed cost (increasing)
    sorted_facilities = sorted(facility_nodes, key=lambda f: fixed_costs[f['id']])
    
    # Greedy algorithm: open facilities in order of cost and assign closest demand nodes
    for facility in sorted_facilities:
        # Check if we have any remaining demand
        if sum(remaining_demand.values()) == 0:
            break
            
        # Open this facility
        open_facilities.append(facility['id'])
        total_cost += fixed_costs[facility['id']]
        remaining_capacity = capacities[facility['id']]
        
        # Sort demand nodes by distance to this facility
        sorted_demand = sorted(
            [n for n in demand_nodes if remaining_demand[n['id']] > 0],
            key=lambda d: transport_costs.get((facility['id'], d['id']), float('inf'))
        )
        
        # Assign demand nodes to this facility until capacity is reached
        for demand_node in sorted_demand:
            if remaining_capacity <= 0:
                break
                
            # Calculate how much demand we can fulfill
            demand = remaining_demand[demand_node['id']]
            fulfilled = min(demand, remaining_capacity)
            
            # Update assignments and costs
            if demand_node['id'] not in assignments:
                assignments[demand_node['id']] = []
                
            assignments[demand_node['id']].append({
                'facility': facility['id'],
                'quantity': fulfilled,
                'cost': transport_costs.get((facility['id'], demand_node['id']), 0) * fulfilled
            })
            
            # Update costs and remaining values
            total_cost += transport_costs.get((facility['id'], demand_node['id']), 0) * fulfilled
            remaining_demand[demand_node['id']] -= fulfilled
            remaining_capacity -= fulfilled
    
    # Check if all demand is satisfied
    total_unsatisfied = sum(remaining_demand.values())
    
    return {
        'open_facilities': open_facilities,
        'assignments': assignments,
        'total_cost': total_cost,
        'total_satisfied_demand': sum(demands.values()) - total_unsatisfied,
        'total_unsatisfied_demand': total_unsatisfied
    }

def generate_sample_product_data(product_name="Rice", days=90):
    """Generate sample product demand data for testing"""
    start_date = datetime.now() - timedelta(days=days)
    dates = [start_date + timedelta(days=i) for i in range(days)]
    
    # Base demand with some randomness and trend
    base_demand = 100
    trend = 0.2  # Slight upward trend
    
    demands = []
    prices = []
    
    for i in range(days):
        # Add trend component
        trend_factor = 1 + (i / days) * trend
        
        # Add seasonality (weekly pattern)
        day_of_week = dates[i].weekday()
        if day_of_week in [5, 6]:  # Weekend
            seasonal_factor = 1.2
        else:
            seasonal_factor = 0.9 + (day_of_week * 0.05)  # Increasing through the week
        
        # Add random component
        random_factor = random.uniform(0.8, 1.2)
        
        # Calculate demand
        demand = base_demand * trend_factor * seasonal_factor * random_factor
        
        # Add price variations (inverse to demand)
        base_price = 100  # LKR
        price = base_price * (1 + random.uniform(-0.15, 0.15))
        
        demands.append(round(demand))
        prices.append(price)
    
    # Create DataFrame
    df = pd.DataFrame({
        'date': dates,
        'demand': demands,
        'price': prices
    })
    
    return df

def get_sample_facilities():
    """Return sample facility data for Sri Lanka"""
    return [
        {
            'id': 'warehouse1',
            'name': 'Colombo Central Warehouse',
            'lat': 6.9271,
            'lon': 79.8612,
            'capacity': 5000,
            'fixed_cost': 50000,
            'type': 'warehouse'
        },
        {
            'id': 'warehouse2',
            'name': 'Kandy Regional Distribution Center',
            'lat': 7.2906, 
            'lon': 80.6337,
            'capacity': 3000,
            'fixed_cost': 35000,
            'type': 'warehouse'
        },
        {
            'id': 'warehouse3',
            'name': 'Jaffna North Distribution Hub',
            'lat': 9.6695,
            'lon': 80.0089,
            'capacity': 2000,
            'fixed_cost': 30000,
            'type': 'warehouse'
        },
        {
            'id': 'warehouse4',
            'name': 'Galle South Storage Facility',
            'lat': 6.0535,
            'lon': 80.2210,
            'capacity': 2500,
            'fixed_cost': 32000,
            'type': 'warehouse'
        },
        {
            'id': 'processing1',
            'name': 'Anuradhapura Processing Center',
            'lat': 8.3119,
            'lon': 80.4037,
            'capacity': 1500,
            'fixed_cost': 40000,
            'type': 'processing'
        },
        {
            'id': 'farm1',
            'name': 'Polonnaruwa Rice Farm',
            'lat': 7.9403, 
            'lon': 81.0188,
            'production': 3000,
            'type': 'farm'
        },
        {
            'id': 'farm2',
            'name': 'Nuwara Eliya Vegetable Farm',
            'lat': 6.9497,
            'lon': 80.7891,
            'production': 2000,
            'type': 'farm'
        },
        {
            'id': 'market1',
            'name': 'Colombo Market',
            'lat': 6.9271, 
            'lon': 79.8612,
            'demand': 2500,
            'type': 'market'
        },
        {
            'id': 'market2',
            'name': 'Kandy Market',
            'lat': 7.2906, 
            'lon': 80.6337,
            'demand': 1500,
            'type': 'market'
        },
        {
            'id': 'market3',
            'name': 'Galle Market',
            'lat': 6.0535, 
            'lon': 80.2210,
            'demand': 1000,
            'type': 'market'
        }
    ]

# =============================================================================
# Multi-Objective Optimization for Supply Chain
# =============================================================================

def multi_objective_pareto_optimization(solutions, objectives):
    """
    Identify Pareto-optimal solutions from a set of candidates based on multiple objectives.
    
    Args:
        solutions (list): List of solution dictionaries containing metrics
        objectives (list): List of objective names to minimize/maximize with direction
            e.g., [("cost", "min"), ("delivery_time", "min"), ("quality", "max")]
        
    Returns:
        list: Pareto-optimal solutions (not dominated by any other solution)
    """
    pareto_optimal = []
    
    for i, solution_i in enumerate(solutions):
        dominated = False
        
        for j, solution_j in enumerate(solutions):
            if i == j:
                continue
                
            # Check if solution_j dominates solution_i
            dominates = True
            
            for obj_name, direction in objectives:
                # For minimization objectives
                if direction == "min":
                    if solution_j[obj_name] > solution_i[obj_name]:
                        dominates = False
                        break
                # For maximization objectives
                else:
                    if solution_j[obj_name] < solution_i[obj_name]:
                        dominates = False
                        break
            
            # If at least one solution dominates this one, it's not Pareto-optimal
            if dominates:
                dominated = True
                break
        
        if not dominated:
            pareto_optimal.append(solution_i)
    
    return pareto_optimal

def calculate_compromise_solution(pareto_solutions, objectives, weights=None):
    """
    Calculate the best compromise solution from a set of Pareto-optimal solutions
    using the weighted sum method.
    
    Args:
        pareto_solutions (list): List of Pareto-optimal solutions
        objectives (list): List of objective names to minimize/maximize with direction
            e.g., [("cost", "min"), ("delivery_time", "min"), ("quality", "max")]
        weights (dict): Weights for different objectives (if None, equal weights are used)
            
    Returns:
        dict: The best compromise solution
    """
    if not pareto_solutions:
        return None
        
    if weights is None:
        weights = {obj[0]: 1.0/len(objectives) for obj in objectives}
    
    # Find min and max values for each objective for normalization
    min_max_values = {}
    for obj_name, _ in objectives:
        min_max_values[obj_name] = {
            "min": min(sol[obj_name] for sol in pareto_solutions),
            "max": max(sol[obj_name] for sol in pareto_solutions)
        }
    
    # Calculate normalized weighted sum for each solution
    best_solution = None
    best_score = float('-inf')
    
    for solution in pareto_solutions:
        score = 0
        
        for obj_name, direction in objectives:
            # Normalize the objective value to [0, 1]
            min_val = min_max_values[obj_name]["min"]
            max_val = min_max_values[obj_name]["max"]
            
            # Avoid division by zero
            if max_val == min_val:
                normalized_value = 1.0
            else:
                normalized_value = (solution[obj_name] - min_val) / (max_val - min_val)
            
            # Adjust direction (for min objectives, lower is better so invert)
            if direction == "min":
                normalized_value = 1.0 - normalized_value
                
            # Add weighted value to score
            score += weights.get(obj_name, 1.0/len(objectives)) * normalized_value
        
        if score > best_score:
            best_score = score
            best_solution = solution
            
    return best_solution

def generate_trade_off_analysis(pareto_solutions, objectives):
    """
    Generate a trade-off analysis between different objectives in Pareto-optimal solutions.
    
    Args:
        pareto_solutions (list): List of Pareto-optimal solutions
        objectives (list): List of objective names to analyze
        
    Returns:
        dict: Trade-off statistics and correlations between objectives
    """
    if not pareto_solutions or len(pareto_solutions) < 2:
        return {"error": "Insufficient solutions for trade-off analysis"}
    
    # Extract objective values from all solutions
    objective_values = {obj: [sol[obj] for sol in pareto_solutions] for obj, _ in objectives}
    
    # Calculate statistics for each objective
    stats = {}
    for obj, direction in objectives:
        stats[obj] = {
            "min": min(objective_values[obj]),
            "max": max(objective_values[obj]),
            "mean": sum(objective_values[obj]) / len(objective_values[obj]),
            "range": max(objective_values[obj]) - min(objective_values[obj]),
            "std": np.std(objective_values[obj]),
            "direction": direction
        }
    
    # Calculate trade-offs between pairs of objectives
    trade_offs = {}
    for i, (obj1, dir1) in enumerate(objectives):
        for j, (obj2, dir2) in enumerate(objectives):
            if i >= j:  # Skip self-comparisons and duplicates
                continue
                
            # Calculate correlation coefficient
            corr = np.corrcoef(objective_values[obj1], objective_values[obj2])[0, 1]
            
            # Determine if objectives are conflicting
            conflicting = False
            if (dir1 == "min" and dir2 == "min" and corr < 0) or \
               (dir1 == "max" and dir2 == "max" and corr < 0) or \
               (dir1 != dir2 and corr > 0):
                conflicting = True
                
            trade_offs[f"{obj1}_vs_{obj2}"] = {
                "correlation": corr,
                "conflicting": conflicting,
                "trade_off_ratio": stats[obj1]["range"] / stats[obj2]["range"] if stats[obj2]["range"] > 0 else float('inf')
            }
    
    return {
        "statistics": stats,
        "trade_offs": trade_offs,
        "solution_count": len(pareto_solutions)
    }

# =============================================================================
# Vehicle Routing Problem (VRP) Solvers
# =============================================================================

def solve_vehicle_routing_problem(depot, delivery_points, vehicles, constraints=None, algorithm="savings"):
    """
    Solve the Vehicle Routing Problem to find optimal delivery routes.
    
    Args:
        depot (dict): Dictionary with depot information including coordinates
        delivery_points (list): List of delivery points with demands and coordinates
        vehicles (list): List of available vehicles with capacities
        constraints (dict): Optional constraints like time windows, max route length
        algorithm (str): Algorithm to use: "savings", "nearest_neighbor", "sweep"
        
    Returns:
        dict: Optimal routing solution with routes, metrics, and visualizations
    """
    if algorithm == "savings":
        return solve_vrp_clarke_wright(depot, delivery_points, vehicles, constraints)
    elif algorithm == "nearest_neighbor":
        return solve_vrp_nearest_neighbor(depot, delivery_points, vehicles, constraints)
    elif algorithm == "sweep":
        return solve_vrp_sweep(depot, delivery_points, vehicles, constraints)
    else:
        return {"error": f"Algorithm '{algorithm}' not supported"}

def solve_vrp_clarke_wright(depot, delivery_points, vehicles, constraints=None):
    """
    Solve VRP using Clarke-Wright savings algorithm.
    
    Args:
        depot (dict): Dictionary with depot information
        delivery_points (list): List of delivery points with demands
        vehicles (list): List of available vehicles with capacities
        constraints (dict): Optional constraints
        
    Returns:
        dict: Routing solution with routes and metrics
    """
    # Calculate distance matrix
    n_points = len(delivery_points)
    points = [depot] + delivery_points
    
    distances = {}
    for i in range(len(points)):
        for j in range(len(points)):
            if i != j:
                distances[(i, j)] = calculate_distance(
                    points[i]['lat'], points[i]['lon'], 
                    points[j]['lat'], points[j]['lon']
                )
    
    # Calculate savings for each pair of delivery points
    savings = []
    for i in range(1, n_points + 1):
        for j in range(i + 1, n_points + 1):
            # Savings formula: d(0,i) + d(0,j) - d(i,j)
            saving = distances[(0, i)] + distances[(0, j)] - distances[(i, j)]
            savings.append((i, j, saving))
    
    # Sort savings in descending order
    savings.sort(key=lambda x: x[2], reverse=True)
    
    # Initialize routes: start with each delivery point in its own route
    routes = [[i] for i in range(1, n_points + 1)]
    route_demands = [points[i]['demand'] for i in range(1, n_points + 1)]
    
    # Track which route each delivery point belongs to
    point_to_route = {i: i-1 for i in range(1, n_points + 1)}
    
    # Merge routes using savings
    for i, j, saving in savings:
        route_i = point_to_route.get(i)
        route_j = point_to_route.get(j)
        
        # Skip if points are already in the same route
        if route_i is None or route_j is None or route_i == route_j:
            continue
        
        # Check if i is at the end of its route and j is at the start of its route
        i_at_end = routes[route_i][-1] == i
        j_at_start = routes[route_j][0] == j
        
        # If constraints allow, merge the routes
        if (i_at_end and j_at_start) or (j_at_end and i_at_start):
            # Check capacity constraint
            total_demand = route_demands[route_i] + route_demands[route_j]
            if constraints and 'max_capacity' in constraints:
                if total_demand > constraints['max_capacity']:
                    continue
            
            # Merge routes
            if i_at_end and j_at_start:
                routes[route_i].extend(routes[route_j])
                new_route = routes[route_i]
            else:  # j_at_end and i_at_start
                routes[route_j].extend(routes[route_i])
                new_route = routes[route_j]
            
            # Update route demands
            route_demands[route_i] = total_demand
            
            # Update point to route mapping
            for point in new_route:
                point_to_route[point] = route_i
            
            # Remove the now-empty route
            routes[route_j] = []
            route_demands[route_j] = 0
    
    # Clean up empty routes
    final_routes = []
    for route in routes:
        if route:
            # Add depot at the beginning and end
            complete_route = [0] + route + [0]
            final_routes.append(complete_route)
    
    # Assign routes to vehicles
    vehicle_assignments = assign_vehicles_to_routes(final_routes, points, vehicles)
    
    # Calculate metrics
    metrics = calculate_routing_metrics(final_routes, points, distances, vehicles, vehicle_assignments)
    
    return {
        "routes": final_routes,
        "vehicle_assignments": vehicle_assignments,
        "metrics": metrics,
        "total_distance": metrics["total_distance"],
        "total_cost": metrics["total_cost"],
        "total_time": metrics["total_time"],
        "carbon_footprint": metrics["carbon_footprint"]
    }

def solve_vrp_nearest_neighbor(depot, delivery_points, vehicles, constraints=None):
    """
    Solve VRP using Nearest Neighbor heuristic.
    
    Args:
        depot (dict): Dictionary with depot information
        delivery_points (list): List of delivery points with demands
        vehicles (list): List of available vehicles with capacities
        constraints (dict): Optional constraints
        
    Returns:
        dict: Routing solution with routes and metrics
    """
    # Points with depot as index 0
    points = [depot] + delivery_points
    
    # Calculate distance matrix
    distances = {}
    for i in range(len(points)):
        for j in range(len(points)):
            if i != j:
                distances[(i, j)] = calculate_distance(
                    points[i]['lat'], points[i]['lon'], 
                    points[j]['lat'], points[j]['lon']
                )
    
    # Initialize variables
    remaining_points = set(range(1, len(points)))
    routes = []
    
    # Make largest capacity vehicle available first
    sorted_vehicles = sorted(vehicles, key=lambda v: v['capacity'], reverse=True)
    vehicle_index = 0
    
    while remaining_points and vehicle_index < len(sorted_vehicles):
        # Start a new route with the current vehicle
        current_vehicle = sorted_vehicles[vehicle_index]
        current_capacity = current_vehicle['capacity']
        
        # Initialize the route from the depot
        route = [0]  # Start at depot
        current_load = 0
        
        # Build route using nearest neighbor heuristic
        while remaining_points:
            current = route[-1]
            
            # Find nearest unvisited point that doesn't exceed capacity
            nearest = None
            min_distance = float('inf')
            
            for point in remaining_points:
                # Check capacity constraint
                if current_load + points[point]['demand'] <= current_capacity:
                    dist = distances[(current, point)]
                    if dist < min_distance:
                        min_distance = dist
                        nearest = point
            
            # If no feasible point found, break and return to depot
            if nearest is None:
                break
                
            # Add nearest point to route
            route.append(nearest)
            current_load += points[nearest]['demand']
            remaining_points.remove(nearest)
            
            # Check route length constraint if specified
            if constraints and 'max_route_length' in constraints:
                route_length = sum(distances[(route[i], route[i+1])] for i in range(len(route)-1))
                if route_length > constraints['max_route_length']:
                    # Remove the last point and put it back in remaining_points
                    removed_point = route.pop()
                    remaining_points.add(removed_point)
                    current_load -= points[removed_point]['demand']
                    break
        
        # Complete the route by returning to depot
        if len(route) > 1:  # Only add route if it visits at least one delivery point
            route.append(0)  # Return to depot
            routes.append(route)
        
        # Move to next vehicle
        vehicle_index += 1
    
    # Assign vehicles to routes
    vehicle_assignments = {}
    for i, route in enumerate(routes):
        if i < len(sorted_vehicles):
            vehicle_assignments[i] = sorted_vehicles[i]['id']
    
    # Calculate metrics
    metrics = calculate_routing_metrics(routes, points, distances, vehicles, vehicle_assignments)
    
    return {
        "routes": routes,
        "vehicle_assignments": vehicle_assignments,
        "metrics": metrics,
        "total_distance": metrics["total_distance"],
        "total_cost": metrics["total_cost"],
        "total_time": metrics["total_time"],
        "carbon_footprint": metrics["carbon_footprint"],
        "unserviced_points": list(remaining_points) if remaining_points else []
    }

def solve_vrp_sweep(depot, delivery_points, vehicles, constraints=None):
    """
    Solve VRP using Sweep algorithm (angle-based clustering).
    
    Args:
        depot (dict): Dictionary with depot information
        delivery_points (list): List of delivery points with demands
        vehicles (list): List of available vehicles with capacities
        constraints (dict): Optional constraints
        
    Returns:
        dict: Routing solution with routes and metrics
    """
    # Calculate angles from depot to each delivery point
    points_with_angles = []
    for i, point in enumerate(delivery_points):
        # Calculate angle from depot to point (in radians)
        dx = point['lon'] - depot['lon']
        dy = point['lat'] - depot['lat']
        angle = math.atan2(dy, dx)
        
        # Normalize angle to [0, 2π)
        if angle < 0:
            angle += 2 * math.pi
        
        points_with_angles.append({
            'index': i + 1,  # 1-based index (0 is depot)
            'point': point,
            'angle': angle,
            'demand': point['demand']
        })
    
    # Sort points by angle
    points_with_angles.sort(key=lambda x: x['angle'])
    
    # Initialize routes
    routes = []
    current_route = []
    current_demand = 0
    
    # Get max vehicle capacity
    max_capacity = max(v['capacity'] for v in vehicles) if vehicles else float('inf')
    if constraints and 'max_capacity' in constraints:
        max_capacity = min(max_capacity, constraints['max_capacity'])
    
    # Cluster points into routes based on angles and capacity
    for point_info in points_with_angles:
        # If adding this point exceeds vehicle capacity, start a new route
        if current_demand + point_info['demand'] > max_capacity and current_route:
            # Complete current route by returning to depot
            complete_route = [0] + current_route + [0]
            routes.append(complete_route)
            
            # Start a new route
            current_route = [point_info['index']]
            current_demand = point_info['demand']
        else:
            # Add point to current route
            current_route.append(point_info['index'])
            current_demand += point_info['demand']
    
    # Add final route if not empty
    if current_route:
        complete_route = [0] + current_route + [0]
        routes.append(complete_route)
    
    # Calculate distances matrix
    points = [depot] + delivery_points
    distances = {}
    for i in range(len(points)):
        for j in range(len(points)):
            if i != j:
                distances[(i, j)] = calculate_distance(
                    points[i]['lat'], points[i]['lon'], 
                    points[j]['lat'], points[j]['lon']
                )
    
    # Optimize each route using nearest neighbor
    optimized_routes = []
    for route in routes:
        # Extract delivery points for this route (excluding depot)
        route_points = [p for p in route if p != 0]
        
        # Start from depot
        optimized_route = [0]
        
        # Add points one by one using nearest neighbor
        current = 0  # Start at depot
        remaining = set(route_points)
        
        while remaining:
            # Find nearest point
            nearest = None
            min_distance = float('inf')
            
            for point in remaining:
                dist = distances[(current, point)]
                if dist < min_distance:
                    min_distance = dist
                    nearest = point
            
            # Add nearest point to route
            optimized_route.append(nearest)
            current = nearest
            remaining.remove(nearest)
        
        # Return to depot
        optimized_route.append(0)
        optimized_routes.append(optimized_route)
    
    # Assign vehicles to routes
    vehicle_assignments = assign_vehicles_to_routes(optimized_routes, points, vehicles)
    
    # Calculate metrics
    metrics = calculate_routing_metrics(optimized_routes, points, distances, vehicles, vehicle_assignments)
    
    return {
        "routes": optimized_routes,
        "vehicle_assignments": vehicle_assignments,
        "metrics": metrics,
        "total_distance": metrics["total_distance"],
        "total_cost": metrics["total_cost"],
        "total_time": metrics["total_time"],
        "carbon_footprint": metrics["carbon_footprint"]
    }

def assign_vehicles_to_routes(routes, points, vehicles):
    """
    Assign vehicles to routes based on required capacity and vehicle availability.
    
    Args:
        routes (list): List of routes
        points (list): List of points with demands
        vehicles (list): List of available vehicles with capacities
        
    Returns:
        dict: Mapping of route indices to vehicle IDs
    """
    # Calculate total demand for each route
    route_demands = []
    for route in routes:
        total_demand = sum(points[i]['demand'] for i in route if i > 0)  # Skip depot (index 0)
        route_demands.append(total_demand)
    
    # Sort routes by demand (descending)
    route_indices = list(range(len(routes)))
    route_indices.sort(key=lambda i: route_demands[i], reverse=True)
    
    # Sort vehicles by capacity (descending)
    sorted_vehicles = sorted(vehicles, key=lambda v: v['capacity'], reverse=True)
    
    # Assign vehicles to routes
    assignments = {}
    for i, route_idx in enumerate(route_indices):
        if i < len(sorted_vehicles):
            assignments[route_idx] = sorted_vehicles[i]['id']
    
    return assignments

def calculate_routing_metrics(routes, points, distances, vehicles, vehicle_assignments):
    """
    Calculate comprehensive metrics for a VRP solution.
    
    Args:
        routes (list): List of routes
        points (list): List of points with demands
        distances (dict): Distance matrix
        vehicles (list): List of available vehicles
        vehicle_assignments (dict): Mapping of route indices to vehicle IDs
        
    Returns:
        dict: Metrics including distance, time, cost, utilization, etc.
    """
    # Create vehicle ID to vehicle mapping
    vehicle_dict = {v['id']: v for v in vehicles}
    
    # Initialize metrics
    total_distance = 0
    total_time = 0
    total_cost = 0
    total_carbon = 0
    route_metrics = []
    vehicle_utilization = {}
    
    # Calculate metrics for each route
    for i, route in enumerate(routes):
        route_distance = sum(distances[(route[j], route[j+1])] for j in range(len(route)-1))
        total_distance += route_distance
        
        # Get assigned vehicle
        vehicle_id = vehicle_assignments.get(i)
        if vehicle_id and vehicle_id in vehicle_dict:
            vehicle = vehicle_dict[vehicle_id]
            
            # Calculate time based on vehicle speed
            route_time = route_distance / get_avg_speed(vehicle['type'])
            total_time += route_time
            
            # Calculate cost
            route_cost = calculate_transport_cost(route_distance, vehicle['type'])
            total_cost += route_cost
            
            # Calculate carbon footprint
            route_carbon = calculate_carbon_footprint(route_distance, vehicle['type'])
            total_carbon += route_carbon
            
            # Calculate vehicle capacity utilization
            route_demand = sum(points[p]['demand'] for p in route if p > 0)
            utilization = route_demand / vehicle['capacity'] if vehicle['capacity'] > 0 else 0
            
            # Store vehicle utilization
            vehicle_utilization[vehicle_id] = {
                "capacity": vehicle['capacity'],
                "used_capacity": route_demand,
                "utilization_pct": utilization * 100
            }
            
            # Store route metrics
            route_metrics.append({
                "route_id": i,
                "vehicle_id": vehicle_id,
                "distance": route_distance,
                "time": route_time,
                "cost": route_cost,
                "carbon": route_carbon,
                "demand": route_demand,
                "utilization": utilization * 100,
                "stops": len(route) - 2  # Exclude depot at start and end
            })
    
    return {
        "total_distance": total_distance,
        "total_time": total_time,
        "total_cost": total_cost,
        "carbon_footprint": total_carbon,
        "num_routes": len(routes),
        "num_vehicles_used": len(vehicle_assignments),
        "routes": route_metrics,
        "vehicle_utilization": vehicle_utilization,
        "avg_route_length": total_distance / len(routes) if routes else 0,
        "avg_stops_per_route": sum(len(r) - 2 for r in routes) / len(routes) if routes else 0
    }

# =============================================================================
# Supply Chain Resilience Analysis
# =============================================================================

def evaluate_supply_chain_resilience(network, disruption_scenarios, objectives):
    """
    Evaluate supply chain resilience against various disruption scenarios.
    
    Args:
        network (dict): Supply chain network with nodes and connections
        disruption_scenarios (list): List of possible disruption scenarios
        objectives (dict): Weights for different resilience objectives
        
    Returns:
        dict: Resilience metrics and recommendations
    """
    # Initialize results
    scenario_results = []
    overall_metrics = {
        "avg_recovery_time": 0,
        "avg_service_level": 0,
        "avg_cost_increase": 0,
        "avg_performance_loss": 0,
        "critical_nodes": [],
        "vulnerability_score": 0
    }
    
    # Evaluate each disruption scenario
    for scenario in disruption_scenarios:
        # Apply disruption to network
        disrupted_network = apply_disruption(network, scenario)
        
        # Calculate performance metrics under disruption
        performance = calculate_disruption_performance(
            original_network=network,
            disrupted_network=disrupted_network,
            scenario=scenario
        )
        
        # Store scenario results
        scenario_results.append({
            "scenario": scenario["name"],
            "description": scenario["description"],
            "metrics": performance,
            "recovery_options": generate_recovery_options(disrupted_network, performance)
        })
        
        # Accumulate overall metrics
        overall_metrics["avg_recovery_time"] += performance["recovery_time"]
        overall_metrics["avg_service_level"] += performance["service_level"]
        overall_metrics["avg_cost_increase"] += performance["cost_increase_pct"]
        overall_metrics["avg_performance_loss"] += performance["performance_loss_pct"]
    
    # Calculate averages
    n_scenarios = len(disruption_scenarios)
    if n_scenarios > 0:
        overall_metrics["avg_recovery_time"] /= n_scenarios
        overall_metrics["avg_service_level"] /= n_scenarios
        overall_metrics["avg_cost_increase"] /= n_scenarios
        overall_metrics["avg_performance_loss"] /= n_scenarios
    
    # Identify critical nodes and calculate vulnerability score
    node_impact = {}
    for result in scenario_results:
        for node in result["metrics"].get("affected_nodes", []):
            node_impact[node] = node_impact.get(node, 0) + 1
    
    # Nodes appearing in multiple scenarios are critical
    overall_metrics["critical_nodes"] = [
        node for node, count in node_impact.items() 
        if count > n_scenarios / 3  # Appear in more than 1/3 of scenarios
    ]
    
    # Calculate vulnerability score (0-100)
    overall_metrics["vulnerability_score"] = (
        0.3 * overall_metrics["avg_performance_loss"] +
        0.3 * overall_metrics["avg_cost_increase"] +
        0.2 * (100 - overall_metrics["avg_service_level"]) +
        0.2 * min(100, overall_metrics["avg_recovery_time"] / 2)
    )
    
    # Generate recommendations
    recommendations = generate_resilience_recommendations(overall_metrics, scenario_results)
    
    return {
        "overall_resilience": overall_metrics,
        "scenario_results": scenario_results,
        "recommendations": recommendations,
        "resilience_score": 100 - overall_metrics["vulnerability_score"]
    }

def apply_disruption(network, scenario):
    """
    Apply a disruption scenario to a supply chain network.
    
    Args:
        network (dict): Original supply chain network
        scenario (dict): Disruption scenario details
        
    Returns:
        dict: Network modified according to the disruption
    """
    # Deep copy the network to avoid modifying the original
    disrupted_network = {
        "nodes": [node.copy() for node in network["nodes"]],
        "connections": [conn.copy() for conn in network["connections"]]
    }
    
    # Apply different types of disruptions
    if scenario["type"] == "node_failure":
        # Remove or reduce capacity of affected nodes
        for node in disrupted_network["nodes"]:
            if node["id"] in scenario["affected_nodes"]:
                if scenario.get("complete_failure", False):
                    node["status"] = "failed"
                    node["capacity"] = 0
                else:
                    node["status"] = "degraded"
                    node["capacity"] = node["capacity"] * (1 - scenario.get("capacity_reduction", 0.5))
    
    elif scenario["type"] == "connection_failure":
        # Remove or reduce capacity of affected connections
        for conn in disrupted_network["connections"]:
            if (conn["source"], conn["target"]) in scenario["affected_connections"] or \
               (conn["target"], conn["source"]) in scenario["affected_connections"]:
                if scenario.get("complete_failure", False):
                    conn["status"] = "failed"
                    conn["capacity"] = 0
                else:
                    conn["status"] = "degraded"
                    conn["capacity"] = conn["capacity"] * (1 - scenario.get("capacity_reduction", 0.5))
    
    elif scenario["type"] == "demand_surge":
        # Increase demand at specified nodes
        for node in disrupted_network["nodes"]:
            if node["id"] in scenario["affected_nodes"] and "demand" in node:
                node["demand"] = node["demand"] * (1 + scenario["demand_increase"])
    
    elif scenario["type"] == "supply_shortage":
        # Reduce supply at specified nodes
        for node in disrupted_network["nodes"]:
            if node["id"] in scenario["affected_nodes"] and "supply" in node:
                node["supply"] = node["supply"] * (1 - scenario["supply_reduction"])
    
    return disrupted_network

def calculate_disruption_performance(original_network, disrupted_network, scenario):
    """
    Calculate performance metrics for a disrupted network.
    
    Args:
        original_network (dict): Original supply chain network
        disrupted_network (dict): Network after disruption
        scenario (dict): Disruption scenario details
        
    Returns:
        dict: Performance metrics under disruption
    """
    # Calculate network flow in original and disrupted networks
    original_flow = calculate_max_flow(original_network)
    disrupted_flow = calculate_max_flow(disrupted_network)
    
    # Calculate performance loss percentage
    performance_loss_pct = 0
    if original_flow > 0:
        performance_loss_pct = 100 * (original_flow - disrupted_flow) / original_flow
    
    # Calculate service level (percentage of demand that can still be met)
    service_level = max(0, min(100, 100 - performance_loss_pct))
    
    # Calculate recovery time based on scenario severity and type
    recovery_time = scenario.get("recovery_time", 0)
    if recovery_time == 0:
        # Estimate recovery time if not specified
        if scenario["type"] == "node_failure":
            # Node failures typically take longer to recover
            severity = scenario.get("capacity_reduction", 1.0)
            recovery_time = 24 + 72 * severity  # hours
        elif scenario["type"] == "connection_failure":
            severity = scenario.get("capacity_reduction", 1.0)
            recovery_time = 12 + 36 * severity  # hours
        elif scenario["type"] == "demand_surge":
            recovery_time = 24 * scenario.get("demand_increase", 0.5)  # hours
        elif scenario["type"] == "supply_shortage":
            recovery_time = 48 * scenario.get("supply_reduction", 0.5)  # hours
    
    # Calculate cost increase percentage
    cost_increase_pct = estimate_disruption_cost(
        original_network, disrupted_network, scenario, recovery_time
    )
    
    # Identify affected nodes
    affected_nodes = []
    for node in disrupted_network["nodes"]:
        if node.get("status") in ["failed", "degraded"]:
            affected_nodes.append(node["id"])
    
    return {
        "performance_loss_pct": performance_loss_pct,
        "service_level": service_level,
        "recovery_time": recovery_time,  # in hours
        "cost_increase_pct": cost_increase_pct,
        "affected_nodes": affected_nodes,
        "original_flow": original_flow,
        "disrupted_flow": disrupted_flow
    }

def calculate_max_flow(network):
    """
    Calculate maximum flow through a supply chain network using Ford-Fulkerson algorithm.
    This is a simplified implementation for resilience evaluation.
    
    Args:
        network (dict): Network with nodes and connections
        
    Returns:
        float: Maximum flow value
    """
    # Find source and sink nodes
    sources = [node for node in network["nodes"] if node.get("type") == "source" or "supply" in node]
    sinks = [node for node in network["nodes"] if node.get("type") == "sink" or "demand" in node]
    
    if not sources or not sinks:
        return 0
    
    # For simplicity, use the first source and sink
    source = sources[0]["id"]
    sink = sinks[0]["id"]
    
    # Create a capacity graph
    graph = defaultdict(dict)
    for conn in network["connections"]:
        if conn.get("status") != "failed":
            graph[conn["source"]][conn["target"]] = conn["capacity"]
            # Assume bidirectional if not specified
            if not conn.get("directed", False):
                graph[conn["target"]][conn["source"]] = conn["capacity"]
    
    # Initialize residual graph
    residual_graph = defaultdict(dict)
    for u in graph:
        for v in graph[u]:
            residual_graph[u][v] = graph[u][v]
            residual_graph[v][u] = 0  # Reverse edge for Ford-Fulkerson
    
    max_flow = 0
    
    # Find augmenting paths using BFS
    while True:
        # BFS to find an augmenting path
        path, flow = find_augmenting_path(residual_graph, source, sink)
        
        if not path:
            break  # No more augmenting paths
        
        max_flow += flow
        
        # Update residual capacities
        for i in range(len(path) - 1):
            u, v = path[i], path[i + 1]
            residual_graph[u][v] -= flow
            residual_graph[v][u] += flow
    
    return max_flow

def find_augmenting_path(graph, source, sink):
    """Helper function for max flow calculation using BFS"""
    visited = set()
    queue = deque([(source, float('inf'), [source])])
    
    while queue:
        node, flow, path = queue.popleft()
        
        if node == sink:
            return path, flow
        
        visited.add(node)
        
        for neighbor, capacity in graph[node].items():
            if neighbor not in visited and capacity > 0:
                new_flow = min(flow, capacity)
                queue.append((neighbor, new_flow, path + [neighbor]))
    
    return None, 0

def estimate_disruption_cost(original_network, disrupted_network, scenario, recovery_time):
    """
    Estimate the cost increase due to a disruption.
    
    Args:
        original_network (dict): Original supply chain network
        disrupted_network (dict): Network after disruption
        scenario (dict): Disruption scenario details
        recovery_time (float): Estimated recovery time in hours
        
    Returns:
        float: Percentage cost increase
    """
    # Base cost factors
    lost_sales_cost = scenario.get("lost_sales_cost", 1000)  # Cost per unit of lost sales
    recovery_cost_per_hour = scenario.get("recovery_cost_per_hour", 500)  # Cost per hour of recovery
    
    # Calculate original throughput and disrupted throughput
    original_flow = calculate_max_flow(original_network)
    disrupted_flow = calculate_max_flow(disrupted_network)
    
    # Lost throughput
    lost_throughput = max(0, original_flow - disrupted_flow)
    
    # Calculate costs
    lost_sales = lost_throughput * lost_sales_cost
    recovery_cost = recovery_time * recovery_cost_per_hour
    
    # Calculate original operational cost (simplified)
    original_cost = sum(conn.get("cost", 0) for conn in original_network["connections"])
    if original_cost == 0:
        original_cost = original_flow * 100  # Default cost if not specified
    
    # Additional transport costs due to rerouting
    rerouting_cost = 0
    if "rerouting_cost_factor" in scenario:
        rerouting_cost = original_cost * scenario["rerouting_cost_factor"]
    
    # Total disruption cost
    disruption_cost = lost_sales + recovery_cost + rerouting_cost
    
    # Calculate percentage increase
    if original_cost > 0:
        cost_increase_pct = 100 * disruption_cost / original_cost
    else:
        cost_increase_pct = 100
    
    return cost_increase_pct

def generate_recovery_options(disrupted_network, performance):
    """
    Generate recovery options for a disrupted network.
    
    Args:
        disrupted_network (dict): Network after disruption
        performance (dict): Performance metrics under disruption
        
    Returns:
        list: Recovery options sorted by effectiveness
    """
    options = []
    
    # Identify failed nodes and connections
    failed_nodes = [node for node in disrupted_network["nodes"] if node.get("status") == "failed"]
    failed_conns = [conn for conn in disrupted_network["connections"] if conn.get("status") == "failed"]
    
    # Option 1: Repair critical infrastructure
    if failed_nodes or failed_conns:
        repair_option = {
            "type": "repair",
            "description": "Repair critical failed infrastructure",
            "targets": [node["id"] for node in failed_nodes],
            "estimated_time": max(performance["recovery_time"] * 0.8, 24),  # hours
            "estimated_cost": len(failed_nodes) * 5000 + len(failed_conns) * 2000,  # arbitrary cost units
            "effectiveness": "high"
        }
        options.append(repair_option)
    
    # Option 2: Establish temporary connections
    if failed_conns:
        temp_conn_option = {
            "type": "temporary_connections",
            "description": "Establish temporary alternative routes",
            "estimated_time": 12,  # hours
            "estimated_cost": len(failed_conns) * 1500,  # arbitrary cost units
            "effectiveness": "medium"
        }
        options.append(temp_conn_option)
    
    # Option 3: Reallocate resources
    reallocation_option = {
        "type": "reallocation",
        "description": "Reallocate resources to prioritize critical customers",
        "estimated_time": 6,  # hours
        "estimated_cost": 1000,  # arbitrary cost units
        "effectiveness": "medium" if performance["performance_loss_pct"] < 50 else "low"
    }
    options.append(reallocation_option)
    
    # Option 4: Activate backup suppliers
    backup_option = {
        "type": "backup_suppliers",
        "description": "Activate backup suppliers or facilities",
        "estimated_time": 24,  # hours
        "estimated_cost": 8000,  # arbitrary cost units
        "effectiveness": "high" if performance["performance_loss_pct"] > 30 else "medium"
    }
    options.append(backup_option)
    
    # Sort options by effectiveness
    effectiveness_rank = {"high": 3, "medium": 2, "low": 1}
    options.sort(key=lambda x: effectiveness_rank.get(x["effectiveness"], 0), reverse=True)
    
    return options

def generate_resilience_recommendations(overall_metrics, scenario_results):
    """
    Generate recommendations to improve supply chain resilience.
    
    Args:
        overall_metrics (dict): Overall resilience metrics
        scenario_results (list): Results of individual scenarios
        
    Returns:
        list: Recommendations for improving resilience
    """
    recommendations = []
    
    # Add recommendations based on vulnerability score
    vulnerability = overall_metrics["vulnerability_score"]
    
    if vulnerability > 70:
        recommendations.append({
            "priority": "high",
            "category": "structural",
            "description": "Immediate action required: Redesign supply chain network structure to reduce single points of failure",
            "estimated_cost": "high",
            "implementation_time": "6-12 months"
        })
    
    if vulnerability > 50:
        recommendations.append({
            "priority": "high",
            "category": "redundancy",
            "description": "Develop backup suppliers for critical components and materials",
            "estimated_cost": "medium",
            "implementation_time": "3-6 months"
        })
    
    # Add recommendations based on critical nodes
    if overall_metrics["critical_nodes"]:
        critical_nodes_str = ", ".join(overall_metrics["critical_nodes"])
        recommendations.append({
            "priority": "high",
            "category": "critical_nodes",
            "description": f"Establish redundancy for critical nodes: {critical_nodes_str}",
            "estimated_cost": "medium to high",
            "implementation_time": "3-9 months"
        })
    
    # Add recommendations based on recovery time
    if overall_metrics["avg_recovery_time"] > 48:
        recommendations.append({
            "priority": "medium",
            "category": "recovery",
            "description": "Develop and practice emergency response procedures to reduce recovery time",
            "estimated_cost": "low",
            "implementation_time": "1-3 months"
        })
    
    # Add inventory-based recommendations
    if overall_metrics["avg_service_level"] < 80:
        recommendations.append({
            "priority": "medium",
            "category": "inventory",
            "description": "Increase safety stock levels for critical products",
            "estimated_cost": "medium",
            "implementation_time": "1-2 months"
        })
    
    # Add visibility-based recommendations
    recommendations.append({
        "priority": "medium",
        "category": "visibility",
        "description": "Implement real-time tracking and monitoring systems for early detection of disruptions",
        "estimated_cost": "medium",
        "implementation_time": "3-6 months"
    })
    
    # Add collaborative recommendations
    recommendations.append({
        "priority": "low",
        "category": "collaboration",
        "description": "Establish information sharing protocols with suppliers and customers",
        "estimated_cost": "low",
        "implementation_time": "2-4 months"
    })
    
    # Sort recommendations by priority
    priority_rank = {"high": 3, "medium": 2, "low": 1}
    recommendations.sort(key=lambda x: priority_rank.get(x["priority"], 0), reverse=True)
    
    return recommendations

def get_sample_facilities():
    """Return sample facility data for Sri Lanka"""
    return [
        # Production points (farms)
        {
            "id": "farm_1",
            "name": "Anuradhapura Rice Farm",
            "type": "farm",
            "lat": 8.3119,
            "lon": 80.4037,
            "production": 5000  # kg per week
        },
        {
            "id": "farm_2",
            "name": "Polonnaruwa Rice Field",
            "type": "farm",
            "lat": 7.9403,
            "lon": 81.0188,
            "production": 4200
        },
        {
            "id": "farm_3",
            "name": "Kurunegala Vegetable Farm",
            "type": "farm",
            "lat": 7.4763,
            "lon": 80.3673,
            "production": 3000
        },
        
        # Storage/Processing facilities
        {
            "id": "warehouse_1", 
            "name": "Dambulla Central Warehouse",
            "type": "warehouse",
            "lat": 7.8689,
            "lon": 80.6490,
            "capacity": 15000
        },
        {
            "id": "processing_1",
            "name": "Colombo Processing Center",
            "type": "processing",
            "lat": 6.9271,
            "lon": 79.8612,
            "capacity": 8000
        },
        {
            "id": "warehouse_2",
            "name": "Kandy Regional Storage",
            "type": "warehouse",
            "lat": 7.2906, 
            "lon": 80.6337,
            "capacity": 10000
        },
        
        # Markets and distribution centers
        {
            "id": "market_1",
            "name": "Colombo Central Market",
            "type": "market",
            "lat": 6.9271,
            "lon": 79.8612,
            "demand": 7000
        },
        {
            "id": "market_2",
            "name": "Kandy City Market",
            "type": "market",
            "lat": 7.2906,
            "lon": 80.6337,
            "demand": 4500
        },
        {
            "id": "market_3",
            "name": "Galle Market",
            "type": "market",
            "lat": 6.0535,
            "lon": 80.2210, 
            "demand": 3500
        },
        {
            "id": "market_4",
            "name": "Jaffna Market",
            "type": "market",
            "lat": 9.6615,
            "lon": 80.0255,
            "demand": 3000
        },
        {
            "id": "market_5",
            "name": "Batticaloa Market",
            "type": "market",
            "lat": 7.7102,
            "lon": 81.6924,
            "demand": 2500
        }
    ]