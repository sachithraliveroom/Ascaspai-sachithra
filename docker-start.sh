#!/bin/bash

# ASCASPAI Docker Quick Start Script
# This script helps you quickly deploy ASCASPAI using Docker

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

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

# Check if Docker is installed
check_docker() {
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed. Please install Docker first."
        echo "Visit: https://docs.docker.com/get-docker/"
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
        print_error "Docker Compose is not available. Please install Docker Compose."
        exit 1
    fi
    
    print_success "Docker and Docker Compose are available"
}

# Setup environment file
setup_env() {
    if [ ! -f .env ]; then
        print_status "Creating .env file from template..."
        cp .env.example .env
        print_warning "Please edit .env file and add your API keys before starting"
        return 1
    fi
    return 0
}

# Create SSL directory and self-signed certificates for development
setup_ssl() {
    print_status "Setting up SSL certificates..."
    mkdir -p ssl
    
    if [ ! -f ssl/certificate.crt ] || [ ! -f ssl/private.key ]; then
        print_status "Generating self-signed SSL certificates for development..."
        openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
            -keyout ssl/private.key \
            -out ssl/certificate.crt \
            -subj "/C=US/ST=State/L=City/O=Organization/CN=localhost"
        print_success "SSL certificates generated"
    fi
}

# Start services
start_services() {
    local profile=${1:-""}
    
    print_status "Starting ASCASPAI services..."
    
    if [ -n "$profile" ]; then
        docker-compose --profile "$profile" up -d
    else
        docker-compose up -d ascaspai
    fi
    
    print_status "Waiting for services to start..."
    sleep 10
    
    # Check if services are running
    if docker-compose ps | grep -q "Up"; then
        print_success "Services started successfully"
        return 0
    else
        print_error "Failed to start services"
        return 1
    fi
}

# Show logs
show_logs() {
    print_status "Showing application logs..."
    docker-compose logs -f ascaspai
}

# Stop services
stop_services() {
    print_status "Stopping ASCASPAI services..."
    docker-compose down
    print_success "Services stopped"
}

# Show status
show_status() {
    echo "========================================"
    echo "    ASCASPAI Service Status"
    echo "========================================"
    docker-compose ps
    echo
    
    if docker-compose ps | grep -q "Up"; then
        print_success "ASCASPAI is running"
        echo "Access the application at: http://localhost:5000"
        echo "API documentation: http://localhost:5000/docs"
    else
        print_warning "ASCASPAI is not running"
    fi
}

# Update services
update_services() {
    print_status "Updating ASCASPAI services..."
    docker-compose pull
    docker-compose build --no-cache
    docker-compose up -d
    print_success "Services updated"
}

# Backup data
backup_data() {
    local backup_dir="backups/$(date +%Y%m%d_%H%M%S)"
    print_status "Creating backup in $backup_dir..."
    
    mkdir -p "$backup_dir"
    
    # Backup volumes
    docker run --rm -v ascaspai_postgres_data:/source -v "$(pwd)/$backup_dir":/backup alpine tar czf /backup/postgres_data.tar.gz -C /source .
    docker run --rm -v ascaspai_redis_data:/source -v "$(pwd)/$backup_dir":/backup alpine tar czf /backup/redis_data.tar.gz -C /source .
    
    # Backup application data
    cp -r data "$backup_dir/" 2>/dev/null || true
    cp -r logs "$backup_dir/" 2>/dev/null || true
    cp .env "$backup_dir/" 2>/dev/null || true
    
    print_success "Backup created in $backup_dir"
}

# Show help
show_help() {
    echo "ASCASPAI Docker Management Script"
    echo
    echo "Usage: $0 [COMMAND] [OPTIONS]"
    echo
    echo "Commands:"
    echo "  start [profile]     Start ASCASPAI services (profiles: production, database, cache)"
    echo "  stop               Stop ASCASPAI services"
    echo "  restart [profile]  Restart ASCASPAI services"
    echo "  status             Show service status"
    echo "  logs               Show application logs"
    echo "  update             Update services to latest version"
    echo "  backup             Create backup of data"
    echo "  setup              Initial setup (creates .env and SSL certificates)"
    echo "  help               Show this help message"
    echo
    echo "Examples:"
    echo "  $0 setup              # Initial setup"
    echo "  $0 start              # Start basic services"
    echo "  $0 start production   # Start with production profile (nginx, postgres, redis)"
    echo "  $0 logs               # View logs"
    echo "  $0 backup             # Create backup"
}

# Main function
main() {
    local command=${1:-"help"}
    local option=${2:-""}
    
    case $command in
        "setup")
            check_docker
            setup_env
            setup_ssl
            print_success "Setup completed. Edit .env file and run '$0 start' to begin."
            ;;
        "start")
            check_docker
            if ! setup_env; then
                print_error "Please edit .env file with your API keys before starting"
                exit 1
            fi
            setup_ssl
            start_services "$option"
            show_status
            ;;
        "stop")
            stop_services
            ;;
        "restart")
            check_docker
            stop_services
            start_services "$option"
            show_status
            ;;
        "status")
            show_status
            ;;
        "logs")
            show_logs
            ;;
        "update")
            check_docker
            update_services
            show_status
            ;;
        "backup")
            backup_data
            ;;
        "help"|*)
            show_help
            ;;
    esac
}

main "$@"