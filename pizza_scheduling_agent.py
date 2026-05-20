import anthropic
import json
from datetime import datetime, timedelta
from typing import Optional, Dict, Any

class SchedulingCoordinationAgent:
    """Agent that coordinates pizza delivery scheduling"""
    
    def __init__(self):
        import os
        if "ANTHROPIC_API_KEY" in os.environ:
            self.client = anthropic.Anthropic()
            self.model = "claude-3-5-sonnet-20241022"
        else:
            print("[WARNING] ANTHROPIC_API_KEY environment variable not found. Running in MOCK Mode.")
            from mock_llm import MockAnthropic
            self.client = MockAnthropic()
            self.model = "mock-model"
        self.scheduled_deliveries = {}
        
        # Define tools for scheduling
        self.tools = [
            {
                "name": "check_calendar_availability",
                "description": "Check calendar for available delivery time slots",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "preferred_date": {
                            "type": "string",
                            "description": "Preferred delivery date (YYYY-MM-DD)"
                        },
                        "preferred_time": {
                            "type": "string",
                            "description": "Preferred delivery time (HH:MM)"
                        }
                    },
                    "required": ["preferred_date", "preferred_time"]
                }
            },
            {
                "name": "schedule_delivery",
                "description": "Schedule a pizza delivery on the calendar",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "order_id": {
                            "type": "string",
                            "description": "The order ID"
                        },
                        "delivery_datetime": {
                            "type": "string",
                            "description": "Scheduled delivery datetime (ISO format)"
                        },
                        "delivery_address": {
                            "type": "string",
                            "description": "Delivery address"
                        },
                        "pizza_details": {
                            "type": "string",
                            "description": "Details about the pizza order"
                        }
                    },
                    "required": ["order_id", "delivery_datetime", "delivery_address", "pizza_details"]
                }
            },
            {
                "name": "send_delivery_notification",
                "description": "Send delivery confirmation to customer",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "order_id": {
                            "type": "string",
                            "description": "Order ID"
                        },
                        "delivery_time": {
                            "type": "string",
                            "description": "Confirmed delivery time"
                        },
                        "special_instructions": {
                            "type": "string",
                            "description": "Any special delivery instructions"
                        }
                    },
                    "required": ["order_id", "delivery_time"]
                }
            },
            {
                "name": "get_current_time",
                "description": "Get the current date and time",
                "input_schema": {
                    "type": "object",
                    "properties": {},
                    "required": []
                }
            },
            {
                "name": "suggest_delivery_window",
                "description": "Get AI suggestion for optimal delivery window based on order",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "estimated_prep_time": {
                            "type": "integer",
                            "description": "Estimated prep time in minutes"
                        },
                        "delivery_time": {
                            "type": "integer",
                            "description": "Estimated delivery time in minutes"
                        }
                    },
                    "required": ["estimated_prep_time", "delivery_time"]
                }
            }
        ]
    
    def _check_calendar_availability(self, preferred_date: str, preferred_time: str) -> dict:
        """Check calendar availability (simulated)"""
        try:
            # Parse the preferred date and time
            pref_datetime = datetime.fromisoformat(f"{preferred_date}T{preferred_time}")
            
            # Simulate calendar check - return available slots
            available_slots = [
                pref_datetime.isoformat(),
                (pref_datetime + timedelta(hours=1)).isoformat(),
                (pref_datetime + timedelta(hours=2)).isoformat()
            ]
            
            return {
                "status": "success",
                "preferred_slot": pref_datetime.isoformat(),
                "available_slots": available_slots,
                "message": "Preferred time is available"
            }
        except Exception as e:
            return {"error": f"Failed to check calendar: {str(e)}"}
    
    def _schedule_delivery(self, order_id: str, delivery_datetime: str, delivery_address: str, pizza_details: str) -> dict:
        """Schedule delivery on calendar"""
        try:
            self.scheduled_deliveries[order_id] = {
                "order_id": order_id,
                "delivery_datetime": delivery_datetime,
                "delivery_address": delivery_address,
                "pizza_details": pizza_details,
                "status": "scheduled",
                "scheduled_at": datetime.now().isoformat()
            }
            
            return {
                "status": "success",
                "message": f"Delivery scheduled for {delivery_datetime}",
                "order_id": order_id,
                "confirmation": self.scheduled_deliveries[order_id]
            }
        except Exception as e:
            return {"error": f"Failed to schedule delivery: {str(e)}"}
    
    def _send_delivery_notification(self, order_id: str, delivery_time: str, special_instructions: Optional[str] = None) -> dict:
        """Send delivery notification"""
        return {
            "status": "notification_sent",
            "order_id": order_id,
            "delivery_time": delivery_time,
            "message": f"Delivery confirmation sent for order {order_id}",
            "special_instructions": special_instructions or "None"
        }
    
    def _get_current_time(self) -> dict:
        """Get current time"""
        now = datetime.now()
        return {
            "current_datetime": now.isoformat(),
            "current_date": now.strftime("%Y-%m-%d"),
            "current_time": now.strftime("%H:%M:%S")
        }
    
    def _suggest_delivery_window(self, estimated_prep_time: int, delivery_time: int) -> dict:
        """Suggest optimal delivery window"""
        now = datetime.now()
        total_time = estimated_prep_time + delivery_time
        
        # Add 5 minute buffer
        suggested_delivery = now + timedelta(minutes=total_time + 5)
        
        # Also suggest a range
        earliest = now + timedelta(minutes=total_time)
        latest = now + timedelta(minutes=total_time + 15)
        
        return {
            "suggested_delivery": suggested_delivery.isoformat(),
            "earliest_possible": earliest.isoformat(),
            "latest_possible": latest.isoformat(),
            "total_time_minutes": total_time + 5,
            "message": f"Pizza will be ready for delivery around {suggested_delivery.strftime('%H:%M')}"
        }
    
    def process_tool_call(self, tool_name: str, tool_input: dict) -> str:
        """Process tool calls"""
        if tool_name == "check_calendar_availability":
            result = self._check_calendar_availability(
                tool_input.get("preferred_date"),
                tool_input.get("preferred_time")
            )
        elif tool_name == "schedule_delivery":
            result = self._schedule_delivery(
                tool_input.get("order_id"),
                tool_input.get("delivery_datetime"),
                tool_input.get("delivery_address"),
                tool_input.get("pizza_details")
            )
        elif tool_name == "send_delivery_notification":
            result = self._send_delivery_notification(
                tool_input.get("order_id"),
                tool_input.get("delivery_time"),
                tool_input.get("special_instructions")
            )
        elif tool_name == "get_current_time":
            result = self._get_current_time()
        elif tool_name == "suggest_delivery_window":
            result = self._suggest_delivery_window(
                tool_input.get("estimated_prep_time", 25),
                tool_input.get("delivery_time", 15)
            )
        else:
            result = {"error": f"Unknown tool: {tool_name}"}
        
        return json.dumps(result)
    
    def coordinate_delivery(self, order_details: dict) -> str:
        """Coordinate delivery for an order"""
        print(f"\n{'='*60}")
        print(f"SCHEDULING AGENT - Processing Order: {order_details.get('order_id')}")
        print(f"{'='*60}")
        
        prompt = f"""
You are a pizza delivery scheduling agent. You've received the following order details:

Order ID: {order_details.get('order_id')}
Pizza: {order_details.get('pizza_name')}
Estimated Preparation Time: {order_details.get('estimated_time')} minutes
Delivery Address: {order_details.get('delivery_address')}
Total Price: ${order_details.get('total_price')}

Your task:
1. Get the current time
2. Suggest an optimal delivery window based on prep time
3. Check calendar availability for the suggested time
4. Schedule the delivery
5. Send a delivery notification

Please complete these steps to schedule the pizza delivery.
"""
        
        messages = [{"role": "user", "content": prompt}]
        
        max_iterations = 15
        iteration = 0
        
        while iteration < max_iterations:
            iteration += 1
            print(f"\n[Scheduling Agent Iteration {iteration}]")
            
            response = self.client.messages.create(
                model=self.model,
                max_tokens=2048,
                tools=self.tools,
                messages=messages
            )
            
            print(f"Stop Reason: {response.stop_reason}")
            
            if response.stop_reason == "end_turn":
                for block in response.content:
                    if hasattr(block, 'text'):
                        print(f"\nSCHEDULING AGENT RESPONSE:\n{block.text}")
                        return block.text
                break
            
            if response.stop_reason == "tool_use":
                tool_results = []
                
                for block in response.content:
                    if block.type == "tool_use":
                        tool_name = block.name
                        tool_input = block.input
                        tool_use_id = block.id
                        
                        print(f"  Tool: {tool_name}")
                        print(f"  Input: {json.dumps(tool_input, indent=2)}")
                        
                        result = self.process_tool_call(tool_name, tool_input)
                        print(f"  Result: {result}")
                        
                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": tool_use_id,
                            "content": result
                        })
                
                messages.append({"role": "assistant", "content": response.content})
                messages.append({"role": "user", "content": tool_results})
            else:
                break
        
        return "Delivery coordination completed"

def main():
    """Main function to demonstrate the scheduling agent"""
    agent = SchedulingCoordinationAgent()
    
    # Example order details
    order_details = {
        "order_id": "abc12345",
        "pizza_name": "Large Margherita",
        "estimated_time": 25,
        "delivery_address": "123 Main Street, Downtown",
        "total_price": 15.59
    }
    
    response = agent.coordinate_delivery(order_details)
    print(f"\nFinal Scheduling Response: {response}\n")

if __name__ == "__main__":
    main()