#!/bin/bash

echo "========================================="
echo "Fraud Detection System - Setup Script"
echo "========================================="
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Error: Docker is not running. Please start Docker first."
    exit 1
fi

# Start ClickHouse
echo "🚀 Starting ClickHouse..."
docker-compose up -d

echo "⏳ Waiting for ClickHouse to be ready (15 seconds)..."
sleep 15

# Install Python dependencies
echo ""
echo "📦 Installing Python dependencies..."
pip install -q -r requirements.txt

# Generate dataset
echo ""
echo "📊 Generating fraud detection dataset..."
python generate_dataset.py

# Setup ClickHouse schema
echo ""
echo "🗄️  Setting up ClickHouse database schema..."
python setup_clickhouse.py

# Load data
echo ""
echo "⬆️  Loading data into ClickHouse..."
python load_data.py

echo ""
echo "========================================="
echo "✅ Setup Complete!"
echo "========================================="
echo ""
echo "To run the Streamlit app:"
echo "  streamlit run app.py"
echo ""
echo "The app will open at: http://localhost:8501"
echo ""
echo "To stop ClickHouse:"
echo "  docker-compose down"
echo ""
