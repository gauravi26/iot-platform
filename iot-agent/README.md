# 🚀 IoT Remote Execution Agent for Raspberry Pi

A Python-based WebSocket agent that allows remote command execution on Raspberry Pi with real-time output streaming.

---

## 📋 Features

✅ **Real-time Command Execution** - Execute commands and stream output instantly  
✅ **WebSocket Server** - Lightweight, concurrent connection handling  
✅ **Health Checks** - HTTP endpoint for monitoring  
✅ **System Stats** - CPU, RAM, Disk monitoring  
✅ **Timeout Protection** - 30-second command timeout (configurable)  
✅ **Error Handling** - Graceful error recovery  
✅ **Logging** - Detailed logging of all events  

---

## 🔧 Installation

### Prerequisites

- **OS:** Raspbian GNU/Linux 10 (Buster) or later
- **Python:** 3.7 or higher
- **ZeroTier:** Already configured with IP `10.241.254.162`

### Step 1: Clone Repository

```bash
git clone <repo-url>
cd iot-agent