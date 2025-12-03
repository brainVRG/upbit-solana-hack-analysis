# step3_4_model_gnn.py
import pandas as pd
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from sklearn.preprocessing import StandardScaler, LabelEncoder
from torch_geometric.nn import GCNConv
import os
import config
from utils_plot import save_training_plots
from utils_metrics import print_anomaly_metrics

# Setup
torch.manual_seed(42)
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

def build_graph():
    if not os.path.exists(config.TRAIN_FILE):
        print("[ERROR] Datasets not found.")
        exit()
        
    df_train = pd.read_csv(config.TRAIN_FILE)
    df_test = pd.read_csv(config.TEST_FILE)
    
    df_train['mask'] = 'train'
    df_test['mask'] = 'test'
    df_all = pd.concat([df_train, df_test], ignore_index=True)
    
    # Log transforms for Edge Features
    edge_cols = ['amount_usd', 'src_time_delta', 'rolling_amt_mean_5', 
                 'rolling_td_std_5', 'amount_ratio']
    for col in edge_cols:
        df_all[col] = np.log1p(df_all[col])
        
    # Encoder Nodes
    all_addrs = pd.concat([df_all['source'], df_all['target']]).unique()
    le = LabelEncoder()
    le.fit(all_addrs)
    df_all['src_idx'] = le.transform(df_all['source'])
    df_all['dst_idx'] = le.transform(df_all['target'])
    
    # Node Features
    num_nodes = len(all_addrs)
    node_feat = torch.ones((num_nodes, 8)) 
    
    # Edge Attributes
    edge_attr = torch.FloatTensor(
        StandardScaler().fit_transform(df_all[edge_cols].values)
    ).to(device)
    
    # Edge Index
    edge_index = torch.stack([
        torch.LongTensor(df_all['src_idx'].values),
        torch.LongTensor(df_all['dst_idx'].values)
    ], dim=0).to(device)
    
    # Masks
    train_mask = torch.BoolTensor((df_all['mask'] == 'train').values).to(device)
    test_mask = torch.BoolTensor((df_all['mask'] == 'test').values).to(device)
    y_test = df_all[df_all['mask']=='test']['label_is_hacker'].values
    
    return node_feat.to(device), edge_index, edge_attr, train_mask, test_mask, y_test, edge_cols

class GNN_AE(nn.Module):
    def __init__(self, node_dim, edge_dim):
        super().__init__()
        self.conv1 = GCNConv(node_dim, 16)
        self.conv2 = GCNConv(16, 8)
        self.act = nn.LeakyReLU()
        self.bn = nn.BatchNorm1d(8)
        
        self.decoder = nn.Sequential(
            nn.Linear(8*2, 16),
            nn.LeakyReLU(),
            nn.Linear(16, edge_dim)
        )
        
    def encode(self, x, edge_index):
        x = self.conv1(x, edge_index)
        x = self.act(x)
        x = self.conv2(x, edge_index)
        x = self.bn(x)
        return x

    def decode(self, z, edge_index):
        src, dst = edge_index[0], edge_index[1]
        z_edge = torch.cat([z[src], z[dst]], dim=1)
        return self.decoder(z_edge), z_edge

    def forward(self, x, edge_index):
        z = self.encode(x, edge_index)
        recon_edge, z_edge = self.decode(z, edge_index)
        return recon_edge, z_edge

if __name__ == "__main__":
    print("[INFO] Building Graph...")
    x, edge_index, edge_attr, train_mask, test_mask, y_test, feature_names = build_graph()
     
    print("=" * 40)
    print(f"[GRAPH STATS]")
    print(f" Total Nodes : {x.shape[0]}")
    print(f" Total Edges : {edge_index.shape[1]}")
    print("=" * 40)

    model = GNN_AE(node_dim=x.shape[1], edge_dim=edge_attr.shape[1]).to(device)
    optimizer = optim.Adam(model.parameters(), lr=0.005)
    criterion = nn.MSELoss()
    
    print("[INFO] Training GNN...")
    train_losses = []
    model.train()
    
    train_edge_index = edge_index[:, train_mask]
    train_edge_attr = edge_attr[train_mask]
    
    for epoch in range(4000):
        optimizer.zero_grad()
        recon, _ = model(x, train_edge_index)
        loss = criterion(recon, train_edge_attr)
        loss.backward()
        optimizer.step()
        
        train_losses.append(loss.item())
        if (epoch+1)%100 == 0:
            print(f" Epoch {epoch+1}: Loss {loss.item():.6f}")
            
    # Evaluation
    model.eval()
    with torch.no_grad():
        z = model.encode(x, edge_index)
        
        # Train Recon
        recon_train, _ = model.decode(z, edge_index[:, train_mask])
        train_mse = torch.mean((recon_train - edge_attr[train_mask])**2, dim=1).cpu().numpy()
        
        # Test Recon
        recon_test, latent_test = model.decode(z, edge_index[:, test_mask])
        
        # Element-wise error for GNN features
        test_error_elementwise = (recon_test - edge_attr[test_mask]).pow(2).cpu().numpy()
        test_mse = np.mean(test_error_elementwise, axis=1)
        
        latent_vecs = latent_test.cpu().numpy()

    test_normal_mse = test_mse[y_test == 0]
    test_hacker_mse = test_mse[y_test == 1]
    
    print("-" * 40)
    print(f"[RESULT] GNN Normal MSE: {test_normal_mse.mean():.6f}")
    print(f"[RESULT] GNN Hacker MSE: {test_hacker_mse.mean():.6f}")
    
    print_anomaly_metrics(y_test, test_mse, train_mse, threshold_percentile=95)
    
    # Save Plots
    save_dir = os.path.join(config.PLOT_DIR, "gnn")
    save_training_plots(train_losses, train_mse, test_normal_mse, test_hacker_mse, 
                        y_test, test_mse, latent_vecs, feature_names, test_error_elementwise,
                        save_dir, "GNN")