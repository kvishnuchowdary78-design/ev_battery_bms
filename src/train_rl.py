# src/train_rl.py (MINIMAL VERSION - NO DEPENDENCIES ISSUES)
from stable_baselines3 import SAC
from stable_baselines3.common.callbacks import CheckpointCallback, EvalCallback
from rl_environment import BatteryThermalEnv
import os

def train_rl_agent():
    """Train SAC agent for thermal control"""
    
    print("Creating environment...")
    env = BatteryThermalEnv()
    eval_env = BatteryThermalEnv()
    
    print("✓ Environment created\n")
    
    # Create directories
    os.makedirs('models/checkpoints', exist_ok=True)
    os.makedirs('models/best_rl', exist_ok=True)
    os.makedirs('logs/eval', exist_ok=True)
    
    # Callbacks
    checkpoint_callback = CheckpointCallback(
        save_freq=5000,
        save_path='models/checkpoints/',
        name_prefix='sac_battery'
    )
    
    eval_callback = EvalCallback(
        eval_env,
        best_model_save_path='models/best_rl/',
        log_path='logs/eval/',
        eval_freq=2000,
        deterministic=True,
        render=False
    )
    
    print("Initializing SAC agent...")
    model = SAC(
        "MlpPolicy",
        env,
        learning_rate=3e-4,
        buffer_size=50000,
        batch_size=256,
        verbose=1,
        tensorboard_log=None  # Disabled for simplicity
    )
    
    print("✓ Agent initialized\n")
    print("="*50)
    print("TRAINING STARTED")
    print("="*50)
    print("Training 100,000 steps (~30 minutes)...")
    print("Updates every 1000 steps...\n")
    
    # Train (no progress bar to avoid dependency issues)
    model.learn(
        total_timesteps=100000,
        callback=[checkpoint_callback, eval_callback],
        progress_bar=False  # Disabled
    )
    
    # Save final model
    model.save("models/sac_battery_final")
    
    print("\n" + "="*50)
    print("✓ TRAINING COMPLETE!")
    print("="*50)
    print("Models saved:")
    print("  - models/sac_battery_final.zip")
    print("  - models/best_rl/best_model.zip")
    print("  - models/checkpoints/ (periodic saves)")

if __name__ == "__main__":
    train_rl_agent()