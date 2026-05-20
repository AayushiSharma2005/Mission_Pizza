#!/usr/bin/env python3
"""
Mission Pizza - AI-Ready Pizza Ordering System
Complete end-to-end implementation
"""

import subprocess
import time
import sys
import signal
import os
import json
import requests
from datetime import datetime

class PizzaSystemOrchestrator:
    """Main orchestrator for the entire pizza system"""
    
    def __init__(self):
        self.backend_process = None
        self.backend_ready = False
        self.backend_url = "http://localhost:8000"
        self.system_start_time = None
    
    def start_backend(self):
        """Start the Flask backend server"""
        print("\n" + "="*70)
        print("STARTING PIZZA BACKEND SERVER")
        print("="*70)
        
        try:
            # Start backend in subprocess
            self.backend_process = subprocess.Popen(
                [sys.executable, "pizza_backend.py"],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            print("Backend process started (PID: {})".format(self.backend_process.pid))
            
            # Wait for backend to be ready
            max_attempts = 30
            attempt = 0
            
            while attempt < max_attempts:
                try:
                    response = requests.get(f"{self.backend_url}/health", timeout=2)
                    if response.status_code == 200:
                        print("[OK] Backend is healthy and ready")
                        self.backend_ready = True
                        return True
                except requests.exceptions.RequestException:
                    pass
                
                time.sleep(0.5)
                attempt += 1
                print(f"  Waiting for backend... ({attempt}/{max_attempts})")
            
            print("[ERROR] Backend failed to become ready")
            return False
            
        except Exception as e:
            print(f"[ERROR] Failed to start backend: {str(e)}")
            return False
    
    def generate_mcp_server(self):
        """Generate MCP server from OpenAPI spec"""
        print("\n" + "="*70)
        print("GENERATING MCP SERVER FROM OPENAPI SPEC")
        print("="*70)
        
        try:
            from openapi_to_mcp import convert_openapi_to_mcp
            
            tools = convert_openapi_to_mcp('pizza_openapi.json', 'pizza_mcp_server.py')
            
            print(f"\n[OK] MCP Server generated successfully")
            print(f"  Total tools generated: {len(tools)}")
            
            for tool in tools:
                print(f"    - {tool['name']}: {tool['description']}")
            
            return True
            
        except Exception as e:
            print(f"[ERROR] Failed to generate MCP server: {str(e)}")
            return False
    
    def run_end_to_end_workflow(self, user_request: str):
        """Run the complete end-to-end workflow"""
        print("\n" + "="*70)
        print("RUNNING END-TO-END WORKFLOW")
        print("="*70)
        
        try:
            from pizza_coordinator import AgentCoordinator
            
            coordinator = AgentCoordinator()
            result = coordinator.process_end_to_end_workflow(user_request)
            
            # Print results
            print("\n" + "="*70)
            print("WORKFLOW RESULTS")
            print("="*70)
            print(json.dumps(result, indent=2))
            
            # Print workflow summary
            coordinator.print_workflow_summary()
            
            # Export report
            coordinator.export_workflow_report()
            
            return True
            
        except Exception as e:
            print(f"[ERROR] Workflow execution failed: {str(e)}")
            import traceback
            traceback.print_exc()
            return False
    
    def cleanup(self):
        """Clean up resources"""
        print("\n" + "="*70)
        print("CLEANING UP")
        print("="*70)
        
        if self.backend_process:
            try:
                self.backend_process.terminate()
                self.backend_process.wait(timeout=5)
                print("[OK] Backend server stopped")
            except subprocess.TimeoutExpired:
                self.backend_process.kill()
                print("[OK] Backend server killed")
        
        print("System shutdown complete")
    
    def run_system(self):
        """Run the complete system"""
        self.system_start_time = datetime.now()
        
        print("\n" + "="*70)
        print("MISSION PIZZA - AI-READY PIZZA ORDERING SYSTEM")
        print("="*70)
        print(f"Started at: {self.system_start_time.isoformat()}")
        
        try:
            # Step 1: Start backend
            if not self.start_backend():
                print("\n[ERROR] Failed to start backend server")
                return False
            
            # Step 2: Generate MCP server
            if not self.generate_mcp_server():
                print("\n[ERROR] Failed to generate MCP server")
                return False
            
            # Step 3: Run workflows
            test_requests = [
                "I'd like to order a large Margherita pizza for delivery to 123 Main Street",
            ]
            
            for user_request in test_requests:
                print(f"\n{'='*70}")
                print(f"Processing Request: {user_request}")
                print(f"{'='*70}")
                
                if not self.run_end_to_end_workflow(user_request):
                    print("\n[ERROR] Workflow execution failed")
                    return False
                
                # Add delay between workflows
                time.sleep(2)
            
            # Step 4: Success
            print("\n" + "="*70)
            print("SYSTEM EXECUTION COMPLETED SUCCESSFULLY")
            print("="*70)
            
            end_time = datetime.now()
            duration = (end_time - self.system_start_time).total_seconds()
            
            print(f"Ended at: {end_time.isoformat()}")
            print(f"Total duration: {duration:.2f} seconds")
            
            return True
            
        except KeyboardInterrupt:
            print("\n\n[ERROR] System interrupted by user")
            return False
        except Exception as e:
            print(f"\n[ERROR] Unexpected error: {str(e)}")
            import traceback
            traceback.print_exc()
            return False
        finally:
            self.cleanup()

def signal_handler(sig, frame):
    """Handle Ctrl+C gracefully"""
    print("\n\nReceived interrupt signal...")
    sys.exit(0)

def main():
    """Main entry point"""
    signal.signal(signal.SIGINT, signal_handler)
    
    orchestrator = PizzaSystemOrchestrator()
    success = orchestrator.run_system()
    
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()