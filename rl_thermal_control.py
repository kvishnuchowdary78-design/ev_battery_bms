# rl_thermal_control.py

from stable_baselines3 import SAC
from stable_baselines3.common.callbacks import CheckpointCallback, EvalCallback
from stable_baselines3.common.vec_env import DummyVecEnv
import torch

# Load trained predictive models
soc_soh_model = BatteryStateLSTM()
soc_soh_model.load_state_dict(torch.load('models/soc_soh_best.pth'))
soc_soh_model.eval()

thermal_model = ThermalAnomalyPredictor()
thermal_model.load_state_dict(torch.load('models/thermal_best.pth'))
thermal_model.eval()

# Create environment with predictive models integrated
env = twin.create_gym_environment()
env = DummyVecEnv([lambda: env])

# Configure SAC agent
model = SAC(
    "MlpPolicy",
    env,
    learning_rate=3e-4,
    buffer_size=100000,
    learning_starts=1000,
    batch_size=256,
    tau=0.005,
    gamma=0.99,
    train_freq=1,
    gradient_steps=1,
    ent_coef='auto',  # Automatic entropy tuning
    target_entropy='auto',
    policy_kwargs=dict(
        net_arch=[256, 256],
        activation_fn=torch.nn.ReLU
    ),
    verbose=1,
    tensorboard_log="./logs/sac_battery/"
)

# Callbacks
checkpoint_callback = CheckpointCallback(
    save_freq=10000,
    save_path='./models/checkpoints/',
    name_prefix='sac_battery'
)

eval_callback = EvalCallback(
    env,
    best_model_save_path='./models/best/',
    log_path='./logs/eval/',
    eval_freq=5000,
    deterministic=True,
    render=False
)

# Train agent
model.learn(
    total_timesteps=500000,
    callback=[checkpoint_callback, eval_callback]
)

model.save("models/sac_battery_final")