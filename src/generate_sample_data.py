# src/generate_sample_data.py
import numpy as np
import pandas as pd

def generate_sample_battery_data(n_samples=10000):
    """Generate synthetic battery data for testing"""
    np.random.seed(42)
    
    # Time series
    time = np.arange(n_samples)
    
    # Simulate discharge cycle
    soc = 100 - (time % 1000) / 10  # SOC decreases
    soc = np.clip(soc, 0, 100)
    
    # Voltage correlates with SOC
    voltage = 3.2 + (soc / 100) * 0.8 + np.random.normal(0, 0.02, n_samples)
    
    # Current (negative = discharge)
    current = -2.0 + np.random.normal(0, 0.1, n_samples)
    
    # Temperature increases during discharge
    temp_base = 25 + (100 - soc) * 0.15
    temperature = temp_base + np.random.normal(0, 0.5, n_samples)
    
    # SOH degrades over cycles
    cycles = time // 1000
    soh = 100 - cycles * 0.5 + np.random.normal(0, 0.5, n_samples)
    soh = np.clip(soh, 70, 100)
    
    # Create DataFrame
    df = pd.DataFrame({
        'time': time,
        'voltage': voltage,
        'current': current,
        'temperature': temperature,
        'SOC': soc,
        'SOH': soh,
        'cycle': cycles
    })
    
    # Save
    output_path = 'data/raw/sample_battery_data.csv'
    df.to_csv(output_path, index=False)
    print(f"✓ Sample data created: {output_path}")
    print(f"  Shape: {df.shape}")
    print(f"  Columns: {list(df.columns)}")
    
    return df

if __name__ == "__main__":
    df = generate_sample_battery_data()
    print("\nFirst few rows:")
    print(df.head())