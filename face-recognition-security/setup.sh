#!/bin/bash
echo "====================================="
echo "Face Recognition Security System Setup"
echo "====================================="
# Update system
echo "[1/6] Updating system..."
sudo apt-get update
sudo apt-get upgrade -y
# Install system dependencies
echo "[2/6] Installing system dependencies..."
sudo apt-get install -y \
build-essential \
cmake \
gfortran \
git \
wget \
curl \
libatlas-base-dev \
libavcodec-dev \
libavformat-dev \
libboost-all-dev \
libgtk2.0-dev \
libjpeg-dev \
liblapack-dev \
libswscale-dev \
pkg-config \
python3-dev \
python3-numpy \
python3-pip \
python3-picamera2
# Install Python packages
echo "[3/6] Installing Python packages..."
pip3 install -r requirements.txt
# Create project directories
echo "[4/6] Creating project directories..."
mkdir -p dataset
mkdir -p models
mkdir -p logs
mkdir -p static/images
# Set up camera
echo "[5/6] Enabling camera..."
sudo raspi-config nonint do_camera 0
# Initialize database
echo "[6/6] Initializing database..."
python3 -c "from app.main import app, db;\nwith app.app_context():\ndb.create_all();\nprint('[INFO] Database initialized')"
echo "====================================="
echo "Setup complete!"
echo "====================================="
echo ""
echo "Next steps:"
echo "1. Add users: python3 scripts/capture_images.py <username>"
echo "2. Train model: python3 scripts/train_model.py"
echo "3. Test hardware: python3 scripts/test_hardware.py"
echo "4. Run application: ./run.sh"
