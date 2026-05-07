import torch
import joblib
from rtdl import FTTransformer

models = {}
scalers = {}


def load_model_and_scaler(model_path, scaler_path, input_dim):

    if scaler_path not in scalers:
        scalers[scaler_path] = joblib.load(scaler_path)

    
    if model_path not in models:

        model = FTTransformer.make_default(
            n_num_features=input_dim,
            cat_cardinalities=[],
            d_out=1
        )

        state_dict = torch.load(model_path, map_location="cpu")
        model.load_state_dict(state_dict)

        model.eval()
        models[model_path] = model

    return models[model_path], scalers[scaler_path]


# ---------- MAIN FUNCTION ----------
def predict_disease(model_path, scaler_path, X):

    model, scaler = load_model_and_scaler(
        model_path,
        scaler_path,
        len(X)
    )

    X_scaled = scaler.transform([X])
    X_tensor = torch.tensor(X_scaled).float()

    with torch.no_grad():
        output = model(X_tensor, None)
        prob = torch.sigmoid(output).item()

    prediction = "Positive" if prob > 0.5 else "Negative"

    return prediction, prob