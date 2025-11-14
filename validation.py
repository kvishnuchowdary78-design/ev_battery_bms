# validation.py

import matplotlib.pyplot as plt

def rule_based_controller(temp, temp_threshold=313.15):
    """Simple on/off controller"""
    if temp > temp_threshold:
        return 100  # Full cooling
    else:
        return 0

def evaluate_controllers(env, num_episodes=10):
    # Load trained RL model
    rl_model = SAC.load("models/sac_battery_final")
    
    results = {'RL': [], 'RuleBase': []}
    
    for controller_name, use_rl in [('RL', True), ('RuleBase', False)]:
        for episode in range(num_episodes):
            obs, _ = env.reset()
            total_reward = 0
            temps = []
            actions = []
            
            for step in range(1000):
                if use_rl:
                    action, _ = rl_model.predict(obs, deterministic=True)
                else:
                    action = [rule_based_controller(obs[2])]
                
                obs, reward, terminated, truncated, _ = env.step(action)
                total_reward += reward
                temps.append(obs[2])
                actions.append(action[0])
                
                if terminated or truncated:
                    break
            
            results[controller_name].append({
                'reward': total_reward,
                'temps': temps,
                'actions': actions
            })
    
    # Plot comparison
    plt.figure(figsize=(12, 6))
    
    plt.subplot(2, 1, 1)
    plt.plot(results['RL'][0]['temps'], label='RL Controller')
    plt.plot(results['RuleBase'][0]['temps'], label='Rule-Based')
    plt.axhline(y=313.15, color='r', linestyle='--', label='Threshold')
    plt.ylabel('Temperature (K)')
    plt.legend()
    
    plt.subplot(2, 1, 2)
    plt.plot(results['RL'][0]['actions'], label='RL Controller')
    plt.plot(results['RuleBase'][0]['actions'], label='Rule-Based')
    plt.ylabel('Cooling Duty Cycle (%)')
    plt.xlabel('Time Steps')
    plt.legend()
    
    plt.tight_layout()
    plt.savefig('results/controller_comparison.png')
    
    return results

results = evaluate_controllers(env)