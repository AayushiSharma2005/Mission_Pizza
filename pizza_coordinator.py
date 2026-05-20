import json
from typing import Dict, Any
from pizza_ordering_agent import PizzaOrderingAgent
from pizza_scheduling_agent import SchedulingCoordinationAgent
from datetime import datetime

class AgentCoordinator:
    """Orchestrates communication between pizza ordering and scheduling agents"""
    
    def __init__(self):
        self.ordering_agent = PizzaOrderingAgent()
        self.scheduling_agent = SchedulingCoordinationAgent()
        self.workflow_history = []
        self.current_order = None
    
    def log_event(self, event_type: str, data: Any):
        """Log workflow events"""
        event = {
            "timestamp": datetime.now().isoformat(),
            "type": event_type,
            "data": data
        }
        self.workflow_history.append(event)
        print(f"\n[EVENT LOG] {event_type}: {json.dumps(data, indent=2)}")
    
    def process_end_to_end_workflow(self, user_request: str) -> Dict[str, Any]:
        """
        Process a complete pizza ordering workflow:
        1. User makes natural language request
        2. Ordering agent processes and places order
        3. Scheduling agent coordinates delivery
        4. System provides final confirmation
        """
        print("\n" + "="*70)
        print("STARTING END-TO-END PIZZA ORDERING WORKFLOW")
        print("="*70)
        
        self.log_event("workflow_start", {"user_request": user_request})
        
        # Phase 1: Order Processing
        print("\n" + "-"*70)
        print("PHASE 1: PIZZA ORDERING (Ordering Agent)")
        print("-"*70)
        
        ordering_response = self.ordering_agent.process_order(user_request)
        self.current_order = self.ordering_agent.current_order
        
        if not self.current_order:
            self.log_event("ordering_failed", {"error": "No order was placed"})
            return {
                "success": False,
                "error": "Failed to place order"
            }
        
        self.log_event("order_placed", {
            "order_id": self.current_order.get("order_id"),
            "pizza_name": self.current_order.get("pizza_name"),
            "size": self.current_order.get("size"),
            "total_price": self.current_order.get("total_price"),
            "estimated_time": self.current_order.get("estimated_time")
        })
        
        # Phase 2: Delivery Coordination
        print("\n" + "-"*70)
        print("PHASE 2: DELIVERY COORDINATION (Scheduling Agent)")
        print("-"*70)
        
        scheduling_response = self.scheduling_agent.coordinate_delivery(self.current_order)
        
        self.log_event("delivery_scheduled", {
            "order_id": self.current_order.get("order_id"),
            "response": scheduling_response
        })
        
        # Phase 3: Workflow Summary
        print("\n" + "-"*70)
        print("WORKFLOW SUMMARY")
        print("-"*70)
        
        result = {
            "success": True,
            "workflow_completed": True,
            "order_details": {
                "order_id": self.current_order.get("order_id"),
                "pizza_name": self.current_order.get("pizza_name"),
                "size": self.current_order.get("size"),
                "quantity": self.current_order.get("quantity"),
                "total_price": self.current_order.get("total_price"),
                "delivery_address": self.current_order.get("delivery_address"),
                "estimated_preparation_time": self.current_order.get("estimated_time"),
                "estimated_delivery": self.current_order.get("estimated_delivery"),
                "status": self.current_order.get("status")
            },
            "workflow_history_length": len(self.workflow_history),
            "phases_completed": ["order_placement", "delivery_coordination"]
        }
        
        self.log_event("workflow_complete", result)
        return result
    
    def get_workflow_history(self) -> list:
        """Return the full workflow history"""
        return self.workflow_history
    
    def print_workflow_summary(self):
        """Print a detailed workflow summary"""
        print("\n" + "="*70)
        print("COMPLETE WORKFLOW HISTORY")
        print("="*70)
        
        for i, event in enumerate(self.workflow_history, 1):
            print(f"\n{i}. {event['type'].upper()} [{event['timestamp']}]")
            if isinstance(event['data'], dict):
                for key, value in event['data'].items():
                    if isinstance(value, (dict, list)):
                        print(f"   {key}: {json.dumps(value, indent=6)}")
                    else:
                        print(f"   {key}: {value}")
            else:
                print(f"   {event['data']}")
    
    def export_workflow_report(self, output_file: str = "workflow_report.json"):
        """Export workflow history to JSON file"""
        report = {
            "workflow_started": self.workflow_history[0]['timestamp'] if self.workflow_history else None,
            "workflow_completed": self.workflow_history[-1]['timestamp'] if self.workflow_history else None,
            "total_events": len(self.workflow_history),
            "order_details": {
                "order_id": self.current_order.get("order_id") if self.current_order else None,
                "pizza_name": self.current_order.get("pizza_name") if self.current_order else None,
                "total_price": self.current_order.get("total_price") if self.current_order else None
            },
            "events": self.workflow_history
        }
        
        with open(output_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"\nWorkflow report exported to {output_file}")
        return report

def main():
    """Main demonstration of end-to-end workflow"""
    coordinator = AgentCoordinator()
    
    # Example user requests
    user_requests = [
        "I'd like to order a large Margherita pizza for delivery to 123 Main Street",
        "Can I get 2 medium pepperoni pizzas delivered to 456 Oak Avenue?"
    ]
    
    for user_request in user_requests:
        result = coordinator.process_end_to_end_workflow(user_request)
        print("\n" + "="*70)
        print("FINAL RESULT:")
        print(json.dumps(result, indent=2))
        print("="*70)
        
        # Print summary
        coordinator.print_workflow_summary()
        
        # Export report
        coordinator.export_workflow_report()
        
        print("\n" + "="*70)
        break  # Process only first request for demo

if __name__ == "__main__":
    main()