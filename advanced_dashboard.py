# advanced_dashboard.py - Production-Ready Battery Dashboard with Advanced Features

from flask import Flask, render_template_string, jsonify, send_file, request
from flask_cors import CORS
import numpy as np
import time
import threading
import json
from datetime import datetime
import csv
import io

app = Flask(__name__)
CORS(app)

class AdvancedBatterySystem:
    def __init__(self):
        self.soc = 100.0
        self.soh = 100.0
        self.temperature = 25.0
        self.cooling = 0.0
        self.voltage = 400.0
        self.current = 0.0
        self.power = 0.0
        self.energy_consumed = 0.0
        self.running = False
        self.manual_mode = False
        self.manual_cooling = 0
        self.drive_mode = 'normal'  # eco, normal, sport
        self.ambient_temp = 25.0
        self.cells = [[25.0 for _ in range(6)] for _ in range(6)]  # 6x6 cell grid
        self.history = []
        self.alerts = []
        self.total_cycles = 0
        self.distance_traveled = 0.0  # km
        self.efficiency = 0.0  # Wh/km
        
    def step(self):
        if not self.running:
            return
        
        # Drive mode effects
        discharge_rates = {'eco': 0.05, 'normal': 0.1, 'sport': 0.2}
        discharge_rate = discharge_rates[self.drive_mode]
        
        # Battery discharge
        self.soc -= discharge_rate + np.random.rand() * 0.05
        self.soc = max(0, self.soc)
        
        # Voltage changes with SOC
        self.voltage = 300 + (self.soc / 100) * 120  # 300V-420V range
        
        # Current based on discharge
        self.current = -(discharge_rate * 50 + np.random.randn() * 5)
        
        # Power calculation
        self.power = abs(self.voltage * self.current / 1000)  # kW
        
        # Energy consumed
        self.energy_consumed += self.power / 3600  # kWh
        
        # Distance traveled (rough estimate)
        speed = {'eco': 40, 'normal': 60, 'sport': 100}[self.drive_mode]
        self.distance_traveled += speed / 3600  # km
        
        # Efficiency
        if self.distance_traveled > 0:
            self.efficiency = (self.energy_consumed * 1000) / self.distance_traveled
        
        # Temperature dynamics
        heat_gen = (100 - self.soc) / 100 * 0.5
        drive_heat = discharge_rate * 2
        ambient_effect = (self.ambient_temp - self.temperature) * 0.01
        
        cooling_duty = self.manual_cooling if self.manual_mode else self.cooling
        cooling_effect = cooling_duty / 100 * 0.8
        
        self.temperature += heat_gen + drive_heat + ambient_effect - cooling_effect + np.random.randn() * 0.3
        self.temperature = np.clip(self.temperature, 15, 80)
        
        # Update cell temperatures (simulate hotspots)
        for i in range(6):
            for j in range(6):
                cell_variance = np.random.randn() * 2
                self.cells[i][j] = self.temperature + cell_variance
                self.cells[i][j] = np.clip(self.cells[i][j], 15, 80)
        
        # AI cooling decision
        if not self.manual_mode:
            max_cell_temp = max(max(row) for row in self.cells)
            if max_cell_temp > 50:
                self.cooling = 100
                self.add_alert('CRITICAL', f'Cell temperature critical: {max_cell_temp:.1f}°C')
            elif max_cell_temp > 45:
                self.cooling = 90
                self.add_alert('WARNING', f'High temperature detected: {max_cell_temp:.1f}°C')
            elif self.temperature > 40:
                self.cooling = 70
            elif self.temperature > 35:
                self.cooling = 50
            elif self.temperature > 30:
                self.cooling = 30
            else:
                self.cooling = 10
        
        # SOH degradation
        if self.temperature > 45:
            degradation = 0.002 * (self.temperature - 45)
            self.soh -= degradation
            if degradation > 0.005:
                self.add_alert('WARNING', f'Accelerated degradation detected')
        
        # Cycle counting
        if self.soc < 10:
            self.total_cycles += 0.01
        
        # Store history
        self.history.append({
            'timestamp': datetime.now().isoformat(),
            'soc': self.soc,
            'soh': self.soh,
            'temperature': self.temperature,
            'cooling': cooling_duty,
            'voltage': self.voltage,
            'current': self.current,
            'power': self.power,
            'distance': self.distance_traveled,
            'efficiency': self.efficiency
        })
        
        # Keep only last 1000 points
        if len(self.history) > 1000:
            self.history.pop(0)
        
        # Alerts for critical conditions
        if self.soc < 20 and self.soc > 19:
            self.add_alert('WARNING', 'Low battery: 20% remaining')
        if self.temperature > 60:
            self.add_alert('CRITICAL', 'Temperature exceeds safe limits!')
    
    def add_alert(self, level, message):
        alert = {
            'timestamp': datetime.now().strftime('%H:%M:%S'),
            'level': level,
            'message': message
        }
        self.alerts.append(alert)
        if len(self.alerts) > 50:
            self.alerts.pop(0)
    
    def reset(self):
        self.soc = 100.0
        self.soh = 100.0
        self.temperature = 25.0
        self.cooling = 0.0
        self.voltage = 400.0
        self.current = 0.0
        self.power = 0.0
        self.energy_consumed = 0.0
        self.distance_traveled = 0.0
        self.efficiency = 0.0
        self.history = []
        self.alerts = []
        self.cells = [[25.0 for _ in range(6)] for _ in range(6)]
        self.add_alert('INFO', 'System reset completed')

battery = AdvancedBatterySystem()

def simulation_thread():
    while True:
        battery.step()
        time.sleep(0.5)  # Faster updates

thread = threading.Thread(target=simulation_thread, daemon=True)
thread.start()

HTML = '''<!DOCTYPE html>
<html>
<head>
    <title>Advanced EV Battery Dashboard</title>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.0/chart.umd.min.js"></script>
    <script src="https://cdn.plot.ly/plotly-2.26.0.min.js"></script>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #1e3c72 0%, #2a5298 50%, #7e22ce 100%);
            color: white;
            padding: 20px;
            min-height: 100vh;
        }
        .container { max-width: 1600px; margin: 0 auto; }
        
        /* Header */
        .header {
            text-align: center;
            margin-bottom: 30px;
            background: rgba(255,255,255,0.1);
            backdrop-filter: blur(10px);
            padding: 20px;
            border-radius: 15px;
        }
        .header h1 { 
            font-size: 42px;
            margin-bottom: 10px;
            background: linear-gradient(90deg, #00ff87, #60efff);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .status-badge {
            display: inline-block;
            padding: 8px 20px;
            background: rgba(0,255,135,0.2);
            border: 2px solid #00ff87;
            border-radius: 20px;
            font-size: 14px;
            margin-top: 10px;
        }
        .pulse-dot {
            display: inline-block;
            width: 8px;
            height: 8px;
            background: #00ff87;
            border-radius: 50%;
            margin-right: 8px;
            animation: pulse 2s infinite;
        }
        @keyframes pulse {
            0%, 100% { opacity: 1; transform: scale(1); }
            50% { opacity: 0.5; transform: scale(1.2); }
        }
        
        /* Stats Grid */
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-bottom: 20px;
        }
        .stat-card {
            background: rgba(255,255,255,0.12);
            backdrop-filter: blur(10px);
            padding: 20px;
            border-radius: 12px;
            border: 1px solid rgba(255,255,255,0.2);
            transition: all 0.3s;
        }
        .stat-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 10px 30px rgba(0,255,135,0.3);
        }
        .stat-label {
            font-size: 12px;
            opacity: 0.8;
            text-transform: uppercase;
            letter-spacing: 1px;
            margin-bottom: 10px;
        }
        .stat-value {
            font-size: 36px;
            font-weight: bold;
            line-height: 1;
        }
        .stat-unit {
            font-size: 18px;
            opacity: 0.7;
            margin-left: 5px;
        }
        .stat-subtext {
            font-size: 11px;
            opacity: 0.6;
            margin-top: 5px;
        }
        
        /* Progress Bars */
        .progress-bar {
            width: 100%;
            height: 6px;
            background: rgba(255,255,255,0.2);
            border-radius: 10px;
            margin-top: 10px;
            overflow: hidden;
        }
        .progress-fill {
            height: 100%;
            background: linear-gradient(90deg, #00ff87, #60efff);
            border-radius: 10px;
            transition: width 0.5s ease;
        }
        
        /* Control Panel */
        .control-panel {
            background: rgba(255,255,255,0.12);
            backdrop-filter: blur(10px);
            padding: 25px;
            border-radius: 15px;
            margin-bottom: 20px;
            border: 1px solid rgba(255,255,255,0.2);
        }
        .control-section {
            margin-bottom: 20px;
        }
        .control-section:last-child {
            margin-bottom: 0;
        }
        .control-label {
            font-size: 14px;
            margin-bottom: 10px;
            display: block;
            opacity: 0.9;
        }
        
        /* Buttons */
        .btn {
            background: linear-gradient(135deg, #00ff87, #60efff);
            color: #000;
            border: none;
            padding: 12px 30px;
            border-radius: 25px;
            font-size: 15px;
            font-weight: bold;
            cursor: pointer;
            margin: 5px;
            transition: all 0.3s;
            box-shadow: 0 4px 15px rgba(0,255,135,0.3);
        }
        .btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(0,255,135,0.5);
        }
        .btn:active {
            transform: translateY(0);
        }
        .btn-secondary {
            background: rgba(255,255,255,0.2);
            color: #fff;
        }
        .btn-danger {
            background: linear-gradient(135deg, #ff006e, #ff4500);
            color: #fff;
        }
        
        /* Sliders */
        .slider {
            width: 100%;
            height: 6px;
            border-radius: 5px;
            background: rgba(255,255,255,0.2);
            outline: none;
            -webkit-appearance: none;
        }
        .slider::-webkit-slider-thumb {
            -webkit-appearance: none;
            width: 18px;
            height: 18px;
            border-radius: 50%;
            background: linear-gradient(135deg, #00ff87, #60efff);
            cursor: pointer;
            box-shadow: 0 2px 10px rgba(0,255,135,0.5);
        }
        
        /* Radio Buttons */
        .radio-group {
            display: flex;
            gap: 10px;
        }
        .radio-btn {
            flex: 1;
            padding: 10px;
            background: rgba(255,255,255,0.1);
            border: 2px solid rgba(255,255,255,0.2);
            border-radius: 10px;
            cursor: pointer;
            text-align: center;
            transition: all 0.3s;
        }
        .radio-btn:hover {
            background: rgba(255,255,255,0.15);
        }
        .radio-btn.active {
            background: linear-gradient(135deg, #00ff87, #60efff);
            color: #000;
            border-color: #00ff87;
        }
        
        /* Charts */
        .chart-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(500px, 1fr));
            gap: 20px;
            margin-bottom: 20px;
        }
        .chart-container {
            background: rgba(255,255,255,0.12);
            backdrop-filter: blur(10px);
            padding: 20px;
            border-radius: 15px;
            border: 1px solid rgba(255,255,255,0.2);
        }
        .chart-title {
            font-size: 16px;
            margin-bottom: 15px;
            text-align: center;
            opacity: 0.9;
        }
        canvas {
            max-height: 300px;
        }
        
        /* Thermal Map */
        #thermalMap {
            height: 350px;
        }
        
        /* Alerts */
        .alerts-container {
            background: rgba(255,255,255,0.12);
            backdrop-filter: blur(10px);
            padding: 20px;
            border-radius: 15px;
            border: 1px solid rgba(255,255,255,0.2);
            max-height: 250px;
            overflow-y: auto;
        }
        .alert-item {
            padding: 10px;
            margin-bottom: 8px;
            border-radius: 8px;
            font-size: 13px;
            animation: slideIn 0.3s ease;
        }
        @keyframes slideIn {
            from { opacity: 0; transform: translateX(-20px); }
            to { opacity: 1; transform: translateX(0); }
        }
        .alert-INFO {
            background: rgba(96,239,255,0.2);
            border-left: 4px solid #60efff;
        }
        .alert-WARNING {
            background: rgba(255,170,0,0.2);
            border-left: 4px solid #ffaa00;
        }
        .alert-CRITICAL {
            background: rgba(255,0,110,0.2);
            border-left: 4px solid #ff006e;
        }
        .alert-time {
            opacity: 0.7;
            font-size: 11px;
        }
        
        /* Responsive */
        @media (max-width: 768px) {
            .stats-grid {
                grid-template-columns: repeat(2, 1fr);
            }
            .chart-grid {
                grid-template-columns: 1fr;
            }
            .header h1 {
                font-size: 28px;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <!-- Header -->
        <div class="header">
            <h1>⚡ Advanced EV Battery Management System</h1>
            <div class="status-badge">
                <span class="pulse-dot"></span>
                <span id="system-status">System Online</span>
            </div>
        </div>
        
        <!-- Main Stats -->
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-label">State of Charge</div>
                <div>
                    <span class="stat-value" id="soc">100.0</span>
                    <span class="stat-unit">%</span>
                </div>
                <div class="progress-bar">
                    <div class="progress-fill" id="soc-bar" style="width: 100%"></div>
                </div>
                <div class="stat-subtext">Range: <span id="range">420</span> km</div>
            </div>
            
            <div class="stat-card">
                <div class="stat-label">State of Health</div>
                <div>
                    <span class="stat-value" id="soh">100.0</span>
                    <span class="stat-unit">%</span>
                </div>
                <div class="progress-bar">
                    <div class="progress-fill" id="soh-bar" style="width: 100%"></div>
                </div>
                <div class="stat-subtext">Cycles: <span id="cycles">0</span></div>
            </div>
            
            <div class="stat-card">
                <div class="stat-label">Battery Temperature</div>
                <div>
                    <span class="stat-value" id="temp">25.0</span>
                    <span class="stat-unit">°C</span>
                </div>
                <div class="stat-subtext">Max Cell: <span id="max-cell-temp">25.0</span>°C</div>
            </div>
            
            <div class="stat-card">
                <div class="stat-label">Cooling System</div>
                <div>
                    <span class="stat-value" id="cooling">0</span>
                    <span class="stat-unit">%</span>
                </div>
                <div class="progress-bar">
                    <div class="progress-fill" id="cooling-bar" style="width: 0%; background: linear-gradient(90deg, #4dabf7, #228be6)"></div>
                </div>
                <div class="stat-subtext" id="cooling-mode">Auto Mode</div>
            </div>
            
            <div class="stat-card">
                <div class="stat-label">Voltage</div>
                <div>
                    <span class="stat-value" id="voltage">400</span>
                    <span class="stat-unit">V</span>
                </div>
            </div>
            
            <div class="stat-card">
                <div class="stat-label">Current</div>
                <div>
                    <span class="stat-value" id="current">0.0</span>
                    <span class="stat-unit">A</span>
                </div>
            </div>
            
            <div class="stat-card">
                <div class="stat-label">Power</div>
                <div>
                    <span class="stat-value" id="power">0.0</span>
                    <span class="stat-unit">kW</span>
                </div>
            </div>
            
            <div class="stat-card">
                <div class="stat-label">Efficiency</div>
                <div>
                    <span class="stat-value" id="efficiency">0</span>
                    <span class="stat-unit">Wh/km</span>
                </div>
                <div class="stat-subtext">Distance: <span id="distance">0.0</span> km</div>
            </div>
        </div>
        
        <!-- Control Panel -->
        <div class="control-panel">
            <div class="control-section">
                <div class="control-label">Simulation Controls</div>
                <button class="btn" onclick="startSim()">▶ Start</button>
                <button class="btn btn-secondary" onclick="pauseSim()">⏸ Pause</button>
                <button class="btn btn-danger" onclick="resetSim()">↻ Reset</button>
                <button class="btn btn-secondary" onclick="exportData()">💾 Export Data</button>
            </div>
            
            <div class="control-section">
                <div class="control-label">Drive Mode</div>
                <div class="radio-group">
                    <div class="radio-btn" onclick="setDriveMode('eco')">🌱 Eco</div>
                    <div class="radio-btn active" onclick="setDriveMode('normal')">🚗 Normal</div>
                    <div class="radio-btn" onclick="setDriveMode('sport')">🏎️ Sport</div>
                </div>
            </div>
            
            <div class="control-section">
                <div class="control-label">Manual Cooling Override: <span id="manual-val">0</span>%</div>
                <input type="range" min="0" max="100" value="0" class="slider" id="manual-slider" oninput="setManualCooling(this.value)">
            </div>
            
            <div class="control-section">
                <div class="control-label">Ambient Temperature: <span id="ambient-val">25</span>°C</div>
                <input type="range" min="-10" max="45" value="25" class="slider" id="ambient-slider" oninput="setAmbientTemp(this.value)">
            </div>
        </div>
        
        <!-- Charts -->
        <div class="chart-grid">
            <div class="chart-container">
                <div class="chart-title">Real-Time Monitoring</div>
                <canvas id="realtimeChart"></canvas>
            </div>
            
            <div class="chart-container">
                <div class="chart-title">Power & Efficiency</div>
                <canvas id="powerChart"></canvas>
            </div>
        </div>
        
        <div class="chart-grid">
            <div class="chart-container">
                <div class="chart-title">Cell Temperature Distribution (Heatmap)</div>
                <div id="thermalMap"></div>
            </div>
            
            <div class="chart-container">
                <div class="chart-title">System Alerts</div>
                <div class="alerts-container" id="alerts"></div>
            </div>
        </div>
    </div>
    
    <script>
        // Initialize charts
        const realtimeChart = new Chart(document.getElementById('realtimeChart'), {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    label: 'Temperature (°C)',
                    data: [],
                    borderColor: '#ff6b6b',
                    backgroundColor: 'rgba(255,107,107,0.1)',
                    tension: 0.4,
                    borderWidth: 2
                }, {
                    label: 'SOC (%)',
                    data: [],
                    borderColor: '#00ff87',
                    backgroundColor: 'rgba(0,255,135,0.1)',
                    tension: 0.4,
                    borderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: { legend: { labels: { color: 'white' } } },
                scales: {
                    x: { ticks: { color: 'white' }, grid: { color: 'rgba(255,255,255,0.1)' } },
                    y: { ticks: { color: 'white' }, grid: { color: 'rgba(255,255,255,0.1)' } }
                }
            }
        });
        
        const powerChart = new Chart(document.getElementById('powerChart'), {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    label: 'Power (kW)',
                    data: [],
                    borderColor: '#60efff',
                    backgroundColor: 'rgba(96,239,255,0.1)',
                    tension: 0.4,
                    borderWidth: 2,
                    yAxisID: 'y'
                }, {
                    label: 'Efficiency (Wh/km)',
                    data: [],
                    borderColor: '#ffaa00',
                    backgroundColor: 'rgba(255,170,0,0.1)',
                    tension: 0.4,
                    borderWidth: 2,
                    yAxisID: 'y1'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: { legend: { labels: { color: 'white' } } },
                scales: {
                    x: { ticks: { color: 'white' }, grid: { color: 'rgba(255,255,255,0.1)' } },
                    y: { type: 'linear', position: 'left', ticks: { color: 'white' }, grid: { color: 'rgba(255,255,255,0.1)' } },
                    y1: { type: 'linear', position: 'right', ticks: { color: 'white' }, grid: { display: false } }
                }
            }
        });
        
        async function updateData() {
            try {
                const res = await fetch('/api/state');
                const data = await res.json();
                
                // Update stats
                document.getElementById('soc').textContent = data.soc.toFixed(1);
                document.getElementById('soh').textContent = data.soh.toFixed(1);
                document.getElementById('temp').textContent = data.temperature.toFixed(1);
                document.getElementById('cooling').textContent = data.cooling.toFixed(0);
                document.getElementById('voltage').textContent = data.voltage.toFixed(0);
                document.getElementById('current').textContent = data.current.toFixed(1);
                document.getElementById('power').textContent = data.power.toFixed(1);
                document.getElementById('efficiency').textContent = data.efficiency.toFixed(0);
                document.getElementById('distance').textContent = data.distance.toFixed(1);
                document.getElementById('cycles').textContent = data.cycles.toFixed(1);
                document.getElementById('range').textContent = (data.soc * 4.2).toFixed(0);
                document.getElementById('max-cell-temp').textContent = data.max_cell_temp.toFixed(1);
                
                // Progress bars
                document.getElementById('soc-bar').style.width = data.soc + '%';
                document.getElementById('soh-bar').style.width = data.soh + '%';
                document.getElementById('cooling-bar').style.width = data.cooling + '%';
                
                // Mode indicator
                document.getElementById('cooling-mode').textContent = data.manual_mode ? 'Manual Mode' : 'Auto Mode';
                
                // Charts
                const time = new Date().toLocaleTimeString();
                realtimeChart.data.labels.push(time);
                realtimeChart.data.datasets[0].data.push(data.temperature);
                realtimeChart.data.datasets[1].data.push(data.soc);
                
                powerChart.data.labels.push(time);
                powerChart.data.datasets[0].data.push(data.power);
                powerChart.data.datasets[1].data.push(data.efficiency);
                
                if (realtimeChart.data.labels.length > 30) {
                    realtimeChart.data.labels.shift();
                    realtimeChart.data.datasets.forEach(d => d.data.shift());
                    powerChart.data.labels.shift();
                    powerChart.data.datasets.forEach(d => d.data.shift());
                }
                
                realtimeChart.update('none');
                powerChart.update('none');
                
                // Thermal map
                updateThermalMap(data.cells);
                
                // Alerts
                updateAlerts();
                
            } catch (error) {
                console.error('Error:', error);
            }
        }
        
        function updateThermalMap(cells) {
            const data = [{
                z: cells,
                type: 'heatmap',
                colorscale: [
                    [0, '#00ff87'],
                    [0.5, '#ffaa00'],
                    [1, '#ff006e']
                ],
                showscale: true
            }];
            
            const layout = {
                paper_bgcolor: 'rgba(0,0,0,0)',
                plot_bgcolor: 'rgba(0,0,0,0)',
                font: { color: 'white' },
                margin: { t: 10, b: 40, l: 40, r: 40 },
                xaxis: { title: 'Cell Column', color: 'white' },
                yaxis: { title: 'Cell Row', color: 'white' }
            };
            
            Plotly.newPlot('thermalMap', data, layout, {displayModeBar: false});
        }
        
        async function updateAlerts() {
            const res = await fetch('/api/alerts');
            const alerts = await res.json();
            
            const container = document.getElementById('alerts');
            container.innerHTML = '';
            
            alerts.reverse().forEach(alert => {
                const div = document.createElement('div');
                div.className = `alert-item alert-${alert.level}`;
                div.innerHTML = `
                    <div class="alert-time">${alert.timestamp}</div>
                    <div><strong>${alert.level}:</strong> ${alert.message}</div>
                `;
                container.appendChild(div);
            });
        }
        
        async function startSim() {
            await fetch('/api/start', { method: 'POST' });
            document.getElementById('system-status').textContent = 'Simulation Running';
        }
        
        async function pauseSim() {
            await fetch('/api/pause', { method: 'POST' });
            document.getElementById('system-status').textContent = 'Simulation Paused';
        }
        
        async function resetSim() {
            await fetch('/api/reset', { method: 'POST' });
            realtimeChart.data.labels = [];
            realtimeChart.data.datasets.forEach(d => d.data = []);
            powerChart.data.labels = [];
            powerChart.data.datasets.forEach(d => d.data = []);
            realtimeChart.update();
            powerChart.update();
            document.getElementById('system-status').textContent = 'System Reset';
        }
        
        async function setDriveMode(mode) {
            await fetch('/api/drive_mode', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ mode: mode })
            });
            
            document.querySelectorAll('.radio-btn').forEach(btn => {
                btn.classList.remove('active');
            });
            event.target.classList.add('active');
        }
        
        async function setManualCooling(value) {
            document.getElementById('manual-val').textContent = value;
            await fetch('/api/manual_cooling', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ value: parseFloat(value) })
            });
        }
        
        async function setAmbientTemp(value) {
            document.getElementById('ambient-val').textContent = value;
            await fetch('/api/ambient_temp', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ value: parseFloat(value) })
            });
        }
        
        async function exportData() {
            window.location.href = '/api/export';
        }
        
        setInterval(updateData, 500);
        updateData();
    </script>
</body>
</html>'''

@app.route('/')
def index():
    return render_template_string(HTML)

@app.route('/api/state')
def get_state():
    max_cell_temp = max(max(row) for row in battery.cells)
    return jsonify({
        'soc': battery.soc,
        'soh': battery.soh,
        'temperature': battery.temperature,
        'cooling': battery.cooling if not battery.manual_mode else battery.manual_cooling,
        'voltage': battery.voltage,
        'current': battery.current,
        'power': battery.power,
        'efficiency': battery.efficiency,
        'distance': battery.distance_traveled,
        'cycles': battery.total_cycles,
        'cells': battery.cells,
        'max_cell_temp': max_cell_temp,
        'running': battery.running,
        'manual_mode': battery.manual_mode,
        'drive_mode': battery.drive_mode
    })

@app.route('/api/alerts')
def get_alerts():
    return jsonify(battery.alerts)

@app.route('/api/start', methods=['POST'])
def start():
    battery.running = True
    battery.add_alert('INFO', 'Simulation started')
    return jsonify({'status': 'started'})

@app.route('/api/pause', methods=['POST'])
def pause():
    battery.running = False
    battery.add_alert('INFO', 'Simulation paused')
    return jsonify({'status': 'paused'})

@app.route('/api/reset', methods=['POST'])
def reset():
    battery.running = False
    battery.reset()
    return jsonify({'status': 'reset'})

@app.route('/api/drive_mode', methods=['POST'])
def set_drive_mode():
    data = request.json
    battery.drive_mode = data['mode']
    battery.add_alert('INFO', f'Drive mode changed to {data["mode"].upper()}')
    return jsonify({'status': 'ok'})

@app.route('/api/manual_cooling', methods=['POST'])
def set_manual_cooling():
    data = request.json
    value = data['value']
    battery.manual_cooling = value
    battery.manual_mode = value > 0
    if battery.manual_mode:
        battery.add_alert('INFO', f'Manual cooling set to {value:.0f}%')
    else:
        battery.add_alert('INFO', 'Switched to auto cooling mode')
    return jsonify({'status': 'ok'})

@app.route('/api/ambient_temp', methods=['POST'])
def set_ambient_temp():
    data = request.json
    battery.ambient_temp = data['value']
    battery.add_alert('INFO', f'Ambient temperature set to {data["value"]:.0f}°C')
    return jsonify({'status': 'ok'})

@app.route('/api/export')
def export_data():
    """Export historical data as CSV"""
    if not battery.history:
        return jsonify({'error': 'No data to export'}), 400
    
    # Create CSV in memory
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=battery.history[0].keys())
    writer.writeheader()
    writer.writerows(battery.history)
    
    # Create file-like object
    mem = io.BytesIO()
    mem.write(output.getvalue().encode('utf-8'))
    mem.seek(0)
    output.close()
    
    return send_file(
        mem,
        mimetype='text/csv',
        as_attachment=True,
        download_name=f'battery_data_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
    )

@app.route('/api/statistics')
def get_statistics():
    """Get statistical summary"""
    if not battery.history:
        return jsonify({})
    
    temps = [h['temperature'] for h in battery.history]
    socs = [h['soc'] for h in battery.history]
    
    return jsonify({
        'avg_temperature': np.mean(temps),
        'max_temperature': np.max(temps),
        'min_temperature': np.min(temps),
        'avg_soc': np.mean(socs),
        'total_energy': battery.energy_consumed,
        'total_distance': battery.distance_traveled,
        'avg_efficiency': battery.efficiency,
        'total_cycles': battery.total_cycles,
        'current_soh': battery.soh
    })

if __name__ == '__main__':
    print("\n" + "="*70)
    print("⚡ ADVANCED EV BATTERY MANAGEMENT DASHBOARD")
    print("="*70)
    print("\n✓ Starting Advanced Features:")
    print("  • Real-time thermal monitoring with 6x6 cell heatmap")
    print("  • Multiple drive modes (Eco, Normal, Sport)")
    print("  • Manual cooling override control")
    print("  • Ambient temperature simulation")
    print("  • Power & efficiency tracking")
    print("  • System alerts and notifications")
    print("  • CSV data export functionality")
    print("  • Advanced analytics and statistics")
    print("\n📊 Dashboard URL: http://localhost:5000")
    print("\n💡 Quick Start:")
    print("  1. Open the URL in your browser")
    print("  2. Click 'Start' to begin simulation")
    print("  3. Try different drive modes")
    print("  4. Adjust manual cooling and ambient temperature")
    print("  5. Export data for analysis")
    print("\nPress Ctrl+C to stop the server\n")
    print("="*70 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000, use_reloader=False)