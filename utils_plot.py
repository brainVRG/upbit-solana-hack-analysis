# utils_plot.py
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import os
from sklearn.metrics import roc_curve, auc, f1_score, precision_score, recall_score
from sklearn.manifold import TSNE

def ensure_dir(directory):
    if not os.path.exists(directory):
        os.makedirs(directory)

def save_training_plots(train_losses, train_mse, test_normal_mse, test_hacker_mse, 
                        y_test, test_mse, latent_vecs, feature_names, error_per_feature,
                        save_dir, model_name):
    """
    Saves comprehensive evaluation plots.
    """
    ensure_dir(save_dir)
    
    # 1. Loss Curve
    plt.figure(figsize=(10, 6))
    plt.plot(train_losses, label='Train Loss')
    plt.title(f'{model_name} Training Loss')
    plt.xlabel('Epoch')
    plt.ylabel('Loss')
    plt.legend()
    plt.grid(True)
    plt.savefig(os.path.join(save_dir, '01_loss_curve.png'))
    plt.close()

    # 2. Reconstruction Error Boxplot
    plt.figure(figsize=(10, 6))
    plt.boxplot([train_mse, test_normal_mse, test_hacker_mse], 
                labels=['Train (Normal)', 'Test (Normal)', 'Test (Hacker)'], 
                showfliers=False, patch_artist=True)
    plt.title('Reconstruction Error Distribution (Boxplot)')
    plt.ylabel('MSE Loss')
    plt.grid(True, axis='y')
    plt.savefig(os.path.join(save_dir, '02_error_boxplot.png'))
    plt.close()

    # 3. Error Histogram (KDE)
    plt.figure(figsize=(10, 6))
    sns.kdeplot(train_mse, fill=True, label='Train (Normal)', color='gray', alpha=0.3)
    sns.kdeplot(test_normal_mse, fill=True, label='Test (Normal)', color='blue', alpha=0.3)
    sns.kdeplot(test_hacker_mse, fill=True, label='Test (Hacker)', color='red', alpha=0.5)
    plt.xscale('log')
    plt.title('Error Distribution (Log Scale)')
    plt.xlabel('MSE Loss')
    plt.legend()
    plt.savefig(os.path.join(save_dir, '03_error_histogram.png'))
    plt.close()

    # 4. ROC Curve
    fpr, tpr, _ = roc_curve(y_test, test_mse)
    roc_auc = auc(fpr, tpr)
    plt.figure(figsize=(10, 6))
    plt.plot(fpr, tpr, color='darkorange', lw=2, label=f'AUC = {roc_auc:.4f}')
    plt.plot([0, 1], [0, 1], color='navy', lw=2, linestyle='--')
    plt.xlabel('False Positive Rate')
    plt.ylabel('True Positive Rate')
    plt.title('ROC Curve')
    plt.legend(loc="lower right")
    plt.grid(True)
    plt.savefig(os.path.join(save_dir, '04_roc_curve.png'))
    plt.close()

    # 5. Error by Time Index (Scatter Plot)
    plt.figure(figsize=(12, 6))
    indices = np.arange(len(test_mse))
    plt.scatter(indices[y_test==0], test_mse[y_test==0], s=10, c='blue', alpha=0.3, label='Normal')
    plt.scatter(indices[y_test==1], test_mse[y_test==1], s=30, c='red', alpha=0.8, label='Hacker')
    plt.title(f'{model_name}: Reconstruction Error by Time Index')
    plt.xlabel('Transaction Index (Time Sorted)')
    plt.ylabel('MSE Loss')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.savefig(os.path.join(save_dir, '05_error_by_time.png'))
    plt.close()

    # 6. Feature Contribution Analysis (Bar Chart) - [FIXED WARNING HERE]
    if error_per_feature is not None and feature_names is not None:
        hacker_indices = np.where(y_test == 1)[0]
        if len(hacker_indices) > 0:
            avg_hacker_err = np.mean(error_per_feature[hacker_indices], axis=0)
            
            if len(avg_hacker_err) == len(feature_names):
                sorted_idx = np.argsort(avg_hacker_err)[::-1][:10] # Top 10
                top_feats = [feature_names[i] for i in sorted_idx]
                top_errs = avg_hacker_err[sorted_idx]

                plt.figure(figsize=(12, 6))
                # Warning Fix: Added hue=top_feats and legend=False
                sns.barplot(x=top_errs, y=top_feats, hue=top_feats, palette='viridis', legend=False)
                plt.title(f'{model_name}: Top 10 Features Contributing to Anomaly Score (Hacker Data)')
                plt.xlabel('Mean Squared Error Contribution')
                plt.tight_layout()
                plt.savefig(os.path.join(save_dir, '06_feature_contribution.png'))
                plt.close()

    # 7. Threshold Sensitivity (Line Plot)
    plt.figure(figsize=(10, 6))
    percentiles = np.arange(90, 100, 0.5)
    f1_scores = []
    precs = []
    recs = []
    
    for p in percentiles:
        th = np.percentile(train_mse, p)
        pred = (test_mse > th).astype(int)
        f1_scores.append(f1_score(y_test, pred, zero_division=0))
        precs.append(precision_score(y_test, pred, zero_division=0))
        recs.append(recall_score(y_test, pred, zero_division=0))

    plt.plot(percentiles, f1_scores, label='F1 Score', marker='o')
    plt.plot(percentiles, precs, label='Precision', linestyle='--')
    plt.plot(percentiles, recs, label='Recall', linestyle=':')
    plt.xlabel('Threshold Percentile (on Train Data)')
    plt.ylabel('Score')
    plt.title(f'{model_name}: Performance vs Threshold')
    plt.legend()
    plt.grid(True)
    plt.savefig(os.path.join(save_dir, '07_threshold_sensitivity.png'))
    plt.close()

    # 8. t-SNE Visualization
    print(f"[INFO] Calculating t-SNE for {model_name}...")
    n_normal = 2000
    normal_indices = np.where(y_test == 0)[0]
    hacker_indices = np.where(y_test == 1)[0]
    
    if len(normal_indices) > n_normal:
        selected_normal = np.random.choice(normal_indices, n_normal, replace=False)
    else:
        selected_normal = normal_indices
        
    selected_indices = np.concatenate([selected_normal, hacker_indices])
    tsne_input = latent_vecs[selected_indices]
    tsne_labels = y_test[selected_indices]

    tsne = TSNE(n_components=2, random_state=42, perplexity=30, init='pca', learning_rate='auto')
    z_tsne = tsne.fit_transform(tsne_input)

    plt.figure(figsize=(10, 8))
    plt.scatter(z_tsne[tsne_labels==0, 0], z_tsne[tsne_labels==0, 1], c='blue', s=10, alpha=0.3, label='Normal')
    plt.scatter(z_tsne[tsne_labels==1, 0], z_tsne[tsne_labels==1, 1], c='red', s=40, alpha=0.9, label='Hacker')
    plt.title(f'{model_name} Latent Space t-SNE')
    plt.legend()
    plt.savefig(os.path.join(save_dir, '08_tsne.png'))
    plt.close()
    
    print(f"[INFO] Plots saved in {save_dir}/")