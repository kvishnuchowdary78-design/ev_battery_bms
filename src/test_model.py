# src/test_model.py
import torch
import numpy as np
import matplotlib.pyplot as plt
from train_lstm import BatteryLSTM

def test_model():
    """Test the trained model"""
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    
    # Load model
    print("Loading trained model...")
    model = BatteryLSTM(input_size=8, hidden_size=64, num_layers=2)
    model.load_state_dict(torch.load('models/lstm_best.pth'))
    model = model.to(device)
    model.eval()
    print("✓ Model loaded")
    
    # Load test data
    X_test = torch.FloatTensor(np.load('data/processed/X_test.npy'))
    y_test = torch.FloatTensor(np.load('data/processed/y_test.npy'))
    
    # Make predictions
    print("\nMaking predictions...")
    with torch.no_grad():
        predictions = model(X_test.to(device)).cpu().numpy()
    
    y_test_np = y_test.numpy()
    
    # Calculate metrics
    soc_error = np.abs(predictions[:, 0] - y_test_np[:, 0])
    soh_error = np.abs(predictions[:, 1] - y_test_np[:, 1])
    
    print("\n" + "="*50)
    print("MODEL PERFORMANCE")
    print("="*50)
    print(f"SOC Prediction:")
    print(f"  MAE: {np.mean(soc_error):.2f}%")
    print(f"  RMSE: {np.sqrt(np.mean(soc_error**2)):.2f}%")
    print(f"\nSOH Prediction:")
    print(f"  MAE: {np.mean(soh_error):.2f}%")
    print(f"  RMSE: {np.sqrt(np.mean(soh_error**2)):.2f}%")
    
    # Plot predictions
    fig, axes = plt.subplots(2, 1, figsize=(12, 8))
    
    # SOC
    axes[0].plot(y_test_np[:200, 0], label='Actual SOC', linewidth=2)
    axes[0].plot(predictions[:200, 0], label='Predicted SOC', alpha=0.7, linewidth=2)
    axes[0].set_ylabel('SOC (%)')
    axes[0].set_title('State of Charge Prediction')
    axes[0].legend()
    axes[0].grid(True)
    
    # SOH
    axes[1].plot(y_test_np[:200, 1], label='Actual SOH', linewidth=2)
    axes[1].plot(predictions[:200, 1], label='Predicted SOH', alpha=0.7, linewidth=2)
    axes[1].set_xlabel('Time Steps')
    axes[1].set_ylabel('SOH (%)')
    axes[1].set_title('State of Health Prediction')
    axes[1].legend()
    axes[1].grid(True)
    
    plt.tight_layout()
    plt.savefig('results/predictions.png', dpi=300, bbox_inches='tight')
    print("\n✓ Prediction plot saved: results/predictions.png")
    
    plt.show()

if __name__ == "__main__":
    test_model()