#!/usr/bin/env python3
"""
Integrated startup script for AI Website Builder
Starts both backend (Flask) and frontend (Vite) servers
"""

import subprocess
import sys
import os
import time
import signal
import threading
from pathlib import Path

class IntegratedServer:
    def __init__(self):
        self.backend_process = None
        self.frontend_process = None
        self.project_root = Path(__file__).parent
        self.backend_dir = self.project_root / "backend"
        self.frontend_dir = self.project_root / "frontend"
        
    def cleanup_ports(self):
        """Clean up ports 5000 and 5173 if they're in use"""
        print("Checking and cleaning up ports...")
        
        ports = [5000, 5173]
        for port in ports:
            try:
                # Check if port is in use
                result = subprocess.run(
                    f"netstat -ano | findstr :{port}",
                    shell=True,
                    capture_output=True,
                    text=True
                )
                
                if result.returncode == 0 and result.stdout and 'LISTENING' in result.stdout:
                    # Extract PID
                    lines = result.stdout.strip().split('\n')
                    for line in lines:
                        if 'LISTENING' in line:
                            parts = line.split()
                            if len(parts) >= 5:
                                pid = parts[-1]
                                print(f"Killing process {pid} on port {port}...")
                                subprocess.run(f"taskkill /PID {pid} /F", shell=True, capture_output=True)
                                break
                else:
                    print(f"Port {port} is free")
            except Exception as e:
                print(f"Could not check port {port}: {e}")
        
        print("Port cleanup completed!")

    def check_dependencies(self):
        """Check if required dependencies are installed"""
        print("Checking dependencies...")
        
        # Check if backend venv exists
        venv_path = self.backend_dir / "venv"
        if not venv_path.exists():
            print("ERROR: Backend virtual environment not found!")
            print("   Please run: cd backend && python -m venv venv && venv\\Scripts\\activate && pip install -r requirements.txt")
            return False
            
        # Check if frontend node_modules exists
        node_modules_path = self.frontend_dir / "node_modules"
        if not node_modules_path.exists():
            print("ERROR: Frontend dependencies not found!")
            print("   Please run: cd frontend && npm install")
            return False
            
        print("Dependencies check passed!")
        return True
    
    def start_backend(self):
        """Start the Flask backend server"""
        print("Starting Backend Server...")
        
        # Determine the correct Python executable in venv
        if os.name == 'nt':  # Windows
            python_exe = self.backend_dir / "venv" / "Scripts" / "python.exe"
        else:  # Unix/Linux/Mac
            python_exe = self.backend_dir / "venv" / "bin" / "python"
            
        try:
            self.backend_process = subprocess.Popen(
                [str(python_exe), "app.py"],
                cwd=str(self.backend_dir),
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                universal_newlines=True,
                bufsize=1
            )
            
            # Start thread to monitor backend output
            threading.Thread(
                target=self._monitor_process_output,
                args=(self.backend_process, "BACKEND"),
                daemon=True
            ).start()
            
            print("Backend server starting on http://localhost:5000")
            return True
            
        except Exception as e:
            print(f"ERROR: Failed to start backend: {e}")
            return False
    
    def start_frontend(self):
        """Start the Vite frontend server"""
        print("Starting Frontend Server...")
        
        try:
            # Use npm run dev to start Vite
            # On Windows, we need shell=True to find npm
            self.frontend_process = subprocess.Popen(
                "npm run dev",
                cwd=str(self.frontend_dir),
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                universal_newlines=True,
                bufsize=1,
                shell=True
            )
            
            # Start thread to monitor frontend output
            threading.Thread(
                target=self._monitor_process_output,
                args=(self.frontend_process, "FRONTEND"),
                daemon=True
            ).start()
            
            print("Frontend server starting on http://localhost:5173")
            return True
            
        except Exception as e:
            print(f"ERROR: Failed to start frontend: {e}")
            return False
    
    def _monitor_process_output(self, process, name):
        """Monitor and display process output"""
        while process.poll() is None:
            try:
                line = process.stdout.readline()
                if line:
                    line_content = line.strip()
                    
                    # Highlight API calls and important logs
                    if '[LOG] API Request:' in line_content:
                        print(f"\n[{name}] >>> {line_content}")
                    elif '[LOG] API Response:' in line_content:
                        print(f"[{name}] >>> {line_content}")
                    elif '[LOG] Request Data:' in line_content:
                        print(f"[{name}] >>> {line_content}")
                    elif any(keyword in line_content.lower() for keyword in ['[log]', '[warn]', '[error]', 'generating', 'claude', 'gemini']):
                        print(f"[{name}] >>> {line_content}")
                    elif 'POST' in line_content or 'GET' in line_content:
                        print(f"[{name}] >>> {line_content}")
                    else:
                        print(f"[{name}] {line_content}")
            except:
                break
    
    def cleanup(self):
        """Clean up processes on exit"""
        print("\nShutting down servers...")
        
        if self.backend_process:
            try:
                self.backend_process.terminate()
                self.backend_process.wait(timeout=5)
                print("Backend server stopped")
            except:
                self.backend_process.kill()
                print("Backend server force killed")
        
        if self.frontend_process:
            try:
                self.frontend_process.terminate()
                self.frontend_process.wait(timeout=5)
                print("Frontend server stopped")
            except:
                self.frontend_process.kill()
                print("Frontend server force killed")
    
    def run(self):
        """Main run method"""
        print("=" * 60)
        print("AI Website Builder - Integrated Startup")
        print("=" * 60)
        
        # Clean up ports first
        self.cleanup_ports()
        
        # Check dependencies
        if not self.check_dependencies():
            sys.exit(1)
        
        # Setup signal handlers for graceful shutdown
        def signal_handler(signum, frame):
            self.cleanup()
            sys.exit(0)
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
        
        try:
            # Start backend
            if not self.start_backend():
                sys.exit(1)
            
            # Wait a moment for backend to start
            time.sleep(2)
            
            # Start frontend
            if not self.start_frontend():
                self.cleanup()
                sys.exit(1)
            
            print("\n" + "=" * 60)
            print("Both servers are starting up!")
            print("Backend:  http://localhost:5000")
            print("Frontend: http://localhost:5173")
            print("=" * 60)
            print("Press Ctrl+C to stop both servers")
            print("=" * 60)
            print("\n*** API LOGS WILL APPEAR BELOW ***")
            print(">>> = Important API calls and responses")
            print("-" * 40)
            
            # Keep the main process alive
            while True:
                # Check if processes are still running
                if self.backend_process and self.backend_process.poll() is not None:
                    print("ERROR: Backend process died!")
                    break
                    
                if self.frontend_process and self.frontend_process.poll() is not None:
                    print("ERROR: Frontend process died!")
                    break
                    
                time.sleep(1)
                
        except KeyboardInterrupt:
            print("\nReceived shutdown signal...")
        except Exception as e:
            print(f"ERROR: {e}")
        finally:
            self.cleanup()

if __name__ == "__main__":
    server = IntegratedServer()
    server.run()
