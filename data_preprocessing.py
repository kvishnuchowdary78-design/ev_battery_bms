# data_preprocessing.py

import pandas as pd
import numpy as np
from scipy.signal import savgol_filter
from sklearn.preprocessing import MinMaxScaler

class BatteryDataProcessor:
    def __init__(self, data_path):
        self.data_path = data_path
        self.scaler = MinMaxScaler()
        
    def load_nasa_dataset(self, battery_id='B0005'):
        """Load and parse NASA battery data"""
        # Load .mat files or CSV
        data = pd.read_csv(f"{self.data_path}/{battery_id}.csv")
        return data
    
    def synchronize_timestamps(self, df):
        """Ensure uniform sampling rate"""
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df = df.set_index('timestamp')
        df = df.resample('1S').mean().interpolate()
        return df
    
    def calculate_soc(self, df, nominal_capacity=2.0):
        """Coulomb counting for ground-truth SOC"""
        current = df['current'].values  # Amperes
        time_step = 1  # seconds
        
        # Cumulative charge (Ah)
        charge = np.cumsum(current * time_step / 3600)
        soc = 100 - (charge / nominal_capacity * 100)
        soc = np.clip(soc, 0, 100)
        
        df['SOC'] = soc
        return df
    
    def calculate_soh(self, df, initial_capacity=2.0):
        """Calculate State of Health from capacity fade"""
        # Extract capacity at each full cycle
        cycles = self.extract_cycles(df)
        capacities = [c['capacity'] for c in cycles]
        
        soh = (np.array(capacities) / initial_capacity) * 100
        
        # Interpolate SOH for all timestamps
        cycle_indices = [c['end_idx'] for c in cycles]
        df['SOH'] = np.interp(df.index, cycle_indices, soh)
        return df
    
    def extract_cycles(self, df):
        """Identify charge/discharge cycles"""
        cycles = []
        # Detect current sign changes and voltage thresholds
        # ... implementation details
        return cycles
    
    def feature_engineering(self, df):
        """Extract time-series features"""
        # Voltage gradients
        df['dV_dt'] = np.gradient(df['voltage'])
        
        # Current gradients
        df['dI_dt'] = np.gradient(df['current'])
        
        # Temperature variance (ΔT across cells)
        temp_cols = [c for c in df.columns if 'temp' in c.lower()]
        df['temp_max'] = df[temp_cols].max(axis=1)
        df['temp_min'] = df[temp_cols].min(axis=1)
        df['delta_T'] = df['temp_max'] - df['temp_min']
        
        # Incremental Capacity (IC) analysis
        df['IC'] = df['dV_dt'] / (df['dI_dt'] + 1e-6)
        df['IC'] = savgol_filter(df['IC'], 51, 3)
        
        # Rolling statistics
        for window in [10, 30, 60]:
            df[f'voltage_std_{window}'] = df['voltage'].rolling(window).std()
            df[f'temp_std_{window}'] = df['temp_max'].rolling(window).std()
        
        return df
    
    def create_sequences(self, df, seq_length=60, pred_horizon=10):
        """Create input sequences for LSTM"""
        features = ['voltage', 'current', 'temp_max', 'delta_T', 
                   'dV_dt', 'IC', 'SOC', 'SOH']
        
        X, y = [], []
        data = df[features].values
        
        for i in range(len(data) - seq_length - pred_horizon):
            X.append(data[i:i+seq_length])
            y.append(data[i+seq_length+pred_horizon][[-2, -1]])  # SOC, SOH
        
        return np.array(X), np.array(y)

# Usage
processor = BatteryDataProcessor('data/raw')
df = processor.load_nasa_dataset('B0005')
df = processor.synchronize_timestamps(df)
df = processor.calculate_soc(df)
df = processor.calculate_soh(df)
df = processor.feature_engineering(df)

X_train, y_train = processor.create_sequences(df)
np.save('data/processed/X_train.npy', X_train)
np.save('data/processed/y_train.npy', y_train)