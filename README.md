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

## Quick Start

### Option 1: Automated Installation
```bash
# Clone repository
git clone <repository-url>
cd ascaspai

# Run automated installer
chmod +x install.sh
./install.sh

# Configure API keys
cp .env.example .env
# Edit .env with your API keys

# Start application
source venv/bin/activate
streamlit run app.py --server.port 5000
```

### Option 2: Docker Deployment
```bash
# Quick setup
chmod +x docker-start.sh
./docker-start.sh setup

# Edit .env file with API keys
# Start services
./docker-start.sh start
```

### Option 3: Production Docker
```bash
# Full production stack with nginx, postgres, redis
./docker-start.sh start production
```

## Self-Hosting

For complete deployment instructions, see the [Self-Hosting Guide](./ASCASPAI_Self_Hosting_Guide.md) which covers:

- System requirements and installation methods
- Environment configuration and API setup
- Database configuration (SQLite/PostgreSQL)
- Production deployment with Docker and nginx
- Security considerations and SSL setup
- Monitoring, backup, and maintenance strategies

## API Keys Required

To access all features, obtain API keys from:

1. **OpenWeatherMap** (Free tier available)
   - Visit: https://openweathermap.org/api
   - Required for weather data integration

2. **OpenAI** (Paid service)
   - Visit: https://platform.openai.com/
   - Required for AI-powered predictions

3. **Anthropic** (Paid service)
   - Visit: https://console.anthropic.com/
   - Required for advanced AI features

Add these to your `.env` file after copying from `.env.example`.

## Documentation

- [Self-Hosting Guide](ASCASPAI_Self_Hosting_Guide.md) - Complete deployment instructions
- [User Guide](ASCASPAI_User_Guide.md) - Comprehensive guide to all features
- [Quick Start Guide](ASCASPAI_Quick_Start_Guide.md) - Essential information to get started
- [Technical Architecture](ASCASPAI_Technical_Architecture.md) - System design and components
- [Knowledge Sharing Platform Guide](Knowledge_Sharing_Platform_Guide.md) - Collaborative platform guide

## Access Application

Once running, access ASCASPAI at:
- **Development**: http://localhost:5000
- **Production**: https://your-domain.com

Default credentials for testing:
- **Username**: admin
- **Password**: admin
- **Role**: Super Admin

## Docker Management

```bash
# View status
./docker-start.sh status

# View logs
./docker-start.sh logs

# Update services
./docker-start.sh update

# Create backup
./docker-start.sh backup

# Stop services
./docker-start.sh stop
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