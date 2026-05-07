import rtdl
import torch
import pandas as pd
import numpy as np
import joblib
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix

# Function to evaluate model
def evaluate_model(dataset_path, model_path, scaler_path, name):
    df = pd.read_csv(dataset_path)

    X = df.iloc[:, :-1].values
    y = df.iloc[:, -1].values

    # Load scaler
    scaler = joblib.load(scaler_path)
    X = scaler.transform(X)
           
           # Create model architecture first
    model = rtdl.FTTransformer.make_default(
    n_num_features=X.shape[1],
    cat_cardinalities=[],
    last_layer_query_idx=[-1],
    d_out=1
)

# Load weights
    model.load_state_dict(torch.load(model_path))

    model.eval()

    

    # Prediction
    with torch.no_grad():
        X_tensor = torch.tensor(X, dtype=torch.float32).contiguous()

        logits = model(X_tensor, None).squeeze()

        probs = torch.sigmoid(logits).numpy()
        preds = (probs >= 0.5).astype(int)

    # Metrics
    acc = accuracy_score(y, preds)
    prec = precision_score(y, preds)
    rec = recall_score(y, preds)
    f1 = f1_score(y, preds)
    cm = confusion_matrix(y, preds)

    print(f"\n{name} Results:")
    print("Accuracy:", acc)
    print("Precision:", prec)
    print("Recall:", rec)
    print("F1 Score:", f1)

    # Confusion Matrix Plot
    plt.figure(figsize=(5,4))
    sns.heatmap(cm, annot=True, fmt='d')
    plt.title(f"{name} Confusion Matrix")
    plt.xlabel("Predicted")
    plt.ylabel("Actual")
    plt.show()

    return acc, prec, rec, f1


# === RUN FOR ALL 3 DISEASES ===

heart = evaluate_model(
    "datasets/heart.csv",
    "models/ft_heart.pth",
    "scalers/scaler_heart.pkl",
    "Heart Disease"
)

diabetes = evaluate_model(
    "datasets/diabetes.csv",
    "models/ft_diabetes.pth",
    "scalers/scaler_diabetes.pkl",
    "Diabetes"
)

liver = evaluate_model(
    "datasets/liver.csv",
    "models/ft_liver.pth",
    "scalers/scaler_liver.pkl",
    "Liver Disease"
)
