"""
Configuration for IoT Remote Execution Agent
"""
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Server Configuration
AGENT_HOST = os.getenv("AGENT_HOST", "0.0.0.0")
AGENT_PORT = int(os.getenv("AGENT_PORT", 8000))
HEALTH_CHECK_PORT = int(os.getenv("HEALTH_CHECK_PORT", 8001))

# Agent Configuration
AGENT_NAME = os.getenv("AGENT_NAME", "pi-gauravi")
AGENT_VERSION = "1.0.0"
MAX_COMMAND_TIMEOUT = int(os.getenv("MAX_COMMAND_TIMEOUT", 30))

# Security Configuration (add later)
ENABLE_AUTH = os.getenv("ENABLE_AUTH", "False").lower() == "true"
AGENT_TOKEN = os.getenv("AGENT_TOKEN", "")

# Logging Configuration
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = os.getenv("LOG_FILE", "/var/log/iot-agent/agent.log")

# Allowed Commands (Whitelist - add security later)
ALLOWED_COMMANDS = [
    "python3",
    "python",
    "bash",
    "sh",
    "echo",
    "ls",
    "pwd",
    "whoami",
    "date",
    "uname",
]

# Blocked Commands (Blacklist)
BLOCKED_COMMANDS = [
    "rm",
    "dd",
    "reboot",
    "shutdown",
    "halt",
    "poweroff",
    "sudo",
    "su",
]

# Resource Limits
MAX_BUFFER_SIZE = 65536  # 64KB
MAX_OUTPUT_SIZE = 1048576  # 1MB

print(f"✓ Configuration loaded: Agent '{AGENT_NAME}' ready")