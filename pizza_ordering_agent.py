import os
import json
import anthropic
from pizza_mcp_server import server

class PizzaOrderingAgent:
    """Agent that processes pizza orders using the Pizza MCP server tools"""
    
    def __init__(self):
        # Fallback to mock LLM if API key is not present
        if "ANTHROPIC_API_KEY" in os.environ:
            self.client = anthropic.Anthropic()
            self.model = "claude-3-5-sonnet-20241022"
        else:
            print("[WARNING] ANTHROPIC_API_KEY environment variable not found. Running in MOCK Mode.")
            from mock_llm import MockAnthropic
            self.client = MockAnthropic()
            self.model = "mock-model"
            
        self.current_order = None
        
        # Load and convert MCP tools to Anthropic tool schema (inputSchema -> input_schema)
        self.tools = []
        for tool in server.get_tools():
            anthropic_tool = {
                "name": tool["name"],
                "description": tool["description"],
                "input_schema": tool["inputSchema"]  # Map inputSchema to input_schema
            }
            self.tools.append(anthropic_tool)

    def process_tool_call(self, tool_name: str, tool_input: dict) -> str:
        """Execute tool using the PizzaMCPServer"""
        try:
            result = server.execute_tool(tool_name, tool_input)
            
            # If we successfully placed an order, store it
            if tool_name == "placeOrder" and isinstance(result, dict) and "order_id" in result:
                self.current_order = result
                
            return json.dumps(result)
        except Exception as e:
            return json.dumps({"error": f"Failed to execute tool {tool_name}: {str(e)}"})

    def process_order(self, user_request: str) -> str:
        """Process a pizza order request from natural language"""
        print(f"\n{'='*60}")
        print(f"ORDERING AGENT - Processing Request: {user_request}")
        print(f"{'='*60}")
        
        prompt = f"""
You are a pizza ordering assistant. You have access to tools that interact with a pizza ordering API.
User request: "{user_request}"

Please:
1. Identify the pizza, size, quantity, and delivery address.
2. Call the placeOrder tool to place the order.
3. Once placed, summarize the details for the user.
"""
        messages = [{"role": "user", "content": prompt}]
        
        max_iterations = 10
        iteration = 0
        
        while iteration < max_iterations:
            iteration += 1
            print(f"\n[Ordering Agent Iteration {iteration}]")
            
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
                        print(f"\nORDERING AGENT RESPONSE:\n{block.text}")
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
                
        return "Ordering process completed"
