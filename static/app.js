// Mission Pizza UI Controller

document.addEventListener('DOMContentLoaded', () => {
    // Elements
    const menuContainer = document.getElementById('menu-container');
    const promptInput = document.getElementById('prompt-input');
    const submitBtn = document.getElementById('submit-btn');
    const consoleOutput = document.getElementById('console-output');
    const clearConsoleBtn = document.getElementById('clear-console-btn');
    const ordersList = document.getElementById('orders-list');
    const presetBtns = document.querySelectorAll('.preset-btn');
    const timeSlots = document.querySelectorAll('.time-slot');
    
    // State
    let activeOrdersInterval = null;

    // Pizza images mapping (using the generated local assets)
    const pizzaImages = {
        "Margherita": "images/margherita.png",
        "Pepperoni": "images/pepperoni.png",
        "Vegetarian": "images/vegetarian.png",
        "BBQ Chicken": "images/bbq_chicken.png",
        "Four Cheese": "images/four_cheese.png"
    };

    // Initialize
    fetchMenu();
    fetchOrders();
    startOrdersPolling();

    // Event Listeners
    submitBtn.addEventListener('click', runAgentWorkflow);
    clearConsoleBtn.addEventListener('click', clearConsole);
    
    presetBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            promptInput.value = btn.getAttribute('data-prompt');
        });
    });

    // 1. Fetch Menu items
    async function fetchMenu() {
        try {
            const response = await fetch('/menu');
            const data = await response.json();
            
            if (data.pizzas && data.pizzas.length > 0) {
                menuContainer.innerHTML = '';
                data.pizzas.forEach(pizza => {
                    const imgUrl = pizzaImages[pizza.name] || 'images/margherita.png';
                    
                    const card = document.createElement('div');
                    card.className = 'menu-card';
                    card.innerHTML = `
                        <div class="pizza-img-container">
                            <img src="${imgUrl}" alt="${pizza.name}" class="pizza-img">
                            <div class="price-tag">$${pizza.price.toFixed(2)}</div>
                        </div>
                        <div class="pizza-info">
                            <h3>${pizza.name}</h3>
                            <p>${pizza.description}</p>
                            <div class="pizza-sizes">
                                ${pizza.sizes.map(size => `<span class="size-pill">${size}</span>`).join('')}
                            </div>
                        </div>
                    `;
                    menuContainer.appendChild(card);
                });
            } else {
                menuContainer.innerHTML = '<div class="no-data">No pizzas found.</div>';
            }
        } catch (error) {
            console.error('Error fetching menu:', error);
            menuContainer.innerHTML = '<div class="error-text">Failed to load menu.</div>';
        }
    }

    // 2. Poll Active Orders
    function startOrdersPolling() {
        if (activeOrdersInterval) clearInterval(activeOrdersInterval);
        activeOrdersInterval = setInterval(fetchOrders, 4000);
    }

    async function fetchOrders() {
        try {
            const response = await fetch('/api/orders');
            const data = await response.json();
            
            if (data.orders && data.orders.length > 0) {
                // Fetch full status details for each order to update progression bar
                const ordersWithStatus = await Promise.all(data.orders.map(async (order) => {
                    try {
                        const statusResp = await fetch(`/orders/${order.order_id}`);
                        return await statusResp.json();
                    } catch (e) {
                        return order;
                    }
                }));
                
                // Sort by creation date descending
                ordersWithStatus.sort((a, b) => new Date(b.created_at) - new Date(a.created_at));
                
                renderOrdersBoard(ordersWithStatus);
                updateCalendarSlots(ordersWithStatus);
            } else {
                ordersList.innerHTML = '<div class="no-orders-msg">No active orders. Place one using the agent hub.</div>';
            }
        } catch (error) {
            console.error('Error fetching orders:', error);
        }
    }

    // Render Orders on Right panel
    function renderOrdersBoard(orders) {
        ordersList.innerHTML = '';
        orders.forEach(order => {
            const card = document.createElement('div');
            card.className = 'order-card';
            
            // Map status code to steps (including Delivered)
            const statusMap = {
                'confirmed': 1,
                'preparing': 2,
                'baking': 3,
                'quality_check': 3, // Group QA with Bake
                'ready_for_pickup': 4,
                'delivered': 5,
                'scheduled': 5
            };
            
            const currentStep = statusMap[order.status] || 1;
            const progressPct = ((currentStep - 1) / 4) * 100;
            
            const formattedDate = new Date(order.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
            
            card.innerHTML = `
                <div class="order-card-header">
                    <span class="order-title">#${order.order_id} - ${order.quantity}x ${order.size} ${order.pizza_name}</span>
                    <span class="order-price">$${order.total_price.toFixed(2)}</span>
                </div>
                <div class="order-details-meta">
                    <strong>Address:</strong> ${order.delivery_address}<br>
                    <strong>Estimated Ready:</strong> ${new Date(order.estimated_delivery).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })} (Est: ${order.estimated_time}m)<br>
                    <strong>Time Placed:</strong> ${formattedDate}
                </div>
                <div class="order-progress">
                    <div class="progress-line" style="width: ${progressPct}%"></div>
                    <div class="progress-step ${currentStep >= 1 ? 'active' : ''}" data-label="Placed"></div>
                    <div class="progress-step ${currentStep >= 2 ? 'active' : ''}" data-label="Prep"></div>
                    <div class="progress-step ${currentStep >= 3 ? 'active' : ''}" data-label="Bake"></div>
                    <div class="progress-step ${currentStep >= 4 ? 'active' : ''}" data-label="Ready"></div>
                    <div class="progress-step ${currentStep >= 5 ? 'active' : ''}" data-label="Delivered"></div>
                </div>
            `;
            ordersList.appendChild(card);
        });
    }

    // Update delivery calendar slots
    function updateCalendarSlots(orders) {
        // Reset slots
        timeSlots.forEach(slot => {
            slot.classList.remove('booked');
            slot.title = '';
            slot.textContent = slot.getAttribute('data-time');
        });
        
        orders.forEach(order => {
            if (order.estimated_delivery) {
                const deliveryTime = new Date(order.estimated_delivery);
                const hour = deliveryTime.getHours();
                const minute = deliveryTime.getMinutes();
                const timeString = `${hour.toString().padStart(2, '0')}:${minute.toString().padStart(2, '0')}`;
                
                // Find closest slot
                let closestSlot = null;
                let minDiff = Infinity;
                
                timeSlots.forEach(slot => {
                    const slotTime = slot.getAttribute('data-time');
                    const [slotH, slotM] = slotTime.split(':').map(Number);
                    const diff = Math.abs((hour * 60 + minute) - (slotH * 60 + slotM));
                    
                    if (diff < minDiff) {
                        minDiff = diff;
                        closestSlot = slot;
                    }
                });
                
                if (closestSlot && minDiff < 45) { // within 45 minutes
                    closestSlot.classList.add('booked');
                    closestSlot.textContent = timeString;
                    closestSlot.title = `Order #${order.order_id} - ${order.pizza_name}`;
                }
            }
        });
    }

    // 3. Launch Agents
    async function runAgentWorkflow() {
        const userPrompt = promptInput.value.trim();
        if (!userPrompt) return;
        
        // UI states
        submitBtn.disabled = true;
        submitBtn.querySelector('span').textContent = 'Agents Coordinating...';
        
        consoleOutput.innerHTML = `<div class="log-line"><span class="system-tag">[SYSTEM]</span> Initializing system processes...</div>`;
        consoleOutput.innerHTML += `<div class="log-line"><span class="system-tag">[SYSTEM]</span> Running end-to-end workflow on prompt: "${userPrompt}"</div>`;
        
        try {
            const response = await fetch('/api/run-workflow', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ user_request: userPrompt })
            });
            
            const data = await response.json();
            
            if (response.ok && data.logs) {
                // Play logs line by line
                await playLogsSequentially(data.logs);
                fetchOrders(); // Refresh order listing
            } else {
                consoleOutput.innerHTML += `<div class="log-line error-tag">[ERROR] Workflow failed: ${data.error || 'Unknown error'}</div>`;
            }
        } catch (error) {
            console.error('Error running workflow:', error);
            consoleOutput.innerHTML += `<div class="log-line error-tag">[ERROR] Failed to communicate with agent backend.</div>`;
        } finally {
            submitBtn.disabled = false;
            submitBtn.querySelector('span').textContent = 'Execute Agents';
        }
    }

    // Sequential Log Simulation (Adds premium feel)
    async function playLogsSequentially(rawLogs) {
        const lines = rawLogs.split('\n');
        let currentIndentElement = null;
        
        for (let line of lines) {
            if (!line.trim()) continue;
            
            // Determine format and styles
            let formattedLine = line;
            let cssClass = '';
            
            if (line.includes('[SYSTEM]')) {
                cssClass = 'system-tag';
            } else if (line.startsWith('ORDERING AGENT') || line.startsWith('[Ordering Agent')) {
                cssClass = 'ord-tag';
            } else if (line.startsWith('SCHEDULING AGENT') || line.startsWith('[Scheduling Agent')) {
                cssClass = 'sch-tag';
            } else if (line.includes('Tool:') || line.includes('Input:') || line.includes('Result:')) {
                cssClass = 'tool-tag';
            } else if (line.includes('[OK]')) {
                cssClass = 'success-tag';
            } else if (line.includes('[ERROR]') || line.includes('[WARNING]')) {
                cssClass = 'error-tag';
            }
            
            // Check if indented block (JSON details, agent body logic)
            const isIndented = line.startsWith('  ') || line.startsWith('\t') || line.startsWith('{') || line.startsWith('}') || line.startsWith('   ');
            
            if (isIndented) {
                if (!currentIndentElement) {
                    currentIndentElement = document.createElement('pre');
                    currentIndentElement.className = 'log-indent';
                    consoleOutput.appendChild(currentIndentElement);
                }
                currentIndentElement.textContent += line + '\n';
            } else {
                currentIndentElement = null; // reset indented block
                const logLine = document.createElement('div');
                logLine.className = 'log-line';
                
                // Colorize the lines
                if (cssClass) {
                    // Try to wrap tags
                    if (line.includes('[SYSTEM]')) {
                        logLine.innerHTML = line.replace('[SYSTEM]', '<span class="system-tag">[SYSTEM]</span>');
                    } else if (line.includes('[OK]')) {
                        logLine.innerHTML = line.replace('[OK]', '<span class="success-tag">[OK]</span>');
                    } else if (line.includes('[WARNING]')) {
                        logLine.innerHTML = line.replace('[WARNING]', '<span class="error-tag">[WARNING]</span>');
                    } else {
                        logLine.innerHTML = `<span class="${cssClass}">${line}</span>`;
                    }
                } else {
                    logLine.textContent = line;
                }
                
                consoleOutput.appendChild(logLine);
            }
            
            // Scroll to bottom
            consoleOutput.scrollTop = consoleOutput.scrollHeight;
            
            // Simulate agent latency / type-out speed
            await new Promise(resolve => setTimeout(resolve, 80));
        }
    }

    // Console clearing
    function clearConsole() {
        consoleOutput.innerHTML = `<div class="log-line"><span class="system-tag">[SYSTEM]</span> Console cleared. Ready.</div>`;
    }
});
