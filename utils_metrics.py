import numpy as np
from sklearn.metrics import confusion_matrix, precision_score, recall_score, f1_score

def print_anomaly_metrics(y_true, test_mse_scores, train_mse_scores, threshold_percentile=95):
    """
    Calculates and prints anomaly detection metrics based on a threshold 
    derived from the training set (normal data).
    """
    # 1. Determine Threshold (e.g., Top 5% of normal errors are considered anomalies)
    threshold = np.percentile(train_mse_scores, threshold_percentile)
    
    # 2. Generate Predictions (1 = Anomaly/Hacker, 0 = Normal)
    y_pred = (test_mse_scores > threshold).astype(int)
    
    # 3. Calculate Metrics
    cm = confusion_matrix(y_true, y_pred)
    tn, fp, fn, tp = cm.ravel()
    
    precision = precision_score(y_true, y_pred, zero_division=0)
    recall = recall_score(y_true, y_pred, zero_division=0)
    f1 = f1_score(y_true, y_pred, zero_division=0)
    
    # False Alarm Rate (False Positive Rate) = FP / (FP + TN)
    far = fp / (fp + tn) if (fp + tn) > 0 else 0.0

    print("=" * 60)
    print(f"ANOMALY DETECTION METRICS (Threshold: {threshold:.6f} | {threshold_percentile}th percentile)")
    print("=" * 60)
    print(f"Confusion Matrix:")
    print(f" [ TN: {tn:<5} | FP: {fp:<5} ] (Actual Normal)")
    print(f" [ FN: {fn:<5} | TP: {tp:<5} ] (Actual Hacker)")
    print("-" * 60)
    print(f"Precision       : {precision:.4f}")
    print(f"Recall          : {recall:.4f}")
    print(f"F1-Score        : {f1:.4f}")
    print(f"False Alarm Rate: {far:.4f}")
    print("=" * 60)
    
    return cm, threshold