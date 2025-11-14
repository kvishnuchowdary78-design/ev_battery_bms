# app.py - Standalone Battery Dashboard (No templates needed)

from flask import Flask, render_template_string, jsonify
from flask_cors import CORS
import numpy as np
import time
import threading

app = Flask(__name__)
CORS(app)

class SimpleBatterySystem:
    def __init__(self):
        self.soc = 100.0
        self.soh = 100.0
        self.temperature = 25.0
        self.cooling = 0.0
        self.running = False
        
    def step(self):
        if not self.running:
            return
        
        self.soc -= 0.1 + np.random.rand() * 0.05
        self.soc = max(0, self.soc)
        
        heat_gen = (100 - self.soc) / 100 * 0.5
        cooling_effect = self.cooling / 100 * 0.6
        self.temperature += heat_gen - cooling_effect + np.random.randn() * 0.3
        self.temperature = np.clip(self.temperature, 20, 70)
        
        if self.temperature > 45:
            self.cooling = 90
        elif self.temperature > 38:
            self.cooling = 60
        elif self.temperature > 32:
            self.cooling = 30
        else:
            self.cooling = 10
        
        if self.temperature > 40:
            self.soh -= 0.001 * (self.temperature - 40)
    
    def reset(self):
        self.soc = 100.0
        self.soh = 100.0
        self.temperature = 25.0
        self.cooling = 0.0

battery = SimpleBatterySystem()

def simulation_thread():
    while True:
        battery.step()
        time.sleep(1)

thread = threading.Thread(target=simulation_thread, daemon=True)
thread.start()

HTML = '''<!DOCTYPE html>
<html>
<head>
    <title>EV Battery Dashboard</title>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.0/chart.umd.min.js"></script>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            min-height: 100vh;
        }
        .container { max-width: 1400px; margin: 0 auto; }
        h1 { 
            text-align: center; 
            margin-bottom: 30px; 
            font-size: 36px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }
        .status { 
            text-align: center; 
            margin-bottom: 20px; 
            font-size: 14px; 
            opacity: 0.8;
        }
        .status-dot {
            display: inline-block;
            width: 10px;
            height: 10px;
            background: #51cf66;
            border-radius: 50%;
            margin-right: 5px;
            animation: pulse 2s infinite;
        }
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
        }
        .cards {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        .card {
            background: rgba(255,255,255,0.15);
            backdrop-filter: blur(10px);
            padding: 25px;
            border-radius: 15px;
            text-align: center;
            box-shadow: 0 8px 32px rgba(0,0,0,0.1);
            transition: transform 0.3s;
        }
        .card:hover {
            transform: translateY(-5px);
        }
        .card h3 { 
            font-size: 14px; 
            opacity: 0.8; 
            margin-bottom: 15px;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        .card .value { 
            font-size: 56px; 
            font-weight: bold;
            line-height: 1;
        }
        .card .unit {
            font-size: 24px;
            opacity: 0.7;
            margin-left: 5px;
        }
        .progress-bar {
            width: 100%;
            height: 8px;
            background: rgba(255,255,255,0.2);
            border-radius: 10px;
            margin-top: 15px;
            overflow: hidden;
        }
        .progress-fill {
            height: 100%;
            background: linear-gradient(90deg, #51cf66, #37b24d);
            border-radius: 10px;
            transition: width 0.5s ease;
        }
        .controls {
            background: rgba(255,255,255,0.15);
            backdrop-filter: blur(10px);
            padding: 25px;
            border-radius: 15px;
            margin-bottom: 20px;
            text-align: center;
            box-shadow: 0 8px 32px rgba(0,0,0,0.1);
        }
        button {
            background: white;
            color: #667eea;
            border: none;
            padding: 15px 35px;
            border-radius: 25px;
            font-size: 16px;
            font-weight: bold;
            cursor: pointer;
            margin: 5px;
            transition: all 0.3s;
            box-shadow: 0 4px 15px rgba(0,0,0,0.2);
        }
        button:hover {
            transform: scale(1.05);
            box-shadow: 0 6px 20px rgba(0,0,0,0.3);
        }
        button:active {
            transform: scale(0.98);
        }
        .chart-container {
            background: rgba(255,255,255,0.15);
            backdrop-filter: blur(10px);
            padding: 25px;
            border-radius: 15px;
            box-shadow: 0 8px 32px rgba(0,0,0,0.1);
        }
        .chart-title {
            font-size: 18px;
            margin-bottom: 15px;
            text-align: center;
        }
        canvas { 
            max-height: 350px; 
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🔋 EV Battery Management Dashboard</h1>
        <div class="status">
            <span class="status-dot"></span>
            System Online - Real-Time Monitoring Active
        </div>
        
        <div class="cards">
            <div class="card">
                <h3>State of Charge</h3>
                <div>
                    <span class="value" id="soc">100</span>
                    <span class="unit">%</span>
                </div>
                <div class="progress-bar">
                    <div class="progress-fill" id="soc-bar" style="width: 100%"></div>
                </div>
            </div>
            <div class="card">
                <h3>State of Health</h3>
                <div>
                    <span class="value" id="soh">100</span>
                    <span class="unit">%</span>
                </div>
                <div class="progress-bar">
                    <div class="progress-fill" id="soh-bar" style="width: 100%"></div>
                </div>
            </div>
            <div class="card">
                <h3>Temperature</h3>
                <div>
                    <span class="value" id="temp">25</span>
                    <span class="unit">°C</span>
                </div>
            </div>
            <div class="card">
                <h3>Cooling Duty</h3>
                <div>
                    <span class="value" id="cooling">0</span>
                    <span class="unit">%</span>
                </div>
                <div class="progress-bar">
                    <div class="progress-fill" id="cooling-bar" style="width: 0%; background: linear-gradient(90deg, #4dabf7, #228be6)"></div>
                </div>
            </div>
        </div>
        
        <div class="controls">
            <button onclick="startSim()">▶ Start Simulation</button>
            <button onclick="pauseSim()">⏸ Pause</button>
            <button onclick="resetSim()">↻ Reset</button>
        </div>
        
        <div class="chart-container">
            <div class="chart-title">Real-Time Monitoring</div>
            <canvas id="chart"></canvas>
        </div>
    </div>
    
    <script>
        const ctx = document.getElementById('chart').getContext('2d');
        const chart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    label: 'Temperature (°C)',
                    data: [],
                    borderColor: '#ff6b6b',
                    backgroundColor: 'rgba(255, 107, 107, 0.1)',
                    tension: 0.4,
                    borderWidth: 2
                }, {
                    label: 'SOC (%)',
                    data: [],
                    borderColor: '#51cf66',
                    backgroundColor: 'rgba(81, 207, 102, 0.1)',
                    tension: 0.4,
                    borderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: { 
                    legend: { 
                        labels: { 
                            color: 'white',
                            font: { size: 14 }
                        } 
                    } 
                },
                scales: {
                    x: { 
                        ticks: { color: 'white' },
                        grid: { color: 'rgba(255,255,255,0.1)' }
                    },
                    y: { 
                        ticks: { color: 'white' },
                        grid: { color: 'rgba(255,255,255,0.1)' }
                    }
                }
            }
        });
        
        async function updateData() {
            try {
                const res = await fetch('/api/state');
                const data = await res.json();
                
                document.getElementById('soc').textContent = data.soc.toFixed(1);
                document.getElementById('soh').textContent = data.soh.toFixed(1);
                document.getElementById('temp').textContent = data.temperature.toFixed(1);
                document.getElementById('cooling').textContent = data.cooling.toFixed(0);
                
                document.getElementById('soc-bar').style.width = data.soc + '%';
                document.getElementById('soh-bar').style.width = data.soh + '%';
                document.getElementById('cooling-bar').style.width = data.cooling + '%';
                
                const time = new Date().toLocaleTimeString();
                chart.data.labels.push(time);
                chart.data.datasets[0].data.push(data.temperature);
                chart.data.datasets[1].data.push(data.soc);
                
                if (chart.data.labels.length > 30) {
                    chart.data.labels.shift();
                    chart.data.datasets[0].data.shift();
                    chart.data.datasets[1].data.shift();
                }
                
                chart.update('none');
            } catch (error) {
                console.error('Error fetching data:', error);
            }
        }
        
        async function startSim() {
            await fetch('/api/start', { method: 'POST' });
        }
        
        async function pauseSim() {
            await fetch('/api/pause', { method: 'POST' });
        }
        
        async function resetSim() {
            await fetch('/api/reset', { method: 'POST' });
            chart.data.labels = [];
            chart.data.datasets.forEach(d => d.data = []);
            chart.update();
        }
        
        setInterval(updateData, 1000);
        updateData();
    </script>
</body>
</html>'''

@app.route('/')
def index():
    return render_template_string(HTML)

@app.route('/api/state')
def get_state():
    return jsonify({
        'soc': battery.soc,
        'soh': battery.soh,
        'temperature': battery.temperature,
        'cooling': battery.cooling,
        'running': battery.running
    })

@app.route('/api/start', methods=['POST'])
def start():
    battery.running = True
    return jsonify({'status': 'started'})

@app.route('/api/pause', methods=['POST'])
def pause():
    battery.running = False
    return jsonify({'status': 'paused'})

@app.route('/api/reset', methods=['POST'])
def reset():
    battery.running = False
    battery.reset()
    return jsonify({'status': 'reset'})

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🔋 EV BATTERY MANAGEMENT DASHBOARD")
    print("="*60)
    print("\n✓ Dashboard Starting...")
    print("✓ Simulation Engine Ready")
    print("\n📊 Open in Browser: http://localhost:5000")
    print("\n💡 Controls:")
    print("   - Click 'Start' to begin simulation")
    print("   - Watch live temperature and SOC")
    print("   - AI adjusts cooling automatically")
    print("\nPress Ctrl+C to stop the server\n")
    print("="*60 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000, use_reloader=False)