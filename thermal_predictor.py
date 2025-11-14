# thermal_predictor.py

import torch
import torch.nn as nn

class ConvLSTMCell(nn.Module):
    def __init__(self, input_channels, hidden_channels, kernel_size):
        super().__init__()
        self.hidden_channels = hidden_channels
        padding = kernel_size // 2
        
        self.conv = nn.Conv2d(
            input_channels + hidden_channels,
            4 * hidden_channels,
            kernel_size,
            padding=padding
        )
    
    def forward(self, x, hidden):
        h, c = hidden
        combined = torch.cat([x, h], dim=1)
        gates = self.conv(combined)
        
        i, f, o, g = torch.split(gates, self.hidden_channels, dim=1)
        i = torch.sigmoid(i)
        f = torch.sigmoid(f)
        o = torch.sigmoid(o)
        g = torch.tanh(g)
        
        c_next = f * c + i * g
        h_next = o * torch.tanh(c_next)
        
        return h_next, c_next

class ThermalAnomalyPredictor(nn.Module):
    def __init__(self, input_channels=4, hidden_channels=64, num_layers=3):
        super().__init__()
        
        self.layers = nn.ModuleList([
            ConvLSTMCell(
                input_channels if i == 0 else hidden_channels,
                hidden_channels,
                kernel_size=3
            ) for i in range(num_layers)
        ])
        
        # Output layer for temperature prediction + risk flag
        self.output_conv = nn.Sequential(
            nn.Conv2d(hidden_channels, 32, 3, padding=1),
            nn.ReLU(),
            nn.Conv2d(32, 1, 1)  # Temperature field
        )
        
        self.risk_classifier = nn.Sequential(
            nn.AdaptiveAvgPool2d(1),
            nn.Flatten(),
            nn.Linear(hidden_channels, 32),
            nn.ReLU(),
            nn.Linear(32, 1),
            nn.Sigmoid()  # Risk probability
        )
    
    def forward(self, x):
        # x: (batch, seq_len, channels, height, width)
        batch_size, seq_len = x.size(0), x.size(1)
        
        # Initialize hidden states
        hidden_states = [(
            torch.zeros(batch_size, 64, x.size(3), x.size(4)).to(x.device),
            torch.zeros(batch_size, 64, x.size(3), x.size(4)).to(x.device)
        ) for _ in range(len(self.layers))]
        
        # Process sequence
        for t in range(seq_len):
            layer_input = x[:, t]
            for i, layer in enumerate(self.layers):
                h, c = layer(layer_input, hidden_states[i])
                hidden_states[i] = (h, c)
                layer_input = h
        
        # Predict future temperature
        temp_pred = self.output_conv(hidden_states[-1][0])
        
        # Classify thermal risk
        risk_flag = self.risk_classifier(hidden_states[-1][0])
        
        return temp_pred, risk_flag

# Training would be similar to Step 2.1