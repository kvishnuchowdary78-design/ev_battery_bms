# src/evaluate_system.py
import numpy as np
import matplotlib.pyplot as plt
from stable_baselines3 import SAC
from rl_environment import BatteryThermalEnv

def rule_based_controller(temperature, threshold=40):
    """Simple baseline controller"""
    if temperature > threshold:
        return np.array([100.0])  # Full cooling
    elif temperature > 35:
        return np.array([50.0])   # Half cooling
    else:
        return np.array([0.0])    # No cooling

def evaluate_controllers(num_episodes=5):
    """Compare RL agent vs Rule-Based controller"""
    
    # Load trained RL agent
    print("Loading trained RL agent...")
    rl_model = SAC.load("models/sac_battery_final")
    print("✓ RL agent loaded\n")
    
    results = {
        'RL': {'rewards': [], 'temps': [], 'actions': [], 'soh': []},
        'RuleBased': {'rewards': [], 'temps': [], 'actions': [], 'soh': []}
    }
    
    for controller_name in ['RL', 'RuleBased']:
        print(f"\nEvaluating {controller_name} Controller...")
        env = BatteryThermalEnv()
        
        for episode in range(num_episodes):
            obs, _ = env.reset()
            episode_reward = 0
            temps, actions, sohs = [], [], []
            
            for step in range(1000):
                if controller_name == 'RL':
                    action, _ = rl_model.predict(obs, deterministic=True)
                else:
                    action = rule_based_controller(obs[2])
                
                obs, reward, terminated, truncated, _ = env.step(action)
                
                episode_reward += reward
                temps.append(obs[2])
                actions.append(action[0])
                sohs.append(obs[1])
                
                if terminated or truncated:
                    break
            
            results[controller_name]['rewards'].append(episode_reward)
            results[controller_name]['temps'].append(temps)
            results[controller_name]['actions'].append(actions)
            results[controller_name]['soh'].append(sohs)
            
            print(f"  Episode {episode+1}: Reward={episode_reward:.2f}, "
                  f"Final Temp={temps[-1]:.2f}°C, Final SOH={sohs[-1]:.2f}%")
    
    return results

def plot_comparison(results):
    """Create comprehensive comparison plots"""
    
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    
    # Plot 1: Temperature over time
    ax = axes[0, 0]
    ax.plot(results['RL']['temps'][0], label='RL Controller', linewidth=2)
    ax.plot(results['RuleBased']['temps'][0], label='Rule-Based', linewidth=2, alpha=0.7)
    ax.axhline(y=40, color='orange', linestyle='--', label='Warning (40°C)')
    ax.axhline(y=60, color='red', linestyle='--', label='Critical (60°C)')
    ax.set_xlabel('Time Steps')
    ax.set_ylabel('Temperature (°C)')
    ax.set_title('Temperature Control Comparison')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    # Plot 2: Cooling actions
    ax = axes[0, 1]
    ax.plot(results['RL']['actions'][0], label='RL Controller', linewidth=2)
    ax.plot(results['RuleBased']['actions'][0], label='Rule-Based', linewidth=2, alpha=0.7)
    ax.set_xlabel('Time Steps')
    ax.set_ylabel('Cooling Duty Cycle (%)')
    ax.set_title('Cooling Strategy Comparison')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    # Plot 3: SOH degradation
    ax = axes[1, 0]
    ax.plot(results['RL']['soh'][0], label='RL Controller', linewidth=2)
    ax.plot(results['RuleBased']['soh'][0], label='Rule-Based', linewidth=2, alpha=0.7)
    ax.set_xlabel('Time Steps')
    ax.set_ylabel('State of Health (%)')
    ax.set_title('Battery Health Preservation')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    # Plot 4: Cumulative rewards
    ax = axes[1, 1]
    rl_rewards = [sum(results['RL']['rewards'][:i+1]) for i in range(len(results['RL']['rewards']))]
    rb_rewards = [sum(results['RuleBased']['rewards'][:i+1]) for i in range(len(results['RuleBased']['rewards']))]
    ax.bar(['RL Controller', 'Rule-Based'], 
           [np.mean(results['RL']['rewards']), np.mean(results['RuleBased']['rewards'])],
           color=['green', 'orange'], alpha=0.7)
    ax.set_ylabel('Average Episode Reward')
    ax.set_title('Overall Performance')
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('results/controller_comparison.png', dpi=300, bbox_inches='tight')
    print("\n✓ Comparison plot saved: results/controller_comparison.png")
    
    plt.show()

def print_summary(results):
    """Print performance summary"""
    print("\n" + "="*60)
    print("PERFORMANCE SUMMARY")
    print("="*60)
    
    for controller in ['RL', 'RuleBased']:
        print(f"\n{controller} Controller:")
        print(f"  Average Reward: {np.mean(results[controller]['rewards']):.2f}")
        print(f"  Avg Final Temperature: {np.mean([t[-1] for t in results[controller]['temps']]):.2f}°C")
        print(f"  Avg Final SOH: {np.mean([s[-1] for s in results[controller]['soh']]):.2f}%")
        print(f"  Avg Cooling Usage: {np.mean([np.mean(a) for a in results[controller]['actions']]):.2f}%")
    
    # Calculate improvements
    rl_reward = np.mean(results['RL']['rewards'])
    rb_reward = np.mean(results['RuleBased']['rewards'])
    improvement = ((rl_reward - rb_reward) / abs(rb_reward)) * 100
    
    print(f"\n{'='*60}")
    print(f"RL Controller Improvement: {improvement:+.2f}%")
    print(f"{'='*60}")

def main():
    print("="*60)
    print("EVALUATING BATTERY THERMAL MANAGEMENT SYSTEM")
    print("="*60)
    
    # Evaluate both controllers
    results = evaluate_controllers(num_episodes=5)
    
    # Print summary
    print_summary(results)
    
    # Create comparison plots
    plot_comparison(results)
    
    print("\n" + "="*60)
    print("✓ EVALUATION COMPLETE!")
    print("="*60)
    print("\nResults saved to:")
    print("  - results/controller_comparison.png")

if __name__ == "__main__":
    main()