import json
import re
from datetime import datetime, timedelta

class MockTextBlock:
    def __init__(self, text):
        self.type = "text"
        self.text = text

class MockToolUseBlock:
    def __init__(self, id, name, input_data):
        self.type = "tool_use"
        self.id = id
        self.name = name
        self.input = input_data

class MockResponse:
    def __init__(self, content, stop_reason):
        self.content = content
        self.stop_reason = stop_reason

class MockMessages:
    def create(self, model, max_tokens, tools, messages):
        # We determine which agent is calling by looking at the tools list
        tool_names = [t["name"] for t in tools]
        
        if "placeOrder" in tool_names:
            # Ordering agent
            return self._handle_ordering_agent(messages)
        elif "schedule_delivery" in tool_names:
            # Scheduling agent
            return self._handle_scheduling_agent(messages)
        else:
            raise ValueError("Unknown tools in mock client")

    def _handle_ordering_agent(self, messages):
        num_msg = len(messages)
        if num_msg == 1:
            # Parse user prompt
            prompt = messages[0]["content"]
            
            # Extract the actual user request from the system prompt template if present
            user_req_match = re.search(r'User request:\s*"(.*?)"', prompt, re.DOTALL)
            if user_req_match:
                user_req = user_req_match.group(1).strip()
            else:
                user_req = prompt.strip()
                
            prompt_lower = user_req.lower()
            
            # Simple extraction regex or defaults
            pizza_name = "Margherita"
            size = "large"
            quantity = 1
            delivery_address = "123 Main Street"
            
            if "pepperoni" in prompt_lower:
                pizza_name = "Pepperoni"
            elif "vegetarian" in prompt_lower:
                pizza_name = "Vegetarian"
            elif "bbq chicken" in prompt_lower or "bbq" in prompt_lower:
                pizza_name = "BBQ Chicken"
            elif "four cheese" in prompt_lower or "cheese" in prompt_lower or "chees" in prompt_lower:
                pizza_name = "Four Cheese"
            else:
                pizza_name = "Margherita"
                
            if "medium" in prompt_lower:
                size = "medium"
            elif "small" in prompt_lower:
                size = "small"
            elif "large" in prompt_lower:
                size = "large"
                
            # Quantity extraction
            qty_match = re.search(r'(\d+)\s*(?:x|medium|large|small|pizza|pepperoni|margherita|vegetarian|bbq|four|cheese|chees)', prompt_lower)
            if qty_match:
                quantity = int(qty_match.group(1))
            else:
                nums = re.findall(r'\b\d+\b', prompt_lower)
                for num in nums:
                    val = int(num)
                    if val < 10:
                        quantity = val
                        break
                
            # Address extraction
            address_patterns = [
                r'(?:\bdelivery to|\bdelivered to|\bdeliver to|\bsent to|\bto|\bat)\s+([0-9]+\s+[A-Za-z0-9\s]+?(?:Street|St|Avenue|Ave|Road|Rd|Way|Lane|Ln|Drive|Dr|Boulevard|Blvd|Court|Ct|Circle|Cir|Place|Pl|Pine|Oak|Main|Elm|Maple))',
                r'(?:\bdelivery to|\bdelivered to|\bdeliver to|\bsent to|\baddress:|\bat)\s+([^,\n\.]+)',
                r'\bto\s+([0-9]+\s+[^,\n\.]+)',
                r'([0-9]+\s+[A-Za-z0-9\s]+(?:Street|St|Avenue|Ave|Road|Rd|Way|Lane|Ln|Drive|Dr|Boulevard|Blvd|Court|Ct|Circle|Cir|Place|Pl|Pine|Oak|Main|Elm|Maple))'
            ]
            
            for pattern in address_patterns:
                match = re.search(pattern, user_req, re.IGNORECASE)
                if match:
                    delivery_address = match.group(1).strip().strip('"\'')
                    break
                    
            # If no address is found, use a sensible default
            if not delivery_address or delivery_address.lower().strip() in ["something cheesy", "cheesy", "pizza", "large", "medium", "small"]:
                delivery_address = "123 Main Street"
            
            tool_input = {
                "pizza_name": pizza_name,
                "size": size,
                "quantity": quantity,
                "delivery_address": delivery_address
            }
            
            block = MockToolUseBlock("tool_use_ord_1", "placeOrder", tool_input)
            return MockResponse([block], "tool_use")
            
        elif num_msg == 3:
            # Tool result is in messages[2]["content"]
            tool_result_str = messages[2]["content"][0]["content"]
            result = json.loads(tool_result_str)
            
            order_id = result.get("order_id", "unknown")
            pizza_name = result.get("pizza_name", "pizza")
            size = result.get("size", "large")
            quantity = result.get("quantity", 1)
            address = result.get("delivery_address", "")
            price = result.get("total_price", 0.0)
            
            msg_text = (
                f"I have successfully placed your order for {quantity} {size} {pizza_name} pizza(s) "
                f"to be delivered to {address}. Order ID: {order_id}. Total price: ${price}."
            )
            block = MockTextBlock(msg_text)
            return MockResponse([block], "end_turn")
            
        return MockResponse([MockTextBlock("Ordering completed.")], "end_turn")

    def _handle_scheduling_agent(self, messages):
        num_msg = len(messages)
        
        # Step 1: get_current_time
        if num_msg == 1:
            block = MockToolUseBlock("tool_use_sch_1", "get_current_time", {})
            return MockResponse([block], "tool_use")
            
        # Step 2: suggest_delivery_window (using current time)
        elif num_msg == 3:
            # We get prep time from prompt
            prompt = messages[0]["content"]
            prep_time = 25
            prep_match = re.search(r'Estimated Preparation Time:\s*(\d+)', prompt)
            if prep_match:
                prep_time = int(prep_match.group(1))
                
            tool_input = {
                "estimated_prep_time": prep_time,
                "delivery_time": 15
            }
            block = MockToolUseBlock("tool_use_sch_2", "suggest_delivery_window", tool_input)
            return MockResponse([block], "tool_use")
            
        # Step 3: check_calendar_availability
        elif num_msg == 5:
            # Parse suggested delivery window
            result_str = messages[4]["content"][0]["content"]
            result = json.loads(result_str)
            suggested = result.get("suggested_delivery")
            
            # Format: 2026-05-20T19:35:00
            dt = datetime.fromisoformat(suggested)
            pref_date = dt.strftime("%Y-%m-%d")
            pref_time = dt.strftime("%H:%M")
            
            tool_input = {
                "preferred_date": pref_date,
                "preferred_time": pref_time
            }
            block = MockToolUseBlock("tool_use_sch_3", "check_calendar_availability", tool_input)
            return MockResponse([block], "tool_use")
            
        # Step 4: schedule_delivery
        elif num_msg == 7:
            # Check calendar availability result
            result_str = messages[6]["content"][0]["content"]
            result = json.loads(result_str)
            preferred_slot = result.get("preferred_slot")
            
            # Extract info from prompt
            prompt = messages[0]["content"]
            order_id_match = re.search(r'Order ID:\s*([^\n\s]+)', prompt)
            order_id = order_id_match.group(1) if order_id_match else "unknown"
            
            addr_match = re.search(r'Delivery Address:\s*([^\n]+)', prompt)
            addr = addr_match.group(1).strip() if addr_match else "unknown"
            
            pizza_match = re.search(r'Pizza:\s*([^\n]+)', prompt)
            pizza = pizza_match.group(1).strip() if pizza_match else "unknown"
            
            tool_input = {
                "order_id": order_id,
                "delivery_datetime": preferred_slot,
                "delivery_address": addr,
                "pizza_details": pizza
            }
            block = MockToolUseBlock("tool_use_sch_4", "schedule_delivery", tool_input)
            return MockResponse([block], "tool_use")
            
        # Step 5: send_delivery_notification
        elif num_msg == 9:
            result_str = messages[8]["content"][0]["content"]
            result = json.loads(result_str)
            confirm = result.get("confirmation", {})
            delivery_datetime = confirm.get("delivery_datetime", "")
            order_id = confirm.get("order_id", "")
            
            tool_input = {
                "order_id": order_id,
                "delivery_time": delivery_datetime,
                "special_instructions": "Leave at front door"
            }
            block = MockToolUseBlock("tool_use_sch_5", "send_delivery_notification", tool_input)
            return MockResponse([block], "tool_use")
            
        # Step 6: End turn
        elif num_msg == 11:
            result_str = messages[10]["content"][0]["content"]
            result = json.loads(result_str)
            order_id = result.get("order_id", "")
            delivery_time = result.get("delivery_time", "")
            
            text = f"Delivery for order {order_id} has been scheduled for {delivery_time}. A notification has been sent to the customer."
            block = MockTextBlock(text)
            return MockResponse([block], "end_turn")
            
        return MockResponse([MockTextBlock("Delivery coordination completed.")], "end_turn")

class MockAnthropic:
    def __init__(self, *args, **kwargs):
        self.messages = MockMessages()
