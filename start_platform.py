#!/usr/bin/env python3
"""
Main startup script for E-commerce Analytics Platform
Starts both the API server and web dashboard
"""

import subprocess
import sys
import time
import signal
import os
import threading
from pathlib import Path

class AnalyticsPlatformLauncher:
    """Manages the complete analytics platform startup"""
    
    def __init__(self):
        self.api_process = None
        self.dashboard_process = None
        self.shutdown_requested = False
        
    def start_platform(self):
        """Start the complete analytics platform"""
        print("🚀 Starting E-commerce Analytics Platform")
        print("=" * 50)
        
        try:
            # Start API server in background
            print("📡 Starting API server...")
            self.api_process = subprocess.Popen([
                sys.executable, "app.py"
            ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            
            # Wait for API to start
            time.sleep(3)
            
            # Start dashboard in background  
            print("📊 Starting dashboard...")
            self.dashboard_process = subprocess.Popen([
                sys.executable, "dashboard.py"
            ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            
            print("✅ Analytics Platform Started Successfully!")
            print("\n🌐 Access Points:")
            print(f"   • API Server:     http://localhost:5000")
            print(f"   • Dashboard:      http://localhost:8050")
            print(f"   • API Docs:       http://localhost:5000")
            print("\n📋 Key Features:")
            print("   • Real-time KPI monitoring")
            print("   • Data quality validation")
            print("   • KPI trustworthiness scoring")
            print("   • Anomaly detection")
            print("   • Comprehensive audit logging")
            print("\n💡 Use Ctrl+C to stop the platform")
            print("=" * 50)
            
            # Monitor processes
            self.monitor_processes()
            
        except KeyboardInterrupt:
            self.shutdown()
        except Exception as e:
            print(f"❌ Error starting platform: {e}")
            self.shutdown()
    
    def monitor_processes(self):
        """Monitor running processes"""
        try:
            while not self.shutdown_requested:
                # Check if processes are still running
                if self.api_process and self.api_process.poll() is not None:
                    print("⚠️  API server stopped unexpectedly")
                    break
                    
                if self.dashboard_process and self.dashboard_process.poll() is not None:
                    print("⚠️  Dashboard stopped unexpectedly")
                    break
                
                time.sleep(1)
                
        except KeyboardInterrupt:
            pass
        finally:
            self.shutdown()
    
    def shutdown(self):
        """Shutdown all platform components"""
        if self.shutdown_requested:
            return
            
        self.shutdown_requested = True
        print("\n🛑 Shutting down Analytics Platform...")
        
        # Stop API server
        if self.api_process:
            print("📡 Stopping API server...")
            self.api_process.terminate()
            try:
                self.api_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.api_process.kill()
        
        # Stop dashboard
        if self.dashboard_process:
            print("📊 Stopping dashboard...")
            self.dashboard_process.terminate()
            try:
                self.dashboard_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.dashboard_process.kill()
        
        print("✅ Platform shutdown complete")
        sys.exit(0)

def check_dependencies():
    """Check if required dependencies are installed"""
    print("🔍 Checking dependencies...")
    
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
        print("Please install missing dependencies:")
        print(f"pip install {' '.join(missing_modules)}")
        return False
    
    print("✅ All dependencies available")
    return True

def create_directories():
    """Create necessary directories"""
    print("📁 Creating directories...")
    
    directories = ['logs', 'data', 'exports']
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"   • {directory}/")
    
    print("✅ Directories created")

def main():
    """Main entry point"""
    print("E-commerce Analytics Platform Launcher")
    print("=====================================")
    
    # Change to script directory
    script_dir = Path(__file__).parent
    os.chdir(script_dir)
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Create directories
    create_directories()
    
    # Start platform
    launcher = AnalyticsPlatformLauncher()
    launcher.start_platform()

if __name__ == "__main__":
    main()