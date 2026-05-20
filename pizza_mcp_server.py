import json
import requests
from typing import Any

class PizzaMCPServer:
    """MCP Server for Pizza Ordering System"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.tools = {
            "getMenu": {
                "description": "Returns list of all available pizzas with prices",
                "inputSchema": {"type": "object", "properties": {}, "required": []},
                "path": "/menu",
                "method": "GET"
            },
            "placeOrder": {
                "description": "Create a new pizza order",
                "inputSchema": {"type": "object", "properties": {"pizza_name": {"type": "string"}, "size": {"type": "string"}, "quantity": {"type": "integer"}, "delivery_address": {"type": "string"}}, "required": ["pizza_name", "size", "quantity", "delivery_address"]},
                "path": "/orders",
                "method": "POST"
            },
            "getOrderStatus": {
                "description": "Retrieve the status of a specific order",
                "inputSchema": {"type": "object", "properties": {"order_id": {"type": "string"}}, "required": ["order_id"]},
                "path": "/orders/{order_id}",
                "method": "GET"
            },
        }
    
    def get_tools(self) -> list:
        """Return list of available tools"""
        return [
            {
                "name": "getMenu",
                "description": "Returns list of all available pizzas with prices",
                "inputSchema": {"type": "object", "properties": {}, "required": []}
            },
            {
                "name": "placeOrder",
                "description": "Create a new pizza order",
                "inputSchema": {"type": "object", "properties": {"pizza_name": {"type": "string"}, "size": {"type": "string"}, "quantity": {"type": "integer"}, "delivery_address": {"type": "string"}}, "required": ["pizza_name", "size", "quantity", "delivery_address"]}
            },
            {
                "name": "getOrderStatus",
                "description": "Retrieve the status of a specific order",
                "inputSchema": {"type": "object", "properties": {"order_id": {"type": "string"}}, "required": ["order_id"]}
            },
        ]
    
    def execute_tool(self, tool_name: str, params: dict) -> Any:
        """Execute a tool by name"""
        if tool_name not in self.tools:
            raise ValueError(f"Unknown tool: {tool_name}")
        
        tool = self.tools[tool_name]
        path = tool['path']
        method = tool['method']
        
        # Replace path parameters
        for param_name, param_value in params.items():
            placeholder = "{" + param_name + "}"
            if placeholder in path:
                path = path.replace(placeholder, str(param_value))
        
        url = self.base_url + path
        
        try:
            if method == "GET":
                response = requests.get(url, params={k: v for k, v in params.items() if "{" + k + "}" not in tool['path']})
            elif method == "POST":
                response = requests.post(url, json=params)
            elif method == "PUT":
                response = requests.put(url, json=params)
            elif method == "DELETE":
                response = requests.delete(url)
            else:
                raise ValueError(f"Unsupported method: {method}")
            
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e)}

# Initialize server
server = PizzaMCPServer()
