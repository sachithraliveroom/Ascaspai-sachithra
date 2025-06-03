#!/bin/bash

# ASCASPAI Installation Script
# This script automates the installation process for ASCASPAI

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to detect OS
detect_os() {
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        if [ -f /etc/debian_version ]; then
            echo "debian"
        elif [ -f /etc/redhat-release ]; then
            echo "redhat"
        else
            echo "linux"
        fi
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        echo "macos"
    else
        echo "unknown"
    fi
}

# Function to install system dependencies
install_system_deps() {
    local os=$(detect_os)
    print_status "Installing system dependencies for $os..."
    
    case $os in
        "debian")
            sudo apt update
            sudo apt install -y python3 python3-pip python3-venv git curl build-essential
            ;;
        "redhat")
            sudo yum update -y
            sudo yum install -y python3 python3-pip git curl gcc gcc-c++ make
            ;;
        "macos")
            if ! command_exists brew; then
                print_error "Homebrew not found. Please install Homebrew first: https://brew.sh/"
                exit 1
            fi
            brew install python git curl
            ;;
        *)
            print_warning "Unknown OS. Please install Python 3.11+, pip, git, and curl manually."
            ;;
    esac
}

# Function to check Python version
check_python() {
    if command_exists python3; then
        local version=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
        local major=$(echo $version | cut -d. -f1)
        local minor=$(echo $version | cut -d. -f2)
        
        if [ "$major" -eq 3 ] && [ "$minor" -ge 11 ]; then
            print_success "Python $version found"
            return 0
        else
            print_error "Python 3.11+ required, found $version"
            return 1
        fi
    else
        print_error "Python 3 not found"
        return 1
    fi
}

# Function to create virtual environment
create_venv() {
    print_status "Creating virtual environment..."
    python3 -m venv venv
    source venv/bin/activate
    pip install --upgrade pip
    print_success "Virtual environment created"
}

# Function to install Python dependencies
install_python_deps() {
    print_status "Installing Python dependencies..."
    source venv/bin/activate
    
    # Install dependencies from pyproject.toml
    pip install -e .
    
    print_success "Python dependencies installed"
}

# Function to create directories
create_directories() {
    print_status "Creating necessary directories..."
    mkdir -p logs
    mkdir -p data
    mkdir -p ssl
    print_success "Directories created"
}

# Function to setup configuration
setup_config() {
    print_status "Setting up configuration..."
    
    # Create .env file from template
    if [ ! -f .env ]; then
        cp .env.example .env
        print_warning "Configuration file .env created from template"
        print_warning "Please edit .env file and add your API keys"
    fi
    
    # Create Streamlit config directory
    mkdir -p .streamlit
    
    # Create Streamlit config if it doesn't exist
    if [ ! -f .streamlit/config.toml ]; then
        cat > .streamlit/config.toml << 'EOF'
[server]
headless = true
address = "0.0.0.0"
port = 5000
enableCORS = false
enableXsrfProtection = false

[browser]
gatherUsageStats = false

[theme]
primaryColor = "#2E8B57"
backgroundColor = "#FFFFFF"
secondaryBackgroundColor = "#F0F2F6"
textColor = "#262730"
EOF
        print_success "Streamlit configuration created"
    fi
}

# Function to test installation
test_installation() {
    print_status "Testing installation..."
    source venv/bin/activate
    
    # Test import of key modules
    python3 -c "import streamlit; print('Streamlit version:', streamlit.__version__)" || {
        print_error "Streamlit import failed"
        return 1
    }
    
    python3 -c "import pandas; print('Pandas version:', pandas.__version__)" || {
        print_error "Pandas import failed"
        return 1
    }
    
    python3 -c "import numpy; print('NumPy version:', numpy.__version__)" || {
        print_error "NumPy import failed"
        return 1
    }
    
    print_success "Installation test passed"
}

# Function to create systemd service
create_systemd_service() {
    local install_dir=$(pwd)
    local username=$(whoami)
    
    print_status "Creating systemd service..."
    
    sudo tee /etc/systemd/system/ascaspai.service > /dev/null << EOF
[Unit]
Description=ASCASPAI Agricultural Intelligence Platform
After=network.target

[Service]
Type=simple
User=$username
Group=$username
WorkingDirectory=$install_dir
Environment=PATH=$install_dir/venv/bin
EnvironmentFile=$install_dir/.env
ExecStart=$install_dir/venv/bin/streamlit run app.py --server.port 5000
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

    sudo systemctl daemon-reload
    print_success "Systemd service created"
    print_status "To enable and start the service:"
    print_status "  sudo systemctl enable ascaspai"
    print_status "  sudo systemctl start ascaspai"
}

# Function to display next steps
show_next_steps() {
    print_success "ASCASPAI installation completed!"
    echo
    print_status "Next steps:"
    echo "1. Edit the .env file and add your API keys:"
    echo "   - OpenWeatherMap API key: https://openweathermap.org/api"
    echo "   - OpenAI API key: https://platform.openai.com/"
    echo "   - Anthropic API key: https://console.anthropic.com/"
    echo
    echo "2. Start the application:"
    echo "   source venv/bin/activate"
    echo "   streamlit run app.py --server.port 5000"
    echo
    echo "3. Or use systemd service (recommended for production):"
    echo "   sudo systemctl enable ascaspai"
    echo "   sudo systemctl start ascaspai"
    echo
    echo "4. Access the application at: http://localhost:5000"
    echo
    print_status "For production deployment, see the self-hosting guide."
}

# Main installation function
main() {
    echo "========================================"
    echo "    ASCASPAI Installation Script"
    echo "========================================"
    echo
    
    # Check for root user
    if [ "$EUID" -eq 0 ]; then
        print_error "Do not run this script as root"
        exit 1
    fi
    
    # Install system dependencies
    read -p "Install system dependencies? (y/N): " -r
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        install_system_deps
    fi
    
    # Check Python
    if ! check_python; then
        print_error "Please install Python 3.11+ and try again"
        exit 1
    fi
    
    # Create virtual environment
    create_venv
    
    # Install Python dependencies
    install_python_deps
    
    # Create directories
    create_directories
    
    # Setup configuration
    setup_config
    
    # Test installation
    test_installation
    
    # Create systemd service
    read -p "Create systemd service? (y/N): " -r
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        create_systemd_service
    fi
    
    # Show next steps
    show_next_steps
}

# Run main function
main "$@"