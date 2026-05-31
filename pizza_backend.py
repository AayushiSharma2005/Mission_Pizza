from flask import Flask, request, jsonify
import json
import uuid
from datetime import datetime, timedelta
import random

app = Flask(__name__, static_folder='static', static_url_path='')

# Mock database
PIZZA_MENU = {
    "pizza_1": {
        "id": "pizza_1",
        "name": "Margherita",
        "description": "Classic tomato, mozzarella, basil",
        "price": 12.99,
        "sizes": ["small", "medium", "large"]
    },
    "pizza_2": {
        "id": "pizza_2",
        "name": "Pepperoni",
        "description": "Tomato, mozzarella, pepperoni",
        "price": 14.99,
        "sizes": ["small", "medium", "large"]
    },
    "pizza_3": {
        "id": "pizza_3",
        "name": "Vegetarian",
        "description": "Bell peppers, mushrooms, onions, olives",
        "price": 13.99,
        "sizes": ["small", "medium", "large"]
    },
    "pizza_4": {
        "id": "pizza_4",
        "name": "BBQ Chicken",
        "description": "BBQ sauce, chicken, onions, cilantro",
        "price": 15.99,
        "sizes": ["small", "medium", "large"]
    },
    "pizza_5": {
        "id": "pizza_5",
        "name": "Four Cheese",
        "description": "Mozzarella, cheddar, parmesan, ricotta",
        "price": 14.99,
        "sizes": ["small", "medium", "large"]
    }
}

ORDERS = {}

SIZE_PRICE_MULTIPLIER = {
    "small": 0.8,
    "medium": 1.0,
    "large": 1.2
}

DELIVERY_ESTIMATES = {
    "small": 20,
    "medium": 25,
    "large": 30
}

@app.route('/menu', methods=['GET'])
def get_menu():
    """Get all available pizzas"""
    pizzas = list(PIZZA_MENU.values())
    return jsonify({
        "pizzas": pizzas,
        "total_items": len(pizzas)
    }), 200

@app.route('/orders', methods=['POST'])
def place_order():
    """Place a new pizza order"""
    try:
        data = request.get_json()
        
        # Validate input
        required_fields = ['pizza_name', 'size', 'quantity', 'delivery_address']
        if not all(field in data for field in required_fields):
            return jsonify({"error": "Missing required fields"}), 400
        
        pizza_name = data['pizza_name'].lower()
        size = data['size'].lower()
        quantity = data['quantity']
        delivery_address = data['delivery_address']
        
        # Find pizza by name
        pizza = None
        for p in PIZZA_MENU.values():
            if p['name'].lower() == pizza_name:
                pizza = p
                break
        
        if not pizza:
            return jsonify({"error": f"Pizza '{pizza_name}' not found"}), 404
        
        if size not in SIZE_PRICE_MULTIPLIER:
            return jsonify({"error": f"Size '{size}' not available"}), 400
        
        if quantity < 1:
            return jsonify({"error": "Quantity must be at least 1"}), 400
        
        # Calculate price
        base_price = pizza['price']
        size_multiplier = SIZE_PRICE_MULTIPLIER[size]
        total_price = round(base_price * size_multiplier * quantity, 2)
        
        # Estimate delivery time
        estimated_time = DELIVERY_ESTIMATES[size] + random.randint(0, 10)
        
        # Create order
        order_id = str(uuid.uuid4())[:8]
        order = {
            "order_id": order_id,
            "pizza_name": pizza['name'],
            "size": size,
            "quantity": quantity,
            "delivery_address": delivery_address,
            "status": "confirmed",
            "total_price": total_price,
            "estimated_time": estimated_time,
            "created_at": datetime.now().isoformat(),
            "estimated_delivery": (datetime.now() + timedelta(minutes=estimated_time)).isoformat()
        }
        
        ORDERS[order_id] = order
        
        return jsonify(order), 201
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/orders/<order_id>', methods=['GET'])
def get_order_status(order_id):
    """Get status of a specific order"""
    if order_id not in ORDERS:
        return jsonify({"error": "Order not found"}), 404
    
    order = ORDERS[order_id].copy()
    
    # Simulate order status progression in seconds for the live demo/video recordings
    created_time = datetime.fromisoformat(order['created_at'])
    elapsed = (datetime.now() - created_time).total_seconds()
    
    if elapsed < 8:
        order['status'] = 'confirmed'
    elif elapsed < 16:
        order['status'] = 'preparing'
    elif elapsed < 24:
        order['status'] = 'baking'
    elif elapsed < 32:
        order['status'] = 'quality_check'
    elif elapsed < 40:
        order['status'] = 'ready_for_pickup'
    else:
        order['status'] = 'delivered'
    
    return jsonify(order), 200

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy"}), 200

@app.route('/', methods=['GET'])
def serve_index():
    """Serve frontend dashboard index.html"""
    return app.send_static_file('index.html')

@app.route('/api/orders', methods=['GET'])
def get_all_orders():
    """Get list of all orders in the mock database"""
    return jsonify({
        "orders": list(ORDERS.values()),
        "total_orders": len(ORDERS)
    }), 200

@app.route('/api/run-workflow', methods=['POST'])
def run_workflow():
    """Execute end-to-end agent workflow on a natural language request"""
    import io
    import sys
    
    try:
        data = request.get_json() or {}
        user_request = data.get('user_request')
        if not user_request:
            return jsonify({"error": "Missing 'user_request' field"}), 400
            
        # Dynamically import AgentCoordinator to prevent circular reference at startup
        from pizza_coordinator import AgentCoordinator
        
        stdout_capture = io.StringIO()
        old_stdout = sys.stdout
        
        try:
            sys.stdout = stdout_capture
            coordinator = AgentCoordinator()
            result = coordinator.process_end_to_end_workflow(user_request)
            logs = stdout_capture.getvalue()
        finally:
            sys.stdout = old_stdout
            
        return jsonify({
            "result": result,
            "events": coordinator.get_workflow_history(),
            "logs": logs
        }), 200
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(host='localhost', port=8000, debug=False, threaded=True)