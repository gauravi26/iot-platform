#!/bin/bash

# ============================================================
# Systemd Service Setup Script
# ============================================================

if [[ $EUID -ne 0 ]]; then
   echo "❌ Run with sudo: sudo bash setup_systemd.sh"
   exit 1
fi

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_BIN="$PROJECT_DIR/venv/bin/python3"

if [ ! -f "$PYTHON_BIN" ]; then
    echo "❌ Virtual environment not found. Run setup.sh first"
    exit 1
fi

echo "1️⃣  Installing service..."
cp "$PROJECT_DIR/systemd/iot-agent.service" /etc/systemd/system/
sed -i "s|__PROJECT_DIR__|$PROJECT_DIR|g" /etc/systemd/system/iot-agent.service
sed -i "s|__PYTHON_BIN__|$PYTHON_BIN|g" /etc/systemd/system/iot-agent.service
echo "✓ Service installed"

echo "2️⃣  Reloading systemd..."
systemctl daemon-reload
echo "✓ Reloaded"

echo "3️⃣  Starting service..."
systemctl start iot-agent.service
echo "✓ Started"

echo ""
echo "✅ Service installed!"
echo ""
echo "Commands:"
echo "  Status:   sudo systemctl status iot-agent"
echo "  Logs:     sudo journalctl -u iot-agent -f"
echo ""