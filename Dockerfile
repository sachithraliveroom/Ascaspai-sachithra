FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    software-properties-common \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copy project files
COPY pyproject.toml .
COPY uv.lock .

# Install Python dependencies
RUN pip install --no-cache-dir \
    folium>=0.19.5 \
    plotly>=6.0.1 \
    streamlit-folium>=0.25.0 \
    streamlit>=1.44.1 \
    scikit-learn>=1.6.1 \
    pandas>=2.2.3 \
    numpy>=2.2.5 \
    trafilatura>=2.0.0 \
    requests>=2.32.3 \
    statsmodels>=0.14.4 \
    scipy>=1.15.2 \
    openai>=1.76.2 \
    tensorflow>=2.14.0 \
    matplotlib>=3.10.1 \
    seaborn>=0.13.2 \
    anthropic>=0.50.0 \
    opencv-python-headless>=4.11.0.86 \
    networkx>=3.4.2

# Copy application code
COPY . .

# Create non-root user
RUN useradd --create-home --shell /bin/bash app \
    && chown -R app:app /app
USER app

# Create necessary directories
RUN mkdir -p /app/logs /app/.streamlit

# Create Streamlit config
RUN echo '[server]\nheadless = true\naddress = "0.0.0.0"\nport = 5000\nenableCORS = false\nenableXsrfProtection = false\n\n[browser]\ngatherUsageStats = false' > /app/.streamlit/config.toml

# Expose port
EXPOSE 5000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:5000/_stcore/health || exit 1

# Start application
CMD ["streamlit", "run", "app.py", "--server.port=5000", "--server.address=0.0.0.0"]