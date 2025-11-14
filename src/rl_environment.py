# src/rl_environment.py
import gymnasium as gym
from gymnasium import spaces
import numpy as np

class BatteryThermalEnv(gym.Env):
    """Simple battery thermal management environment"""
    
    def __init__(self):
        super().__init__()
        
        # State: [SOC, SOH, Temperature, Predicted_Temp, Delta_T]
        self.observation_space = spaces.Box(
            low=np.array([0, 70, 20, 20, 0]),
            high=np.array([100, 100, 60, 60, 20]),
            dtype=np.float32
        )
        
        # Action: Cooling duty cycle [0, 100]%
        self.action_space = spaces.Box(
            low=0, high=100, shape=(1,), dtype=np.float32
        )
        
        self.reset()
    
    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        
        # Initial state
        self.soc = 100.0
        self.soh = 100.0
        self.temperature = 25.0
        self.time_step = 0
        self.max_steps = 1000
        
        return self._get_obs(), {}
    
    def step(self, action):
        cooling_duty = action[0]
        
        # Simulate battery heating (simplified)
        heat_generation = 0.1 * (100 - self.soc) / 100  # More heat at low SOC
        cooling_effect = cooling_duty / 100 * 0.15
        
        # Update temperature
        self.temperature += heat_generation - cooling_effect + np.random.normal(0, 0.1)
        self.temperature = np.clip(self.temperature, 20, 70)
        
        # Update SOC (discharge)
        self.soc -= 0.1
        self.soc = max(0, self.soc)
        
        # Update SOH (degrades with high temp)
        if self.temperature > 40:
            self.soh -= 0.001 * (self.temperature - 40)
        
        # Calculate reward
        reward = self._calculate_reward(cooling_duty)
        
        # Check termination
        terminated = self.temperature > 60  # Overheat
        truncated = self.time_step >= self.max_steps or self.soc <= 0
        
        self.time_step += 1
        
        return self._get_obs(), reward, terminated, truncated, {}
    
    def _get_obs(self):
        # Predict future temp (simplified)
        predicted_temp = self.temperature + np.random.normal(0, 1)
        delta_t = abs(predicted_temp - self.temperature)
        
        return np.array([
            self.soc, self.soh, self.temperature, 
            predicted_temp, delta_t
        ], dtype=np.float32)
    
    def _calculate_reward(self, cooling_duty):
        # Multi-objective reward
        w1, w2, w3 = 10, 5, 1  # Safety > Degradation > Efficiency
        
        # Safety: Penalize high temperatures
        temp_penalty = -w1 * max(0, self.temperature - 40)**2
        
        # Degradation: Penalize SOH loss
        deg_penalty = -w2 * (100 - self.soh)
        
        # Efficiency: Penalize excessive cooling
        eff_penalty = -w3 * (cooling_duty / 100)**2
        
        return temp_penalty + deg_penalty + eff_penalty

# Test the environment
if __name__ == "__main__":
    env = BatteryThermalEnv()
    obs, _ = env.reset()
    
    print("Testing Environment:")
    print(f"Observation space: {env.observation_space}")
    print(f"Action space: {env.action_space}")
    print(f"Initial observation: {obs}")
    
    # Run random episode
    total_reward = 0
    for _ in range(100):
        action = env.action_space.sample()
        obs, reward, terminated, truncated, _ = env.step(action)
        total_reward += reward
        
        if terminated or truncated:
            break
    
    print(f"\n✓ Environment test complete")
    print(f"  Total reward: {total_reward:.2f}")
    print(f"  Final temperature: {obs[2]:.2f}°C")