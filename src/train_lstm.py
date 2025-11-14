# src/train_lstm.py (FIXED VERSION)

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset
import numpy as np
import matplotlib.pyplot as plt
from tqdm import tqdm

class BatteryLSTM(nn.Module):
    def __init__(self, input_size=8, hidden_size=64, num_layers=2):
        super().__init__()
        
        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            batch_first=True,
            dropout=0.2
        )
        
        self.fc = nn.Sequential(
            nn.Linear(hidden_size, 32),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(32, 2)  # SOC and SOH
        )
    
    def forward(self, x):
        lstm_out, _ = self.lstm(x)
        output = self.fc(lstm_out[:, -1, :])  # Use last timestep
        return output

def train_model(model, train_loader, val_loader, epochs=50, device='cpu'):
    """Train the LSTM model"""
    criterion = nn.MSELoss()
    optimizer = optim.Adam(model.parameters(), lr=0.001)
    
    # FIXED: Removed verbose parameter
    scheduler = optim.lr_scheduler.ReduceLROnPlateau(optimizer, patience=5)
    
    train_losses = []
    val_losses = []
    best_val_loss = float('inf')
    
    print(f"\nTraining on: {device}")
    print("="*50)
    
    for epoch in range(epochs):
        # Training
        model.train()
        train_loss = 0
        
        for X_batch, y_batch in tqdm(train_loader, desc=f"Epoch {epoch+1}/{epochs}"):
            X_batch, y_batch = X_batch.to(device), y_batch.to(device)
            
            optimizer.zero_grad()
            predictions = model(X_batch)
            loss = criterion(predictions, y_batch)
            loss.backward()
            optimizer.step()
            
            train_loss += loss.item()
        
        train_loss /= len(train_loader)
        train_losses.append(train_loss)
        
        # Validation
        model.eval()
        val_loss = 0
        
        with torch.no_grad():
            for X_batch, y_batch in val_loader:
                X_batch, y_batch = X_batch.to(device), y_batch.to(device)
                predictions = model(X_batch)
                val_loss += criterion(predictions, y_batch).item()
        
        val_loss /= len(val_loader)
        val_losses.append(val_loss)
        
        # Update learning rate
        scheduler.step(val_loss)
        
        # Get current learning rate
        current_lr = optimizer.param_groups[0]['lr']
        
        print(f"Epoch {epoch+1}: Train Loss={train_loss:.4f}, Val Loss={val_loss:.4f}, LR={current_lr:.6f}")
        
        # Save best model
        if val_loss < best_val_loss:
            best_val_loss = val_loss
            torch.save(model.state_dict(), 'models/lstm_best.pth')
            print(f"  → Model saved (best val loss: {val_loss:.4f})")
    
    return train_losses, val_losses

def plot_training_history(train_losses, val_losses):
    """Plot training curves"""
    plt.figure(figsize=(10, 5))
    plt.plot(train_losses, label='Training Loss', linewidth=2)
    plt.plot(val_losses, label='Validation Loss', linewidth=2)
    plt.xlabel('Epoch')
    plt.ylabel('Loss (MSE)')
    plt.title('LSTM Training History')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.savefig('results/training_history.png', dpi=300, bbox_inches='tight')
    print("\n✓ Training plot saved: results/training_history.png")

def main():
    # Check for GPU
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"Using device: {device}")
    
    # Load processed data
    print("\nLoading processed data...")
    X_train = torch.FloatTensor(np.load('data/processed/X_train.npy'))
    y_train = torch.FloatTensor(np.load('data/processed/y_train.npy'))
    X_test = torch.FloatTensor(np.load('data/processed/X_test.npy'))
    y_test = torch.FloatTensor(np.load('data/processed/y_test.npy'))
    
    print(f"✓ Data loaded:")
    print(f"  Train: {X_train.shape} → {y_train.shape}")
    print(f"  Test:  {X_test.shape} → {y_test.shape}")
    
    # Create data loaders
    train_dataset = TensorDataset(X_train, y_train)
    val_dataset = TensorDataset(X_test, y_test)
    
    train_loader = DataLoader(train_dataset, batch_size=64, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=64, shuffle=False)
    
    # Initialize model
    input_size = X_train.shape[2]  # Number of features
    model = BatteryLSTM(input_size=input_size, hidden_size=64, num_layers=2)
    model = model.to(device)
    
    print(f"\nModel Architecture:")
    print(model)
    print(f"\nTotal parameters: {sum(p.numel() for p in model.parameters()):,}")
    
    # Train
    train_losses, val_losses = train_model(
        model, train_loader, val_loader, 
        epochs=50, device=device
    )
    
    # Plot results
    plot_training_history(train_losses, val_losses)
    
    print("\n" + "="*50)
    print("✓ TRAINING COMPLETE!")
    print("="*50)
    print(f"Best model saved: models/lstm_best.pth")
    print(f"Training plot: results/training_history.png")

if __name__ == "__main__":
    main()