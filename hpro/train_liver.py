import pandas as pd
import torch
import torch.nn as nn
import torch.optim as optim
import matplotlib.pyplot as plt
import numpy as np

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import joblib
import rtdl


df = pd.read_csv("datasets/liver.csv")

X = df.iloc[:, :-1].values
y = df.iloc[:, -1].values


print("NaN in X:", np.isnan(X).any())
print("NaN in y:", np.isnan(y).any())

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)


scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)
X_test = scaler.transform(X_test)

joblib.dump(scaler, "scalers/scaler_liver.pkl")


X_train = torch.tensor(X_train, dtype=torch.float32)
y_train = torch.tensor(y_train, dtype=torch.float32).unsqueeze(1)


model = rtdl.FTTransformer.make_default(
    n_num_features=X_train.shape[1],
    cat_cardinalities=[],
    d_out=1,
)

criterion = nn.BCEWithLogitsLoss()
optimizer = optim.AdamW(model.parameters(), lr=0.001)


epochs = 50
train_losses = []
train_accuracies = []

for epoch in range(epochs):
    model.train()

    pred = model(X_train, None)
    loss = criterion(pred, y_train)

    optimizer.zero_grad()
    loss.backward()
    optimizer.step()

    # Store loss
    train_losses.append(loss.item())

    # Accuracy calculation
    with torch.no_grad():
        probs = torch.sigmoid(pred)
        preds = (probs >= 0.5).float()
        acc = (preds == y_train).float().mean().item()
        train_accuracies.append(acc)

    print(f"Epoch {epoch+1}/{epochs} | Loss: {loss.item():.4f} | Accuracy: {acc:.4f}")


torch.save(model.state_dict(), "models/ft_liver.pth")
print("\n Liver model trained and saved!")


print("\nBefore Training Accuracy:", train_accuracies[0])
print("After Training Accuracy:", train_accuracies[-1])


# Loss Graph
plt.figure()
plt.plot(train_losses)
plt.xlabel("Epochs")
plt.ylabel("Loss")
plt.title("Liver Model Training Loss Reduction")
plt.show()

# Accuracy Graph
plt.figure()
plt.plot(train_accuracies)
plt.xlabel("Epochs")
plt.ylabel("Accuracy")
plt.title("Liver Model Accuracy Improvement")
plt.show()


