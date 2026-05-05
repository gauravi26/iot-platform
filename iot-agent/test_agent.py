"""
Test script for IoT Remote Execution Agent
Run on laptop to test connection to Pi
"""

import asyncio
import websockets
import json
import sys

PI_IP = "10.241.254.162"
PI_PORT = 8000

async def test_websocket():
    """Test WebSocket connection"""
    
    uri = f"ws://{PI_IP}:{PI_PORT}"
    
    print("=" * 60)
    print("  IoT Agent Test Script")
    print("=" * 60)
    print(f"Testing: {uri}\n")
    
    try:
        async with websockets.connect(uri) as websocket:
            print("✓ Connected\n")
            
            # Test 1: Welcome
            print("Test 1: Welcome message...")
            welcome = await asyncio.wait_for(websocket.recv(), timeout=5)
            welcome_data = json.loads(welcome)
            print(f"  Device: {welcome_data['device_info']['hostname']}")
            print(f"  CPU: {welcome_data['system_stats']['cpu_percent']}%\n")
            
            # Test 2: Health Check
            print("Test 2: Health check...")
            await websocket.send(json.dumps({"type": "health_check"}))
            health = await asyncio.wait_for(websocket.recv(), timeout=5)
            print(f"  Status: {json.loads(health)['status']}\n")
            
            # Test 3: Execute Command
            print("Test 3: Execute command...")
            await websocket.send(json.dumps({
                "type": "execute",
                "command": "echo 'Hello from Pi!'",
                "timeout": 10
            }))
            
            while True:
                try:
                    response = await asyncio.wait_for(websocket.recv(), timeout=5)
                    data = json.loads(response)
                    
                    if data['type'] == 'stdout':
                        print(f"  Output: {data['data']}", end='')
                    elif data['type'] == 'execution_end':
                        print(f"  Exit Code: {data['exit_code']}")
                        break
                except asyncio.TimeoutError:
                    break
            
            print("\n" + "=" * 60)
            print("  ✅ All tests passed!")
            print("=" * 60)
            
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(test_websocket())