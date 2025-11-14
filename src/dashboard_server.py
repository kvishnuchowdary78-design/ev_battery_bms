# src/dashboard_server.py - Flask Backend for Web Dashboard

from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import torch
import numpy as np
import pickle
from stable_baselines3 import SAC
from train_lstm import BatteryLSTM
from rl_environment import BatteryThermalEnv
import threading
import time

app = Flask(__name__)
CORS(app)

# Global state
class BatterySystem:
    def __init__(self):
        self.load_models()
        self.env = BatteryThermalEnv()
        self.obs, _ = self.env.reset()
        self.running = False
        self.manual_mode = False
        self.manual_cooling = 0
        self.history = {
            'time': [],
            'soc': [],
            'soh': [],
            'temperature': [],
            'cooling': [],
            'predicted_temp': []
        }
        
    def load_models(self):
        """Load trained models"""
        print("Loading models...")
        
        # LSTM model
        try:
            self.lstm_model = BatteryLSTM(input_size=8, hidden_size=64, num_layers=2)
            self.lstm_model.load_state_dict(torch.load('models/lstm_best.pth'))
            self.lstm_model.eval()
            print("✓ LSTM model loaded")
        except:
            print("⚠ LSTM model not found, using dummy predictions")
            self.lstm_model = None
        
        # RL model
        try:
            self.rl_model = SAC.load("models/sac_battery_final")
            print("✓ RL model loaded")
        except:
            print("⚠ RL model not found, using rule-based controller")
            self.rl_model = None
        
        # Scaler
        try:
            with open('data/processed/scaler.pkl', 'rb') as f:
                self.scaler = pickle.load(f)
            print("✓ Scaler loaded")
        except:
            print("⚠ Scaler not found")
            self.scaler = None
    
    def get_cooling_action(self):
        """Get cooling action from RL agent or rule-based"""
        if self.manual_mode:
            return np.array([self.manual_cooling])
        
        if self.rl_model:
            action, _ = self.rl_model.predict(self.obs, deterministic=True)
            return action
        else:
            # Rule-based fallback
            temp = self.obs[2]
            if temp > 45:
                return np.array([90.0])
            elif temp > 38:
                return np.array([60.0])
            elif temp > 32:
                return np.array([30.0])
            else:
                return np.array([10.0])
    
    def step(self):
        """Execute one simulation step"""
        action = self.get_cooling_action()
        self.obs, reward, terminated, truncated, _ = self.env.step(action)
        
        # Store history
        current_time = time.strftime("%H:%M:%S")
        self.history['time'].append(current_time)
        self.history['soc'].append(float(self.obs[0]))
        self.history['soh'].append(float(self.obs[1]))
        self.history['temperature'].append(float(self.obs[2]))
        self.history['cooling'].append(float(action[0]))
        self.history['predicted_temp'].append(float(self.obs[3]))
        
        # Keep only last 100 points
        for key in self.history:
            if len(self.history[key]) > 100:
                self.history[key].pop(0)
        
        # Reset if terminated
        if terminated or truncated:
            self.obs, _ = self.env.reset()
        
        return {
            'soc': float(self.obs[0]),
            'soh': float(self.obs[1]),
            'temperature': float(self.obs[2]),
            'predicted_temp': float(self.obs[3]),
            'cooling': float(action[0]),
            'delta_t': float(self.obs[4]),
            'reward': float(reward)
        }
    
    def reset(self):
        """Reset the environment"""
        self.obs, _ = self.env.reset()
        self.history = {k: [] for k in self.history}
        return self.get_state()
    
    def get_state(self):
        """Get current state"""
        action = self.get_cooling_action()
        return {
            'soc': float(self.obs[0]),
            'soh': float(self.obs[1]),
            'temperature': float(self.obs[2]),
            'predicted_temp': float(self.obs[3]),
            'cooling': float(action[0]),
            'delta_t': float(self.obs[4]),
            'running': self.running,
            'manual_mode': self.manual_mode
        }

# Initialize system
battery_system = BatterySystem()

# Background simulation thread
def simulation_loop():
    while True:
        if battery_system.running:
            battery_system.step()
        time.sleep(1)  # Update every second

# Start background thread
sim_thread = threading.Thread(target=simulation_loop, daemon=True)
sim_thread.start()

# Routes
@app.route('/')
def index():
    """Serve the dashboard HTML"""
    return render_template('dashboard.html')

@app.route('/api/state')
def get_state():
    """Get current battery state"""
    return jsonify(battery_system.get_state())

@app.route('/api/history')
def get_history():
    """Get historical data"""
    return jsonify(battery_system.history)

@app.route('/api/start', methods=['POST'])
def start_simulation():
    """Start simulation"""
    battery_system.running = True
    return jsonify({'status': 'started'})

@app.route('/api/pause', methods=['POST'])
def pause_simulation():
    """Pause simulation"""
    battery_system.running = False
    return jsonify({'status': 'paused'})

@app.route('/api/reset', methods=['POST'])
def reset_simulation():
    """Reset simulation"""
    battery_system.running = False
    state = battery_system.reset()
    return jsonify({'status': 'reset', 'state': state})

@app.route('/api/manual_cooling', methods=['POST'])
def set_manual_cooling():
    """Set manual cooling override"""
    data = request.json
    battery_system.manual_cooling = float(data.get('value', 0))
    battery_system.manual_mode = float(data.get('value', 0)) > 0
    return jsonify({'status': 'ok', 'value': battery_system.manual_cooling})

@app.route('/api/predict', methods=['POST'])
def predict_soc_soh():
    """Predict SOC/SOH using LSTM"""
    if battery_system.lstm_model is None:
        return jsonify({'error': 'LSTM model not loaded'}), 400
    
    data = request.json
    sequence = np.array(data['sequence'])  # Shape: (seq_len, features)
    
    # Normalize
    if battery_system.scaler:
        sequence = battery_system.scaler.transform(sequence)
    
    # Predict
    with torch.no_grad():
        input_tensor = torch.FloatTensor(sequence).unsqueeze(0)  # Add batch dim
        prediction = battery_system.lstm_model(input_tensor)
        soc_pred, soh_pred = prediction[0].numpy()
    
    return jsonify({
        'soc_predicted': float(soc_pred),
        'soh_predicted': float(soh_pred)
    })

@app.route('/api/thermal_map')
def get_thermal_map():
    """Generate thermal heatmap data"""
    temp = battery_system.obs[2]
    cells = 6
    
    # Generate simulated cell temperatures
    thermal_data = []
    for i in range(cells):
        row = []
        for j in range(cells):
            cell_temp = temp + np.random.normal(0, 2)
            row.append(float(cell_temp))
        thermal_data.append(row)
    
    return jsonify({'thermal_data': thermal_data})

@app.route('/api/metrics')
def get_metrics():
    """Get system metrics"""
    if len(battery_system.history['soc']) > 0:
        avg_temp = np.mean(battery_system.history['temperature'][-20:])
        avg_cooling = np.mean(battery_system.history['cooling'][-20:])
        soc_degradation = battery_system.history['soc'][0] - battery_system.history['soc'][-1] if len(battery_system.history['soc']) > 1 else 0
    else:
        avg_temp = 25.0
        avg_cooling = 0.0
        soc_degradation = 0.0
    
    return jsonify({
        'average_temperature': float(avg_temp),
        'average_cooling': float(avg_cooling),
        'soc_degradation': float(soc_degradation),
        'total_steps': len(battery_system.history['time'])
    })

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🔋 EV BATTERY DASHBOARD SERVER")
    print("="*60)
    print("\n✓ Server starting...")
    print("✓ Models loaded")
    print("\n📊 Dashboard URL: http://localhost:5000")
    print("\nPress Ctrl+C to stop the server\n")
    print("="*60 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000, use_reloader=False)