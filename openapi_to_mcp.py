import json
import requests
from typing import Any, Dict, List

class OpenAPIToMCPConverter:
    """Converts OpenAPI specifications to MCP server format"""
    
    def __init__(self, openapi_spec_path: str):
        with open(openapi_spec_path, 'r') as f:
            self.spec = json.load(f)
    
    def generate_tools(self) -> List[Dict[str, Any]]:
        """Extract tools from OpenAPI spec"""
        tools = []
        paths = self.spec.get('paths', {})
        
        for path, methods in paths.items():
            for method, details in methods.items():
                if method in ['get', 'post', 'put', 'delete', 'patch']:
                    tool = self._create_tool_from_endpoint(path, method.upper(), details)
                    if tool:
                        tools.append(tool)
        
        return tools
    
    def _create_tool_from_endpoint(self, path: str, method: str, details: Dict) -> Dict[str, Any]:
        """Convert a single endpoint to an MCP tool"""
        operation_id = details.get('operationId', f"{method}_{path.replace('/', '_')}")
        summary = details.get('summary', 'API endpoint')
        description = details.get('description', summary)
        
        # Build input schema
        input_schema = {
            "type": "object",
            "properties": {},
            "required": []
        }
        
        # Add path parameters
        parameters = details.get('parameters', [])
        for param in parameters:
            param_name = param.get('name')
            param_schema = param.get('schema', {'type': 'string'})
            input_schema['properties'][param_name] = param_schema
            if param.get('required', False):
                input_schema['required'].append(param_name)
        
        # Add request body
        request_body = details.get('requestBody', {})
        if request_body:
            content = request_body.get('content', {})
            json_content = content.get('application/json', {})
            body_schema = json_content.get('schema', {})
            
            if body_schema:
                body_properties = body_schema.get('properties', {})
                input_schema['properties'].update(body_properties)
                
                required_fields = body_schema.get('required', [])
                input_schema['required'].extend(required_fields)
        
        tool = {
            "name": operation_id,
            "description": description,
            "inputSchema": input_schema,
            "metadata": {
                "path": path,
                "method": method,
                "summary": summary
            }
        }
        
        return tool
    
    def generate_mcp_server_code(self) -> str:
        """Generate Python code for MCP server"""
        tools = self.generate_tools()
        
        code = '''import json
import requests
from typing import Any

class PizzaMCPServer:
    """MCP Server for Pizza Ordering System"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.tools = {
'''
        
        for tool in tools:
            code += f'''            "{tool['name']}": {{
                "description": {json.dumps(tool['description'])},
                "inputSchema": {json.dumps(tool['inputSchema'])},
                "path": "{tool['metadata']['path']}",
                "method": "{tool['metadata']['method']}"
            }},
'''
        
        code += '''        }
    
    def get_tools(self) -> list:
        """Return list of available tools"""
        return [
'''
        
        for tool in tools:
            code += f'''            {{
                "name": "{tool['name']}",
                "description": {json.dumps(tool['description'])},
                "inputSchema": {json.dumps(tool['inputSchema'])}
            }},
'''
        
        code += '''        ]
    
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
'''
        
        return code

def convert_openapi_to_mcp(openapi_path: str, output_path: str):
    """Convert OpenAPI spec to MCP server"""
    converter = OpenAPIToMCPConverter(openapi_path)
    code = converter.generate_mcp_server_code()
    
    with open(output_path, 'w') as f:
        f.write(code)
    
    print(f"Generated MCP server at {output_path}")
    return converter.generate_tools()

if __name__ == "__main__":
    tools = convert_openapi_to_mcp('pizza_openapi.json', 'pizza_mcp_server.py')
    print("\nGenerated Tools:")
    for tool in tools:
        print(f"  - {tool['name']}: {tool['description']}")