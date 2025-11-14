# src/dashboard.py
import torch
import numpy as np
from train_lstm import BatteryLSTM
from stable_baselines3 import SAC
from rl_environment import BatteryThermalEnv
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import pickle

class BatteryMonitoringDashboard:
    def __init__(self):
        # Load models
        print("Loading models...")
        
        # LSTM model
        self.lstm_model = BatteryLSTM(input_size=8, hidden_size=64, num_layers=2)
        self.lstm_model.load_state_dict(torch.load('models/lstm_best.pth'))
        self.lstm_model.eval()
        
        # RL model
        self.rl_model = SAC.load("models/sac_battery_final")
        
        # Scaler
        with open('data/processed/scaler.pkl', 'rb') as f:
            self.scaler = pickle.load(f)
        
        # Environment
        self.env = BatteryThermalEnv()
        
        print("✓ Models loaded\n")
    
    def run_live_simulation(self, steps=500):
        """Run real-time simulation with visualization"""
        
        obs, _ = self.env.reset()
        
        # Data storage
        history = {
            'soc': [], 'soh': [], 'temp': [], 
            'action': [], 'reward': []
        }
        
        print("Starting live simulation...")
        print("Close the plot window to stop.\n")
        
        # Create figure
        fig, axes = plt.subplots(3, 1, figsize=(12, 10))
        fig.suptitle('Live Battery Monitoring Dashboard', fontsize=16, fontweight='bold')
        
        def update(frame):
            nonlocal obs
            
            # Get action from RL agent
            action, _ = self.rl_model.predict(obs, deterministic=True)
            
            # Step environment
            obs, reward, terminated, truncated, _ = self.env.step(action)
            
            # Store data
            history['soc'].append(obs[0])
            history['soh'].append(obs[1])
            history['temp'].append(obs[2])
            history['action'].append(action[0])
            history['reward'].append(reward)
            
            # Clear axes
            for ax in axes:
                ax.clear()
            
            # Plot 1: SOC and SOH
            ax1 = axes[0]
            ax1.plot(history['soc'], label='SOC', color='blue', linewidth=2)
            ax1_twin = ax1.twinx()
            ax1_twin.plot(history['soh'], label='SOH', color='green', linewidth=2)
            ax1.set_ylabel('SOC (%)', color='blue')
            ax1_twin.set_ylabel('SOH (%)', color='green')
            ax1.set_title('State of Charge & Health')
            ax1.grid(True, alpha=0.3)
            ax1.legend(loc='upper left')
            ax1_twin.legend(loc='upper right')
            
            # Plot 2: Temperature
            ax2 = axes[1]
            ax2.plot(history['temp'], color='red', linewidth=2)
            ax2.axhline(y=40, color='orange', linestyle='--', alpha=0.5, label='Warning')
            ax2.axhline(y=60, color='darkred', linestyle='--', alpha=0.5, label='Critical')
            ax2.set_ylabel('Temperature (°C)')
            ax2.set_title('Battery Temperature')
            ax2.legend()
            ax2.grid(True, alpha=0.3)
            
            # Plot 3: Cooling action
            ax3 = axes[2]
            ax3.plot(history['action'], color='cyan', linewidth=2)
            ax3.fill_between(range(len(history['action'])), history['action'], 
                            alpha=0.3, color='cyan')
            ax3.set_xlabel('Time Steps')
            ax3.set_ylabel('Cooling Duty (%)')
            ax3.set_title('Active Cooling Strategy')
            ax3.grid(True, alpha=0.3)
            
            # Add current values as text
            current_text = f"Current Values:\n"
            current_text += f"SOC: {obs[0]:.1f}% | SOH: {obs[1]:.2f}% | "
            current_text += f"Temp: {obs[2]:.1f}°C | Cooling: {action[0]:.1f}%"
            fig.text(0.5, 0.02, current_text, ha='center', fontsize=11, 
                    bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
            
            if terminated or truncated:
                print("\nSimulation ended!")
                plt.close()
        
        # Animate
        anim = FuncAnimation(fig, update, frames=steps, interval=50, repeat=False)
        plt.tight_layout(rect=[0, 0.03, 1, 0.96])
        plt.show()
        
        return history

def main():
    print("="*60)
    print("BATTERY MONITORING DASHBOARD")
    print("="*60)
    print("\nInitializing dashboard...")
    
    dashboard = BatteryMonitoringDashboard()
    
    print("\nStarting live simulation...")
    print("The dashboard will show real-time battery management.")
    print("\n" + "="*60)
    
    history = dashboard.run_live_simulation(steps=500)
    
    print("\n✓ Dashboard session complete!")

if __name__ == "__main__":
    main()