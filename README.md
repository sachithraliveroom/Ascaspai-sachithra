# ASCASPAI - Agricultural Supply Chain and Stakeholder Platform with AI Integration

![ASCASPAI Logo](attached_assets/LOGO.jpeg)

## Overview

ASCASPAI is a comprehensive web-based platform designed for the Sri Lankan agricultural ecosystem. The system integrates advanced machine learning models, real-time data processing, and stakeholder-specific interfaces to enhance agricultural productivity and supply chain efficiency.

The platform connects all key stakeholders in the agricultural value chain, providing role-based access to specialized tools and insights.

## Key Features

- **Advanced Crop Yield Prediction**: CNN and LSTM models for accurate forecasting
- **Drone Imagery Analysis**: Field monitoring and crop health assessment
- **Supply Chain Optimization**: Multi-objective optimization and VRP algorithms
- **Knowledge Sharing Platform**: Collaborative platform for agricultural knowledge exchange
- **Weather Integration**: Real-time weather data and agricultural recommendations
- **Blockchain Traceability**: Transparent tracking of agricultural products
- **Role-Based Dashboards**: 12 distinct stakeholder interfaces
- **Financial Tools**: Agricultural budgeting and loan management
- **Data Analysis**: Comprehensive agricultural data visualization

## Stakeholder Roles

The platform supports the following stakeholder roles:

1. Land Owner/Farmer
2. Land Registry Official
3. Environmental Authority
4. Agriculture Department
5. Materials Manufacturer
6. Transport Supplier
7. Economic Center Manager
8. Bank/Financial Institution
9. Storage Facility Provider
10. Value Addition Facility
11. Exporter
12. Super Admin

Each role has access to specific features and dashboards designed for their needs in the agricultural ecosystem.

## Technical Stack

- **Frontend**: Streamlit (Python-based web application framework)
- **Data Processing**: Pandas, NumPy, SciPy
- **Machine Learning**: TensorFlow, Scikit-learn, OpenCV
- **Visualization**: Plotly, Matplotlib, Folium
- **Data Storage**: PostgreSQL
- **APIs**: OpenWeatherMap, OpenStreetMap
- **Optimization**: Custom algorithms for VRP and multi-objective optimization

## Getting Started

For detailed instructions on using the ASCASPAI platform, please refer to the following documentation:

- [User Guide](ASCASPAI_User_Guide.md) - Comprehensive guide to all features
- [Quick Start Guide](ASCASPAI_Quick_Start_Guide.md) - Essential information to get started
- [Technical Architecture](ASCASPAI_Technical_Architecture.md) - System design and components
- [Knowledge Sharing Platform Guide](Knowledge_Sharing_Platform_Guide.md) - Specialized guide for the collaborative platform

## Development

This project is developed using Python 3.11+ and Streamlit framework. The application is structured into modular components for maintainability and scalability.

### Setup and Installation

1. Clone the repository
2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Configure environment variables for API keys
4. Run the application:
   ```
   streamlit run app.py
   ```

### Project Structure

- `app.py` - Main application entry point
- `pages/` - Feature modules for different system components
- `utils/` - Utility functions and helpers
- `models/` - Machine learning model definitions
- `assets/` - Static assets and resources
- `data/` - Sample data for demonstration

## Contact

For technical support or inquiries:
- Email: support@ascaspai.gov.lk
- Phone: +94 11 2345678 (Monday-Friday, 8:00 AM - 5:00 PM Sri Lanka Time)

## License

This project is developed for the Sri Lankan agricultural sector and is not publicly licensed for general distribution.

---

*ASCASPAI - Connecting Sri Lankan Agriculture with Intelligence*