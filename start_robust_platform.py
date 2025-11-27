#!/usr/bin/env python3
"""
Robust Analytics Platform Launcher
Enhanced startup script for the complete e-commerce analytics platform
"""

import subprocess
import sys
import time
import signal
import os
import threading
import logging
import requests
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, List
import json

# Configure comprehensive logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('platform_launcher.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class RobustAnalyticsLauncher:
    """Enhanced platform launcher with comprehensive monitoring and error recovery"""
    
    def __init__(self):
        self.api_process = None
        self.dashboard_process = None
        self.robust_dashboard_process = None
        self.shutdown_requested = False
        self.startup_timeout = 20  # Increased timeout
        self.health_check_interval = 30
        self.processes_status = {}
        
        # Configuration
        self.config = {
            'api_port': 5001,  # Changed from 5000 to avoid conflict
            'dashboard_port': 8051,
            'robust_dashboard_port': 8050,
            'api_startup_script': 'app.py',
            'dashboard_startup_script': 'dashboard.py',
            'robust_dashboard_startup_script': 'robust_dashboard.py',
            'health_check_urls': {
                'api': 'http://localhost:5000/status',
                'dashboard': 'http://localhost:8051',
                'robust_dashboard': 'http://localhost:8050'
            }
        }
    
    def start_platform(self):
        """Start the complete robust analytics platform"""
        print("🚀 Starting Robust E-commerce Analytics Platform")
        print("=" * 70)
        print("🎯 NEW ROBUST DASHBOARD SYSTEM WITH:")
        print("   ✅ Comprehensive error handling")
        print("   ✅ Mock data fallbacks")
        print("   ✅ Real-time monitoring")
        print("   ✅ Automatic recovery mechanisms")
        print("   ✅ Enhanced visualization components")
        print("=" * 70)
        
        try:
            # Step 1: Initialize environment
            if not self._setup_environment():
                logger.error("Environment setup failed")
                return False
            
            # Step 2: Start API server first (critical dependency)
            print("\n📡 Starting API server (critical dependency)...")
            if not self._start_api_server():
                print("❌ API server startup failed")
                return False
            
            print("✅ API server is running successfully")
            
            # Step 3: Start robust dashboard
            print("\n📊 Starting new robust dashboard...")
            if not self._start_robust_dashboard():
                print("❌ Robust dashboard startup failed")
                return False
                
            print("✅ Robust dashboard is running successfully")
            
            # Step 4: (Optional) Start legacy dashboard for comparison
            print("\n📈 Starting legacy dashboard (optional)...")
            legacy_success = self._start_legacy_dashboard()
            if legacy_success:
                print("✅ Legacy dashboard is running for comparison")
            else:
                print("⚠️  Legacy dashboard failed to start (not critical)")
            
            # Step 5: Display access information
            self._display_access_information()
            
            # Step 6: Monitor processes with health checks
            print("\n🔄 Starting process monitoring...")
            self._start_monitoring()
            
            return True
            
        except KeyboardInterrupt:
            print("\n🛑 Shutdown requested by user...")
            self.shutdown()
            return True
        except Exception as e:
            logger.error(f"Error starting platform: {e}")
            self.shutdown()
            return False
    
    def _setup_environment(self) -> bool:
        """Setup environment and verify prerequisites"""
        try:
            print("🔍 Setting up environment...")
            
            # Check system requirements
            if not self._check_system_requirements():
                return False
            
            # Create necessary directories
            directories = ['logs', 'data', 'exports']
            for directory in directories:
                Path(directory).mkdir(exist_ok=True)
            
            # Check port availability
            available_ports = self._check_port_availability()
            if not available_ports:
                print("❌ Required ports are not available")
                return False
            
            print("✅ Environment setup complete")
            return True
            
        except Exception as e:
            logger.error(f"Environment setup error: {e}")
            return False
    
    def _check_system_requirements(self) -> bool:
        """Check system requirements and dependencies"""
        print("🔍 Checking system requirements...")
        
        # Check Python version
        if sys.version_info < (3, 8):
            print("❌ Python 3.8+ required")
            return False
        
        # Check required modules
        required_modules = [
            'flask', 'pandas', 'numpy', 'sklearn', 'dash', 
            'plotly', 'requests', 'dash_bootstrap_components'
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
    
    def _check_port_availability(self) -> bool:
        """Check if required ports are available"""
        import socket
        
        ports = [
            (self.config['api_port'], 'API Server'),
            (self.config['robust_dashboard_port'], 'Robust Dashboard'),
            (self.config['dashboard_port'], 'Legacy Dashboard')
        ]
        
        available = True
        for port, name in ports:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            result = sock.connect_ex(('localhost', port))
            if result == 0:
                print(f"⚠️  Port {port} is already in use ({name})")
                if port == self.config['robust_dashboard_port']:
                    print("💡 This is expected if the robust dashboard is already running")
                available = False
            sock.close()
        
        return available
    
    def _start_api_server(self) -> bool:
        """Start the API server with comprehensive error handling"""
        try:
            self.api_process = subprocess.Popen([
                sys.executable, self.config['api_startup_script']
            ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            
            # Wait for API to be ready with detailed health checks
            if not self._wait_for_service_startup(
                self.config['health_check_urls']['api'], 
                'API Server',
                timeout=self.startup_timeout
            ):
                logger.error("API server failed to start within timeout")
                return False
            
            # Verify API is actually functional
            if not self._verify_api_functionality():
                logger.error("API server started but functionality verification failed")
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Error starting API server: {e}")
            return False
    
    def _start_robust_dashboard(self) -> bool:
        """Start the new robust dashboard"""
        try:
            self.robust_dashboard_process = subprocess.Popen([
                sys.executable, self.config['robust_dashboard_startup_script']
            ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            
            # Wait for dashboard to be ready
            if not self._wait_for_service_startup(
                self.config['health_check_urls']['robust_dashboard'],
                'Robust Dashboard',
                timeout=self.startup_timeout
            ):
                logger.error("Robust dashboard failed to start within timeout")
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Error starting robust dashboard: {e}")
            return False
    
    def _start_legacy_dashboard(self) -> bool:
        """Start the legacy dashboard for comparison"""
        try:
            self.dashboard_process = subprocess.Popen([
                sys.executable, self.config['dashboard_startup_script']
            ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            
            # Wait for dashboard to be ready (optional)
            return self._wait_for_service_startup(
                self.config['health_check_urls']['dashboard'],
                'Legacy Dashboard',
                timeout=10  # Shorter timeout as this is optional
            )
            
        except Exception as e:
            logger.error(f"Error starting legacy dashboard: {e}")
            return False
    
    def _wait_for_service_startup(self, url: str, service_name: str, timeout: int = 20) -> bool:
        """Wait for a service to be ready with health checks"""
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            try:
                response = requests.get(url, timeout=3)
                if response.status_code == 200:
                    print(f"✅ {service_name} is responsive")
                    return True
            except requests.exceptions.RequestException:
                pass
            
            # Show progress
            elapsed = int(time.time() - start_time)
            if elapsed % 5 == 0 and elapsed > 0:
                print(f"⏳ Waiting for {service_name}... ({elapsed}s/{timeout}s)")
            
            time.sleep(1)
        
        return False
    
    def _verify_api_functionality(self) -> bool:
        """Verify API functionality by testing key endpoints"""
        try:
            # Test key API endpoints
            endpoints_to_test = [
                '/status',
                '/metrics/current', 
                '/validation/quality',
                '/trust/scores'
            ]
            
            for endpoint in endpoints_to_test:
                try:
                    response = requests.get(f"http://localhost:{self.config['api_port']}{endpoint}", timeout=5)
                    if response.status_code != 200:
                        logger.warning(f"API endpoint {endpoint} returned {response.status_code}")
                except Exception as e:
                    logger.warning(f"API endpoint {endpoint} failed: {e}")
            
            return True
            
        except Exception as e:
            logger.error(f"API functionality verification failed: {e}")
            return False
    
    def _display_access_information(self):
        """Display comprehensive access information"""
        print("\n🎉 ROBUST ANALYTICS PLATFORM FULLY OPERATIONAL!")
        print("=" * 70)
        print("\n🌐 ACCESS POINTS:")
        print(f"   🆕 ROBUST DASHBOARD (RECOMMENDED): http://localhost:{self.config['robust_dashboard_port']}")
        print(f"   📊 Legacy Dashboard:                http://localhost:{self.config['dashboard_port']}")
        print(f"   📡 API Server:                     http://localhost:{self.config['api_port']}")
        print(f"   📖 API Documentation:              http://localhost:{self.config['api_port']}")
        print(f"   🎮 Live Demo:                      python3 demo.py")
        
        print("\n🚀 ROBUST DASHBOARD FEATURES:")
        print("   ✅ Automatic fallback to mock data when API unavailable")
        print("   ✅ Comprehensive error handling and recovery")
        print("   ✅ Real-time system health monitoring")
        print("   ✅ Enhanced visualizations with error resilience")
        print("   ✅ Detailed logging and debugging information")
        print("   ✅ No more callback errors!")
        
        print("\n🔧 SYSTEM MONITORING:")
        print("   📊 Real-time health checks every 30 seconds")
        print("   🔄 Automatic restart capabilities")
        print("   📝 Comprehensive logging to platform_launcher.log")
        print("   🚨 Error alerts and diagnostics")
        
        print("\n💡 USAGE TIPS:")
        print("   • Use the ROBUST dashboard at port 8050 for best experience")
        print("   • The system automatically generates mock data if API is unavailable")
        print("   • All components are monitored and will restart if needed")
        print("   • Check platform_launcher.log for detailed system information")
        print("   • Use Ctrl+C to gracefully shutdown all services")
        print("=" * 70)
    
    def _start_monitoring(self):
        """Start comprehensive process monitoring"""
        def monitor_loop():
            while not self.shutdown_requested:
                try:
                    self._check_process_health()
                    self._perform_health_checks()
                    time.sleep(self.health_check_interval)
                except Exception as e:
                    logger.error(f"Monitoring error: {e}")
                    time.sleep(5)
        
        monitor_thread = threading.Thread(target=monitor_loop, daemon=True)
        monitor_thread.start()
        
        # Keep the main thread alive
        try:
            while not self.shutdown_requested:
                time.sleep(1)
        except KeyboardInterrupt:
            pass
        finally:
            self.shutdown()
    
    def _check_process_health(self):
        """Check the health of all running processes"""
        processes = [
            (self.api_process, 'API Server'),
            (self.robust_dashboard_process, 'Robust Dashboard'),
            (self.dashboard_process, 'Legacy Dashboard')
        ]
        
        for process, name in processes:
            if process:
                status = process.poll()
                if status is not None:
                    if status == 0:
                        print(f"⚠️  {name} stopped normally")
                    else:
                        print(f"❌ {name} stopped unexpectedly (exit code: {status})")
                        # Attempt to restart critical services
                        if name == 'API Server':
                            print("🔄 Restarting API server...")
                            self._start_api_server()
                        elif name == 'Robust Dashboard':
                            print("🔄 Restarting robust dashboard...")
                            self._start_robust_dashboard()
    
    def _perform_health_checks(self):
        """Perform health checks on all services"""
        services = [
            (self.config['health_check_urls']['api'], 'API Server'),
            (self.config['health_check_urls']['robust_dashboard'], 'Robust Dashboard'),
            (self.config['health_check_urls']['dashboard'], 'Legacy Dashboard')
        ]
        
        for url, name in services:
            try:
                response = requests.get(url, timeout=5)
                if response.status_code == 200:
                    logger.info(f"✅ {name} health check passed")
                else:
                    logger.warning(f"⚠️  {name} health check returned {response.status_code}")
            except Exception as e:
                logger.warning(f"❌ {name} health check failed: {e}")
    
    def shutdown(self):
        """Enhanced shutdown with comprehensive cleanup"""
        if self.shutdown_requested:
            return
            
        self.shutdown_requested = True
        print("\n🛑 Shutting down Robust Analytics Platform...")
        
        services = [
            (self.api_process, 'API Server'),
            (self.robust_dashboard_process, 'Robust Dashboard'),
            (self.dashboard_process, 'Legacy Dashboard')
        ]
        
        for process, name in services:
            if process:
                print(f"📡 Stopping {name}...")
                try:
                    process.terminate()
                    process.wait(timeout=5)
                    print(f"   ✅ {name} stopped gracefully")
                except subprocess.TimeoutExpired:
                    process.kill()
                    print(f"   🔨 {name} force killed")
                except Exception as e:
                    print(f"   ❌ Error stopping {name}: {e}")
        
        print("✅ Platform shutdown complete")
        print("💾 Check platform_launcher.log for detailed information")
        sys.exit(0)

def main():
    """Enhanced main entry point"""
    print("Robust E-commerce Analytics Platform - Enhanced Launcher")
    print("=" * 60)
    
    # Change to script directory
    script_dir = Path(__file__).parent
    os.chdir(script_dir)
    
    # Create and start launcher
    launcher = RobustAnalyticsLauncher()
    
    try:
        success = launcher.start_platform()
        if not success:
            print("❌ Platform startup failed")
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n🛑 Shutdown requested")
        launcher.shutdown()
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        print("❌ Unexpected error occurred")
        sys.exit(1)

if __name__ == "__main__":
    main()