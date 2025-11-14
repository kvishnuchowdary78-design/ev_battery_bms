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
<html><head><title>Battery Dashboard</title>
<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.0/chart.umd.min.js"></script>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:Arial;background:linear-gradient(135deg,#667eea 0%,#764ba2 100%);color:#fff;padding:20px}
.container{max-width:1400px;margin:0 auto}
h1{text-align:center;margin-bottom:30px;font-size:36px}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:20px;margin-bottom:30px}
.card{background:rgba(255,255,255,0.1);backdrop-filter:blur(10px);padding:20px;border-radius:15px;text-align:center}
.card h3{font-size:14px;opacity:0.8;margin-bottom:10px}
.card .value{font-size:48px;font-weight:bold}
.controls{background:rgba(255,255,255,0.1);backdrop-filter:blur(10px);padding:20px;border-radius:15px;margin-bottom:20px;text-align:center}
button{background:#fff;color:#667eea;border:none;padding:15px 30px;border-radius:25px;font-size:16px;font-weight:bold;cursor:pointer;margin:5px}
button:hover{transform:scale(1.05)}
.chart-container{background:rgba(255,255,255,0.1);backdrop-filter:blur(10px);padding:20px;border-radius:15px}
</style></head><body>
<div class="container">
<h1>🔋 EV Battery Dashboard</h1>
<div class="cards">
<div class="card"><h3>State of Charge</h3><div class="value" id="soc">100%</div></div>
<div class="card"><h3>State of Health</h3><div class="value" id="soh">100%</div></div>
<div class="card"><h3>Temperature</h3><div class="value" id="temp">25°C</div></div>
<div class="card"><h3>Cooling Duty</h3><div class="value" id="cooling">0%</div></div>
</div>
<div class="controls">
<button onclick="startSim()">▶ Start</button>
<button onclick="pauseSim()">⏸ Pause</button>
<button onclick="resetSim()">↻ Reset</button>
</div>
<div class="chart-container"><canvas id="chart"></canvas></div>
</div>
<script>
const ctx=document.getElementById('chart').getContext('2d');
const chart=new Chart(ctx,{type:'line',data:{labels:[],datasets:[{label:'Temperature (°C)',data:[],borderColor:'#ff6b6b',tension:0.4},{label:'SOC (%)',data:[],borderColor:'#51cf66',tension:0.4}]},options:{responsive:true,plugins:{legend:{labels:{color:'white'}}},scales:{x:{ticks:{color:'white'}},y:{ticks:{color:'white'}}}}});
async function updateData(){
const res=await fetch('/api/state');
const data=await res.json();
document.getElementById('soc').textContent=data.soc.toFixed(1)+'%';
document.getElementById('soh').textContent=data.soh.toFixed(1)+'%';
document.getElementById('temp').textContent=data.temperature.toFixed(1)+'°C';
document.getElementById('cooling').textContent=data.cooling.toFixed(0)+'%';
const time=new Date().toLocaleTimeString();
chart.data.labels.push(time);
chart.data.datasets[0].data.push(data.temperature);
chart.data.datasets[1].data.push(data.soc);
if(chart.data.labels.length>30){
chart.data.labels.shift();
chart.data.datasets[0].data.shift();
chart.data.datasets[1].data.shift();
}
chart.update('none');
}
async function startSim(){await fetch('/api/start',{method:'POST'})}
async function pauseSim(){await fetch('/api/pause',{method:'POST'})}
async function resetSim(){await fetch('/api/reset',{method:'POST'});chart.data.labels=[];chart.data.datasets.forEach(d=>d.data=[]);chart.update()}
setInterval(updateData,1000);
updateData();
</script></body></html>'''

@app.route('/')
def index():
    return render_template_string(HTML)

@app.route('/api/state')
def get_state():
    return jsonify({'soc':battery.soc,'soh':battery.soh,'temperature':battery.temperature,'cooling':battery.cooling,'running':battery.running})

@app.route('/api/start',methods=['POST'])
def start():
    battery.running=True
    return jsonify({'status':'started'})

@app.route('/api/pause',methods=['POST'])
def pause():
    battery.running=False
    return jsonify({'status':'paused'})

@app.route('/api/reset',methods=['POST'])
def reset():
    battery.running=False
    battery.reset()
    return jsonify({'status':'reset'})

if __name__=='__main__':
    print("\n"+"="*60)
    print("🔋 BATTERY DASHBOARD")
    print("="*60)
    print("\n✓ Open: http://localhost:5000\n")
    print("="*60+"\n")
    app.run(debug=True,host='0.0.0.0',port=5000,use_reloader=False)