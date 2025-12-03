# step3_3_model_autoencoder.py
import pandas as pd
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
import os
import config
from utils_plot import save_training_plots
from utils_metrics import print_anomaly_metrics

# Setup
torch.manual_seed(42)
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(f"[INFO] Device: {device}")

def load_and_preprocess():
    if not os.path.exists(config.TRAIN_FILE):
        print("[ERROR] Datasets not found. Run Step 3-2.")
        exit()
        
    df_train = pd.read_csv(config.TRAIN_FILE)
    df_test = pd.read_csv(config.TEST_FILE)
    
    drop_cols = ['timestamp', 'source', 'target', 'label_is_hacker']
    
    y_train = df_train['label_is_hacker'].values
    y_test = df_test['label_is_hacker'].values
    
    X_train_raw = df_train.drop(columns=drop_cols)
    X_test_raw = df_test.drop(columns=drop_cols)
    
    # Preprocessing Config
    log_cols = ['amount_usd', 'src_time_delta', 'src_volume_out_usd', 
                'dst_volume_in_usd', 'dst_time_delta', 'rolling_td_std_5', 
                'rolling_amt_mean_5', 'amount_ratio']
    
    num_cols = ['src_degree_out', 'dst_degree_in', 'dst_unique_peers', 'dst_is_new']
    cat_cols = ['token_symbol']
    
    # Log Transform
    for col in log_cols:
        if col in X_train_raw.columns:
            X_train_raw[col] = np.log1p(X_train_raw[col])
            X_test_raw[col] = np.log1p(X_test_raw[col])
            
    # Pipeline
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', StandardScaler(), log_cols + num_cols),
            ('cat', OneHotEncoder(handle_unknown='ignore', sparse_output=False), cat_cols)
        ]
    )
    
    print("[INFO] Fitting preprocessor...")
    X_train = preprocessor.fit_transform(X_train_raw)
    X_test = preprocessor.transform(X_test_raw)
    
    # Extract feature names for explainability plot
    feature_names = (log_cols + num_cols) + \
                    list(preprocessor.named_transformers_['cat'].get_feature_names_out(cat_cols))

    return X_train, y_train, X_test, y_test, feature_names

class AutoEncoder(nn.Module):
    def __init__(self, input_dim):
        super(AutoEncoder, self).__init__()
        self.encoder = nn.Sequential(
            nn.Linear(input_dim, 64),
            nn.BatchNorm1d(64),
            nn.LeakyReLU(),
            nn.Linear(64, 32),
            nn.BatchNorm1d(32),
            nn.LeakyReLU(),
            nn.Linear(32, 16) # Latent
        )
        self.decoder = nn.Sequential(
            nn.Linear(16, 32),
            nn.BatchNorm1d(32),
            nn.LeakyReLU(),
            nn.Linear(32, 64),
            nn.BatchNorm1d(64),
            nn.LeakyReLU(),
            nn.Linear(64, input_dim)
        )
        
    def forward(self, x):
        latent = self.encoder(x)
        recon = self.decoder(latent)
        return recon, latent

if __name__ == "__main__":
    X_train, y_train, X_test, y_test, feature_names = load_and_preprocess()
    
    # Tensors
    train_tensor = torch.FloatTensor(X_train).to(device)
    test_tensor = torch.FloatTensor(X_test).to(device)
    
    train_loader = DataLoader(TensorDataset(train_tensor), batch_size=256, shuffle=True)
    
    # Model
    model = AutoEncoder(input_dim=X_train.shape[1]).to(device)
    optimizer = optim.Adam(model.parameters(), lr=0.001)
    criterion = nn.MSELoss()
    
    print("[INFO] Starting Training...")
    train_losses = []
    
    model.train()
    for epoch in range(150):
        epoch_loss = 0
        for data in train_loader:
            inputs = data[0]
            optimizer.zero_grad()
            recon, _ = model(inputs)
            loss = criterion(recon, inputs)
            loss.backward()
            optimizer.step()
            epoch_loss += loss.item()
        
        avg_loss = epoch_loss / len(train_loader)
        train_losses.append(avg_loss)
        if (epoch+1) % 10 == 0:
            print(f" Epoch [{epoch+1}/150] Loss: {avg_loss:.6f}")
            
    # Evaluation
    model.eval()
    with torch.no_grad():
        # Reconstruction Error
        train_recon, _ = model(train_tensor)
        train_mse = torch.mean((train_recon - train_tensor) ** 2, dim=1).cpu().numpy()
        
        test_recon, test_latent = model(test_tensor)
        
        # Calculate element-wise error for feature contribution analysis
        test_error_elementwise = (test_recon - test_tensor).pow(2).cpu().numpy()
        test_mse = np.mean(test_error_elementwise, axis=1)
        
        latent_vecs = test_latent.cpu().numpy()
        
    test_normal_mse = test_mse[y_test == 0]
    test_hacker_mse = test_mse[y_test == 1]
    
    print("-" * 40)
    print(f"[RESULT] Normal Mean MSE: {test_normal_mse.mean():.6f}")
    print(f"[RESULT] Hacker Mean MSE: {test_hacker_mse.mean():.6f}")
    
    # Calculate and Print Metrics
    print_anomaly_metrics(y_test, test_mse, train_mse, threshold_percentile=95)
    
    # Save Plots (png) including new ones
    save_dir = os.path.join(config.PLOT_DIR, "autoencoder")
    save_training_plots(train_losses, train_mse, test_normal_mse, test_hacker_mse, 
                        y_test, test_mse, latent_vecs, feature_names, test_error_elementwise,
                        save_dir, "AutoEncoder")