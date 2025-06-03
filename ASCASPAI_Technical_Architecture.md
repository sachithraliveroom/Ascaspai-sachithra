# ASCASPAI Technical Architecture

## Agricultural Supply Chain and Stakeholder Platform with AI Integration

**Version 1.0 | May 2025**

---

## System Overview

ASCASPAI (Agricultural Supply Chain and Stakeholder Platform with AI Integration) is a comprehensive web-based platform designed for the Sri Lankan agricultural ecosystem. The system integrates advanced machine learning models, real-time data processing, and stakeholder-specific interfaces to enhance agricultural productivity and supply chain efficiency.

This document outlines the technical architecture, components, frameworks, and integration points of the ASCASPAI system.

---

## Architecture Diagram

```
┌───────────────────────────────────────────────────────────────────────┐
│                              PRESENTATION LAYER                        │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐ │
│  │ Streamlit│  │Responsive│  │Interactive│ │   Data   │  │  Mobile   │ │
│  │   UI     │  │ Layouts  │  │   Maps   │  │Dashboards│  │Optimization│ │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘  └──────────┘ │
└───────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌───────────────────────────────────────────────────────────────────────┐
│                             APPLICATION LAYER                          │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐ │
│  │   Role   │  │  Feature │  │Authentication│ Session │  │  Error   │ │
│  │Management│  │  Modules │  │  Security │  │ Mgmt   │  │ Handling  │ │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘  └──────────┘ │
└───────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌───────────────────────────────────────────────────────────────────────┐
│                             SERVICE LAYER                              │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐ │
│  │   Data   │  │  Machine │  │Optimization│ │ External │  │Blockchain│ │
│  │Processing│  │ Learning │  │ Algorithms │ │ API     │  │Integration│ │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘  └──────────┘ │
└───────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌───────────────────────────────────────────────────────────────────────┐
│                              DATA LAYER                                │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐ │
│  │ Database │  │ File     │  │ Cache    │  │ML Model  │  │Distributed│ │
│  │ Storage  │  │ Storage  │  │ Storage  │  │Repository│  │  Ledger   │ │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘  └──────────┘ │
└───────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌───────────────────────────────────────────────────────────────────────┐
│                        INFRASTRUCTURE LAYER                            │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐ │
│  │  Cloud   │  │Monitoring│  │ Scaling  │  │ Backup  │  │  DevOps   │ │
│  │ Services │  │   Tools  │  │ Services │  │ Systems │  │  Pipeline │ │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘  └──────────┘ │
└───────────────────────────────────────────────────────────────────────┘
```

---

## Technology Stack

### Frontend

- **Primary Framework**: Streamlit (Python-based web application framework)
- **Interactive Maps**: Folium (Python wrapper for Leaflet.js)
- **Data Visualization**: Plotly, Matplotlib, Seaborn
- **UI Components**: Streamlit native components, custom HTML/CSS via st.markdown
- **Responsive Design**: Streamlit layout components (columns, containers)

### Backend

- **Language**: Python 3.11+
- **Web Framework**: Streamlit (serving both as frontend and application layer)
- **Authentication**: Custom implementation within Streamlit session state
- **Role-Based Access Control**: Permission verification layer
- **Data Processing**: Pandas, NumPy, SciPy
- **API Services**: RESTful architecture with request library

### Machine Learning

- **Frameworks**: TensorFlow, Scikit-learn
- **Image Processing**: OpenCV (cv2)
- **CNN Models**: Custom architectures for spatial data analysis
- **LSTM Models**: Time-series prediction for crop yield forecasting
- **Ensemble Models**: Combined predictions from multiple model types
- **Model Storage**: Serialized models using joblib/pickle

### Data Storage

- **Database**: PostgreSQL (relational database)
- **File Storage**: Server file system (structured hierarchy)
- **Caching**: Redis for performance optimization
- **Temporary Storage**: Session state for user-specific data

### Integration Points

- **Weather API**: OpenWeatherMap API
- **Mapping Services**: OpenStreetMap
- **Blockchain**: Hyperledger Fabric (for traceability)
- **External Data Sources**: Government agricultural databases
- **Payment Gateway**: For marketplace transactions (implementation TBD)

### Optimization Algorithms

- **Vehicle Routing**: Clarke-Wright Savings Algorithm, Nearest Neighbor, Sweep
- **Multi-Objective Optimization**: Custom implementation with weighted objectives
- **Inventory Optimization**: Economic Order Quantity (EOQ) and variants
- **Network Design**: Facility location algorithms

### DevOps & Infrastructure

- **Deployment**: Containerized application
- **Scaling**: Horizontal scaling for handling peak loads
- **Monitoring**: Application and system metrics tracking
- **Backup**: Automated database and file system backups
- **Security**: HTTPS, input validation, parameterized queries

---

## Component Details

### Presentation Layer

The presentation layer is built primarily using Streamlit, which provides both the web application framework and UI components. The interface is designed to be responsive and accessible across devices with special considerations for field use on mobile devices.

**Key Components:**
- **Dashboard UI**: Role-specific dashboards with KPIs and quick actions
- **Interactive Maps**: Geospatial visualization using Folium
- **Data Visualization**: Charts and graphs using Plotly and Matplotlib
- **Form Handling**: User input collection and validation
- **Responsive Layout**: Column-based design that adapts to screen sizes

### Application Layer

The application layer manages user sessions, role-based permissions, feature routing, and error handling.

**Key Components:**
- **Authentication System**: Login/logout management
- **Role Management**: 12 distinct stakeholder roles with specific permissions
- **Feature Routing**: Navigation management across application modules
- **Session Management**: Maintaining user state and context
- **Error Handling**: Graceful error management and feedback

### Service Layer

The service layer contains the core business logic, data processing, machine learning, and integration with external services.

**Key Components:**
- **Data Processing Services**: Data transformation and analysis pipelines
- **Machine Learning Services**: Model training, execution, and result interpretation
- **Optimization Services**: Supply chain and logistics optimization algorithms
- **External API Services**: Integration with weather, mapping, and other services
- **Blockchain Services**: Management of distributed ledger for traceability

### Data Layer

The data layer handles persistent storage, caching, and data access patterns.

**Key Components:**
- **Database Access**: PostgreSQL connection and query management
- **File System Access**: Storage and retrieval of documents and images
- **Cache Management**: Performance optimization through caching
- **ML Model Repository**: Storage and versioning of machine learning models
- **Distributed Ledger**: Blockchain record management for traceability

### Infrastructure Layer

The infrastructure layer provides the foundation for running the application in a reliable, scalable, and secure manner.

**Key Components:**
- **Cloud Hosting**: Server infrastructure and network management
- **Monitoring Systems**: Performance and error tracking
- **Scaling Services**: Load balancing and resource management
- **Backup Systems**: Data protection and disaster recovery
- **DevOps Pipeline**: Continuous integration and deployment

---

## Machine Learning Models

### CNN (Convolutional Neural Network)

Used for spatial data analysis, particularly for drone imagery processing and field analysis.

**Architecture:**
- **Input**: Image data (RGB, multispectral)
- **Convolutional Layers**: Feature extraction from spatial data
- **Pooling Layers**: Dimensionality reduction
- **Fully Connected Layers**: Classification/regression for predictions
- **Output**: Crop health indices, yield predictions

**Applications:**
- Crop health assessment from drone imagery
- Field boundary detection
- Crop type classification from satellite imagery
- Spatial anomaly detection

### LSTM (Long Short-Term Memory)

Used for time-series analysis, particularly for historical yield data and weather patterns.

**Architecture:**
- **Input**: Time-series data (historical yields, weather, etc.)
- **LSTM Cells**: Capture temporal dependencies
- **Dropout Layers**: Prevent overfitting
- **Dense Layers**: Final prediction computation
- **Output**: Future yield predictions, trend forecasts

**Applications:**
- Seasonal yield forecasting
- Weather pattern impact prediction
- Price trend analysis
- Resource requirement forecasting

### Ensemble Models

Combination of multiple model types for improved prediction accuracy.

**Architecture:**
- **Component Models**: CNN, LSTM, and traditional ML models
- **Weighting Mechanism**: Dynamic or fixed weighting of component predictions
- **Ensemble Method**: Stacking or averaging of predictions
- **Output**: Consolidated predictions with confidence intervals

**Applications:**
- High-precision crop yield forecasting
- Risk assessment for agricultural loans
- Climate impact analysis
- Multi-factor agricultural planning

---

## Data Flow

### User Authentication Flow

1. User provides credentials (username, password, role)
2. System verifies credentials against database
3. Upon successful authentication, session is created
4. Role-specific permissions are loaded into session
5. User is redirected to appropriate dashboard

### Crop Prediction Flow

1. User inputs field data and crop parameters
2. System retrieves historical and environmental data
3. Data preprocessing pipeline prepares information for models
4. Appropriate ML models are selected and executed
5. Results are post-processed with confidence intervals
6. Prediction is displayed with visualizations and recommendations
7. Optional: Results are saved to user's history

### Supply Chain Optimization Flow

1. User defines optimization parameters and constraints
2. System retrieves relevant network and cost data
3. Optimization algorithms are executed (VRP, multi-objective)
4. Results are evaluated against constraints
5. Multiple solution scenarios are generated
6. Solutions are presented with visualizations and KPIs
7. User selects and implements preferred solution

### Blockchain Traceability Flow

1. Product batch is created with initial data
2. QR code/identifier is generated for the batch
3. As product moves through supply chain, transactions are recorded
4. Each transaction is validated and added to the blockchain
5. End users can verify complete history by scanning code
6. Analytics are generated from aggregated blockchain data

---

## Security Architecture

### Authentication & Authorization

- **Password Security**: Salted hashing, complexity requirements
- **Session Management**: Secure cookies, timeout policies
- **Role-Based Access Control**: Fine-grained permission system
- **API Security**: Authentication token requirement
- **Login Monitoring**: Tracking and limiting login attempts

### Data Protection

- **Encryption**: Data-at-rest and data-in-transit encryption
- **Input Validation**: Form validation and sanitization
- **Query Security**: Parameterized queries to prevent injection
- **File Security**: Validation of uploads, secure storage paths
- **Personal Data**: Compliance with data protection regulations

### Infrastructure Security

- **Network Security**: Firewall configuration, port restrictions
- **HTTPS**: TLS encryption for all communications
- **Server Hardening**: Minimal attack surface, regular updates
- **Monitoring**: Intrusion detection, unusual activity alerts
- **Backup Security**: Encrypted backups, secure storage

---

## Scalability Considerations

### Horizontal Scaling

- **Web Tier**: Multiple application instances behind load balancer
- **Database**: Read replicas for query distribution
- **Cache Layer**: Distributed caching for performance
- **Processing**: Distributed task processing for ML workloads

### Vertical Scaling

- **Memory Optimization**: Efficient data structures and algorithms
- **Computation Optimization**: Vectorized operations for ML
- **Database Indexing**: Strategic indexes for query performance
- **Code Profiling**: Identification and optimization of bottlenecks

### Performance Enhancements

- **Caching Strategy**: Multi-level caching of expensive calculations
- **Lazy Loading**: Deferred data retrieval for UI components
- **Asynchronous Processing**: Background tasks for non-critical operations
- **Data Partitioning**: Sharding strategies for large datasets

---

## Integration Architecture

### External APIs

- **Weather Data**: OpenWeatherMap API with fallback mechanisms
- **Mapping Services**: OpenStreetMap with Folium integration
- **Government Data**: Scheduled data synchronization with official sources
- **Market Prices**: API-based integration with agricultural markets

### Data Exchange Formats

- **API Responses**: JSON for structured data exchange
- **File Exports**: CSV, Excel, PDF for reports and data exchange
- **Image Formats**: JPEG, PNG, TIFF for imagery analysis
- **Geospatial Data**: GeoJSON for boundary and location data

### Error Handling

- **API Failures**: Graceful degradation with fallbacks
- **Rate Limiting**: Handling of API usage limits
- **Data Validation**: Verification of external data integrity
- **Logging**: Comprehensive error logging for troubleshooting

---

## Future Architectural Considerations

### AI Enhancement

- **Advanced Computer Vision**: Integration of newer CNN architectures
- **Natural Language Processing**: For knowledge base search and summarization
- **Reinforcement Learning**: For dynamic optimization problems
- **Federated Learning**: For collaborative model improvement while preserving privacy

### Blockchain Expansion

- **Smart Contracts**: Automated contract execution for marketplace
- **Decentralized Identity**: Enhanced stakeholder verification
- **Cross-Chain Integration**: Compatibility with other agricultural blockchains
- **NFT-Based Certification**: Non-fungible tokens for unique product certification

### IoT Integration

- **Sensor Networks**: Real-time field monitoring devices
- **Automated Weather Stations**: Direct data collection
- **Smart Irrigation**: Integrated control systems
- **Drone Integration**: Automated image collection and analysis

### Mobile Enhancements

- **Offline Capability**: Functionality without continuous connectivity
- **Field Data Collection**: Mobile-optimized interfaces for in-field use
- **Location Services**: Enhanced GPS integration for precision
- **Push Notifications**: Real-time alerts for critical events

---

## Appendix

### Machine Learning Model Specifications

**CNN Model Architecture:**
- Input Shape: (256, 256, 3) for RGB images
- Convolutional Layers: 5 layers with increasing filters (32, 64, 128, 256, 512)
- Pooling: Max pooling with 2x2 windows
- Activation: ReLU in hidden layers, linear in output layer
- Output: Variable based on prediction type

**LSTM Model Architecture:**
- Input Shape: (time_steps, features)
- LSTM Layers: 2 stacked layers (128, 64 units)
- Dropout Rate: 0.2 between layers
- Dense Layers: 2 layers (32, 1 units)
- Activation: Tanh in LSTM, linear in output
- Output: Time series prediction

### Technology Version Details

- Python: 3.11.x
- Streamlit: 1.32.x
- Pandas: 2.2.x
- NumPy: 2.0.x
- TensorFlow: 2.15.x
- Scikit-learn: 1.4.x
- OpenCV: 4.8.x
- PostgreSQL: 16.x
- Folium: 0.15.x
- Plotly: 5.18.x

### API Endpoints Documentation

Detailed technical documentation for all internal API endpoints is maintained separately in the API documentation system.

---

*This document is intended for technical stakeholders and development teams. For user-focused documentation, please refer to the ASCASPAI User Guide.*