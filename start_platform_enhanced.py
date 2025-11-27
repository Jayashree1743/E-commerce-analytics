#!/usr/bin/env python3
"""
Enhanced E-commerce Analytics Platform Startup Script
Fixed version with better error handling and stability
"""

import subprocess
import sys
import time
import signal
import os
import threading
from pathlib import Path

class EnhancedAnalyticsLauncher:
    """Enhanced platform launcher with better error handling"""
    
    def __init__(self):
        self.api_process = None
        self.dashboard_process = None
        self.shutdown_requested = False
        self.startup_timeout = 15  # seconds
        
    def start_platform(self):
        """Start the complete analytics platform"""
        print("🚀 Starting E-commerce Analytics Platform (Enhanced Version)")
        print("=" * 60)
        
        try:
            # Start API server first
            print("📡 Starting API server on port 5000...")
            self.api_process = subprocess.Popen([
                sys.executable, "app.py"
            ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            
            # Wait for API to be ready
            if not self._wait_for_api_startup():
                print("❌ API server failed to start within timeout")
                return False
            
            print("✅ API server is running successfully")
            
            # Start dashboard
            print("📊 Starting dashboard on port 8050...")
            self.dashboard_process = subprocess.Popen([
                sys.executable, "dashboard.py"
            ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            
            # Wait for dashboard to be ready
            if not self._wait_for_dashboard_startup():
                print("❌ Dashboard failed to start within timeout")
                return False
                
            print("✅ Dashboard is running successfully")
            
            print("\n🎉 ANALYTICS PLATFORM FULLY OPERATIONAL!")
            print("=" * 60)
            print("\n🌐 ACCESS POINTS:")
            print(f"   • API Server:     http://localhost:5000")
            print(f"   • Dashboard:      http://localhost:8050")
            print(f"   • API Docs:       http://localhost:5000")
            print(f"   • Live Demo:      python3 demo.py")
            print("\n📋 PLATFORM FEATURES:")
            print("   ✅ Real-time KPI monitoring")
            print("   ✅ Automated data quality validation")
            print("   ✅ KPI trustworthiness scoring (0-100%)")
            print("   ✅ Multi-method anomaly detection")
            print("   ✅ Comprehensive audit logging")
            print("   ✅ Live dashboard with charts")
            print("\n💡 USAGE TIPS:")
            print("   • Dashboard updates every 5 seconds")
            print("   • Check API status at /status endpoint")
            print("   • Run 'python3 demo.py' for feature demo")
            print("   • Use Ctrl+C to gracefully shutdown")
            print("=" * 60)
            
            # Monitor processes with better error handling
            self.monitor_processes()
            
        except KeyboardInterrupt:
            print("\n🛑 Shutdown requested by user...")
            self.shutdown()
        except Exception as e:
            print(f"❌ Error starting platform: {e}")
            self.shutdown()
    
    def _wait_for_api_startup(self):
        """Wait for API server to start"""
        import requests
        start_time = time.time()
        
        while time.time() - start_time < self.startup_timeout:
            try:
                response = requests.get("http://localhost:5000/status", timeout=2)
                if response.status_code == 200:
                    return True
            except requests.exceptions.RequestException:
                pass
            time.sleep(1)
        
        return False
    
    def _wait_for_dashboard_startup(self):
        """Wait for dashboard to start"""
        import requests
        start_time = time.time()
        
        while time.time() - start_time < self.startup_timeout:
            try:
                response = requests.get("http://localhost:8050", timeout=2)
                if response.status_code == 200:
                    return True
            except requests.exceptions.RequestException:
                pass
            time.sleep(1)
        
        return False
    
    def monitor_processes(self):
        """Enhanced process monitoring"""
        try:
            while not self.shutdown_requested:
                # Check API process
                if self.api_process:
                    api_status = self.api_process.poll()
                    if api_status is not None:
                        if api_status == 0:
                            print("⚠️  API server stopped normally")
                        else:
                            print("❌ API server stopped unexpectedly with error")
                            # Try to restart API
                            print("🔄 Attempting to restart API server...")
                            self._restart_api()
                
                # Check dashboard process
                if self.dashboard_process:
                    dashboard_status = self.dashboard_process.poll()
                    if dashboard_status is not None:
                        if dashboard_status == 0:
                            print("⚠️  Dashboard stopped normally")
                        else:
                            print("❌ Dashboard stopped unexpectedly with error")
                            # Try to restart dashboard
                            print("🔄 Attempting to restart dashboard...")
                            self._restart_dashboard()
                
                time.sleep(5)  # Check every 5 seconds
                
        except KeyboardInterrupt:
            pass
        finally:
            self.shutdown()
    
    def _restart_api(self):
        """Restart API server"""
        try:
            self.api_process = subprocess.Popen([
                sys.executable, "app.py"
            ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            print("✅ API server restarted successfully")
        except Exception as e:
            print(f"❌ Failed to restart API server: {e}")
    
    def _restart_dashboard(self):
        """Restart dashboard"""
        try:
            self.dashboard_process = subprocess.Popen([
                sys.executable, "dashboard.py"
            ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            print("✅ Dashboard restarted successfully")
        except Exception as e:
            print(f"❌ Failed to restart dashboard: {e}")
    
    def shutdown(self):
        """Enhanced shutdown with cleanup"""
        if self.shutdown_requested:
            return
            
        self.shutdown_requested = True
        print("\n🛑 Shutting down Analytics Platform...")
        
        # Stop API server
        if self.api_process:
            print("📡 Stopping API server...")
            try:
                self.api_process.terminate()
                self.api_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.api_process.kill()
                print("   Force killed API server")
            except Exception as e:
                print(f"   Error stopping API: {e}")
        
        # Stop dashboard
        if self.dashboard_process:
            print("📊 Stopping dashboard...")
            try:
                self.dashboard_process.terminate()
                self.dashboard_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.dashboard_process.kill()
                print("   Force killed dashboard")
            except Exception as e:
                print(f"   Error stopping dashboard: {e}")
        
        print("✅ Platform shutdown complete")
        sys.exit(0)

def check_system_requirements():
    """Check system requirements and dependencies"""
    print("🔍 Checking System Requirements...")
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ required")
        return False
    
    # Check required modules
    required_modules = [
        'flask', 'pandas', 'numpy', 'sklearn', 'dash', 
        'plotly', 'requests', 'sqlite3'
    ]
    
    missing_modules = []
    for module in required_modules:
        try:
            __import__(module)
        except ImportError:
            missing_modules.append(module)
    
    if missing_modules:
        print(f"❌ Missing dependencies: {', '.join(missing_modules)}")
        print("💡 Install with: pip install -r requirements.txt")
        return False
    
    print("✅ All system requirements satisfied")
    return True

def setup_environment():
    """Setup environment and directories"""
    print("📁 Setting up environment...")
    
    # Create necessary directories
    directories = ['logs', 'data', 'exports']
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"   📂 {directory}/")
    
    # Check port availability
    import socket
    ports = [5000, 8050]
    for port in ports:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        result = sock.connect_ex(('localhost', port))
        if result == 0:
            print(f"⚠️  Port {port} is already in use")
            print(f"💡 Please stop the service using port {port} and try again")
            return False
        sock.close()
    
    print("✅ Environment setup complete")
    return True

def main():
    """Enhanced main entry point"""
    print("E-commerce Analytics Platform - Enhanced Launcher")
    print("=" * 50)
    
    # Change to script directory
    script_dir = Path(__file__).parent
    os.chdir(script_dir)
    
    # Setup environment
    if not setup_environment():
        print("❌ Environment setup failed")
        sys.exit(1)
    
    # Check requirements
    if not check_system_requirements():
        print("❌ System requirements not met")
        sys.exit(1)
    
    # Start platform
    launcher = EnhancedAnalyticsLauncher()
    launcher.start_platform()

if __name__ == "__main__":
    main()