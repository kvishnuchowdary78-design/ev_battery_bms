# src/preprocess_data.py
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
import pickle

class BatteryDataPreprocessor:
    def __init__(self):
        self.scaler = StandardScaler()
    
    def load_data(self, filepath='data/raw/sample_battery_data.csv'):
        """Load battery dataset"""
        print(f"Loading data from {filepath}...")
        df = pd.read_csv(filepath)
        print(f"✓ Loaded {len(df)} samples")
        return df
    
    def engineer_features(self, df):
        """Create additional features"""
        print("Engineering features...")
        
        # Voltage gradient
        df['dV_dt'] = np.gradient(df['voltage'])
        
        # Current gradient
        df['dI_dt'] = np.gradient(df['current'])
        
        # Temperature rate of change
        df['dT_dt'] = np.gradient(df['temperature'])
        
        # Rolling statistics
        df['voltage_rolling_std'] = df['voltage'].rolling(window=10, min_periods=1).std()
        df['temp_rolling_mean'] = df['temperature'].rolling(window=20, min_periods=1).mean()
        
        # Fill NaN values
        df = df.fillna(method='bfill').fillna(method='ffill')
        
        print(f"✓ Features engineered. Total columns: {len(df.columns)}")
        return df
    
    def create_sequences(self, df, seq_length=60, pred_horizon=10):
        """Create sequences for LSTM training"""
        print(f"Creating sequences (seq_length={seq_length}, pred_horizon={pred_horizon})...")
        
        # Select features for input
        feature_cols = ['voltage', 'current', 'temperature', 
                       'dV_dt', 'dI_dt', 'dT_dt', 
                       'voltage_rolling_std', 'temp_rolling_mean']
        
        # Target variables
        target_cols = ['SOC', 'SOH']
        
        X, y = [], []
        
        for i in range(len(df) - seq_length - pred_horizon):
            # Input sequence
            X.append(df[feature_cols].iloc[i:i+seq_length].values)
            # Target (future values)
            y.append(df[target_cols].iloc[i+seq_length+pred_horizon].values)
        
        X = np.array(X)
        y = np.array(y)
        
        print(f"✓ Created sequences:")
        print(f"  X shape: {X.shape} (samples, timesteps, features)")
        print(f"  y shape: {y.shape} (samples, targets)")
        
        return X, y
    
    def normalize_data(self, X_train, X_test):
        """Normalize features"""
        print("Normalizing data...")
        
        # Reshape for scaling
        n_samples, n_timesteps, n_features = X_train.shape
        X_train_reshaped = X_train.reshape(-1, n_features)
        X_test_reshaped = X_test.reshape(-1, n_features)
        
        # Fit and transform
        X_train_scaled = self.scaler.fit_transform(X_train_reshaped)
        X_test_scaled = self.scaler.transform(X_test_reshaped)
        
        # Reshape back
        X_train_scaled = X_train_scaled.reshape(n_samples, n_timesteps, n_features)
        X_test_scaled = X_test_scaled.reshape(-1, n_timesteps, n_features)
        
        print("✓ Data normalized")
        return X_train_scaled, X_test_scaled
    
    def save_processed_data(self, X_train, y_train, X_test, y_test):
        """Save processed data"""
        print("Saving processed data...")
        
        np.save('data/processed/X_train.npy', X_train)
        np.save('data/processed/y_train.npy', y_train)
        np.save('data/processed/X_test.npy', X_test)
        np.save('data/processed/y_test.npy', y_test)
        
        # Save scaler
        with open('data/processed/scaler.pkl', 'wb') as f:
            pickle.dump(self.scaler, f)
        
        print("✓ All data saved to data/processed/")

def main():
    preprocessor = BatteryDataPreprocessor()
    
    # Load data
    df = preprocessor.load_data()
    
    # Engineer features
    df = preprocessor.engineer_features(df)
    
    # Create sequences
    X, y = preprocessor.create_sequences(df, seq_length=60, pred_horizon=10)
    
    # Train/test split (80/20)
    split_idx = int(0.8 * len(X))
    X_train, X_test = X[:split_idx], X[split_idx:]
    y_train, y_test = y[:split_idx], y[split_idx:]
    
    # Normalize
    X_train, X_test = preprocessor.normalize_data(X_train, X_test)
    
    # Save
    preprocessor.save_processed_data(X_train, y_train, X_test, y_test)
    
    print("\n" + "="*50)
    print("✓ PREPROCESSING COMPLETE!")
    print("="*50)
    print(f"Training samples: {len(X_train)}")
    print(f"Testing samples: {len(X_test)}")
    print(f"Input shape: {X_train.shape}")
    print(f"Output shape: {y_train.shape}")

if __name__ == "__main__":
    main()