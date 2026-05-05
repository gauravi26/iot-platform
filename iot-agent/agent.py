"""
IoT Remote Execution Agent for Raspberry Pi
Accepts WebSocket connections and executes commands with real-time output streaming
"""

import asyncio
import websockets
import json
import logging
import psutil
import socket
import subprocess
import sys
from datetime import datetime
from typing import Set, Dict
from http.server import HTTPServer, BaseHTTPRequestHandler
from threading import Thread
import config

# ============================================================
# LOGGING SETUP
# ============================================================

logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        # logging.FileHandler(config.LOG_FILE) if os.path.exists(os.path.dirname(config.LOG_FILE)) else None
    ]
)
logger = logging.getLogger(__name__)

# ============================================================
# GLOBAL STATE
# ============================================================

connected_clients: Set[websockets.WebSocketServerProtocol] = set()
command_history: Dict[str, dict] = {}
command_counter = 0

# ============================================================
# UTILITY FUNCTIONS
# ============================================================

def get_system_stats():
    """Get current system statistics"""
    try:
        return {
            "cpu_percent": psutil.cpu_percent(interval=0.1),
            "memory_percent": psutil.virtual_memory().percent,
            "disk_percent": psutil.disk_usage('/').percent,
            "cpu_count": psutil.cpu_count(),
            "memory_total_mb": psutil.virtual_memory().total / (1024 ** 2),
            "memory_available_mb": psutil.virtual_memory().available / (1024 ** 2),
        }
    except Exception as e:
        logger.error(f"Error getting system stats: {e}")
        return {}

def get_device_info():
    """Get device information"""
    try:
        hostname = socket.gethostname()
        return {
            "hostname": hostname,
            "agent_name": config.AGENT_NAME,
            "agent_version": config.AGENT_VERSION,
            "platform": sys.platform,
            "python_version": sys.version,
            "zerotier_ip": "10.241.254.162",
        }
    except Exception as e:
        logger.error(f"Error getting device info: {e}")
        return {}

async def execute_command(command: str, timeout: int = config.MAX_COMMAND_TIMEOUT):
    """
    Execute a command asynchronously and yield output in real-time
    """
    logger.info(f"Executing command: {command}")
    
    try:
        # Create process
        process = await asyncio.create_subprocess_shell(
            command,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            stdin=asyncio.subprocess.PIPE,
        )
        
        # Yield initial status
        yield {
            "type": "execution_start",
            "timestamp": datetime.now().isoformat(),
            "pid": process.pid,
        }
        
        try:
            # Wait for process with timeout
            stdout, stderr = await asyncio.wait_for(
                process.communicate(),
                timeout=timeout
            )
            
            # Decode output
            stdout_text = stdout.decode('utf-8', errors='replace')
            stderr_text = stderr.decode('utf-8', errors='replace')
            
            # Yield stdout
            if stdout_text:
                yield {
                    "type": "stdout",
                    "data": stdout_text,
                    "timestamp": datetime.now().isoformat(),
                }
            
            # Yield stderr
            if stderr_text:
                yield {
                    "type": "stderr",
                    "data": stderr_text,
                    "timestamp": datetime.now().isoformat(),
                }
            
            # Yield exit code
            yield {
                "type": "execution_end",
                "exit_code": process.returncode,
                "timestamp": datetime.now().isoformat(),
            }
            
        except asyncio.TimeoutError:
            # Command timed out
            process.kill()
            await process.wait()
            
            yield {
                "type": "error",
                "error": f"Command timeout (>{timeout}s)",
                "timestamp": datetime.now().isoformat(),
            }
            
    except Exception as e:
        logger.error(f"Error executing command: {e}")
        yield {
            "type": "error",
            "error": str(e),
            "timestamp": datetime.now().isoformat(),
        }

# ============================================================
# WEBSOCKET HANDLERS
# ============================================================

async def handle_client(websocket, path):
    """Handle incoming WebSocket connections"""
    client_id = f"{websocket.remote_address[0]}:{websocket.remote_address[1]}"
    logger.info(f"✓ Client connected: {client_id}")
    
    connected_clients.add(websocket)
    
    try:
        # Send welcome message
        await websocket.send(json.dumps({
            "type": "welcome",
            "message": "IoT Remote Execution Agent",
            "device_info": get_device_info(),
            "system_stats": get_system_stats(),
            "timestamp": datetime.now().isoformat(),
        }))
        
        # Listen for commands
        async for message in websocket:
            try:
                data = json.loads(message)
                command_type = data.get("type")
                
                logger.info(f"[{client_id}] Received: {command_type}")
                
                # ========== COMMAND: execute ==========
                if command_type == "execute":
                    command = data.get("command", "").strip()
                    timeout = data.get("timeout", config.MAX_COMMAND_TIMEOUT)
                    
                    if not command:
                        await websocket.send(json.dumps({
                            "type": "error",
                            "error": "Empty command",
                        }))
                        continue
                    
                    logger.info(f"[{client_id}] Executing: {command}")
                    
                    # Stream output
                    async for output in execute_command(command, timeout):
                        await websocket.send(json.dumps(output))
                
                # ========== COMMAND: health_check ==========
                elif command_type == "health_check":
                    await websocket.send(json.dumps({
                        "type": "health_check",
                        "status": "healthy",
                        "device_info": get_device_info(),
                        "system_stats": get_system_stats(),
                        "timestamp": datetime.now().isoformat(),
                    }))
                
                # ========== COMMAND: get_stats ==========
                elif command_type == "get_stats":
                    await websocket.send(json.dumps({
                        "type": "system_stats",
                        "data": get_system_stats(),
                        "timestamp": datetime.now().isoformat(),
                    }))
                
                # ========== COMMAND: get_device_info ==========
                elif command_type == "get_device_info":
                    await websocket.send(json.dumps({
                        "type": "device_info",
                        "data": get_device_info(),
                        "timestamp": datetime.now().isoformat(),
                    }))
                
                # ========== UNKNOWN COMMAND ==========
                else:
                    await websocket.send(json.dumps({
                        "type": "error",
                        "error": f"Unknown command type: {command_type}",
                    }))
                
            except json.JSONDecodeError:
                await websocket.send(json.dumps({
                    "type": "error",
                    "error": "Invalid JSON format",
                }))
            except Exception as e:
                logger.error(f"Error processing message: {e}")
                await websocket.send(json.dumps({
                    "type": "error",
                    "error": str(e),
                }))
    
    except websockets.exceptions.ConnectionClosed:
        logger.info(f"✗ Client disconnected: {client_id}")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
    finally:
        connected_clients.discard(websocket)
        logger.info(f"Connection cleanup: {client_id} (Total: {len(connected_clients)})")

# ============================================================
# HEALTH CHECK HTTP SERVER (Port 8001)
# ============================================================

class HealthCheckHandler(BaseHTTPRequestHandler):
    """HTTP handler for health checks"""
    
    def do_GET(self):
        """Handle GET requests"""
        if self.path == "/health":
            self.send_response(200)
            self.send_header("Content-type", "application/json")
            self.end_headers()
            
            response = {
                "status": "healthy",
                "timestamp": datetime.now().isoformat(),
                "connected_clients": len(connected_clients),
                "device_info": get_device_info(),
                "system_stats": get_system_stats(),
            }
            
            self.wfile.write(json.dumps(response).encode())
        else:
            self.send_response(404)
            self.end_headers()
    
    def log_message(self, format, *args):
        """Suppress default HTTP logging"""
        logger.debug(format % args)

def start_health_check_server():
    """Start HTTP health check server on port 8001"""
    server = HTTPServer(
        (config.AGENT_HOST, config.HEALTH_CHECK_PORT),
        HealthCheckHandler
    )
    logger.info(f"✓ Health check server started on {config.AGENT_HOST}:{config.HEALTH_CHECK_PORT}")
    
    server_thread = Thread(target=server.serve_forever, daemon=True)
    server_thread.start()
    
    return server

# ============================================================
# MAIN WEBSOCKET SERVER
# ============================================================

async def main():
    """Start the main WebSocket server"""
    
    logger.info("=" * 60)
    logger.info("IoT Remote Execution Agent - Starting")
    logger.info("=" * 60)
    logger.info(f"Agent: {config.AGENT_NAME}")
    logger.info(f"Version: {config.AGENT_VERSION}")
    logger.info(f"ZeroTier IP: 10.241.254.162")
    logger.info(f"WebSocket Server: {config.AGENT_HOST}:{config.AGENT_PORT}")
    logger.info(f"Health Check Server: {config.AGENT_HOST}:{config.HEALTH_CHECK_PORT}")
    logger.info("=" * 60)
    
    # Start health check server
    start_health_check_server()
    
    # Start WebSocket server
    async with websockets.serve(handle_client, config.AGENT_HOST, config.AGENT_PORT):
        logger.info(f"✓ WebSocket server listening on ws://{config.AGENT_HOST}:{config.AGENT_PORT}")
        logger.info("Waiting for connections...")
        
        try:
            await asyncio.Future()  # Run forever
        except KeyboardInterrupt:
            logger.info("Shutting down...")

# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Agent stopped by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)