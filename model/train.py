from sklearn.linear_model import LogisticRegression
from sklearn.datasets import make_classification
import joblib, numpy as np

X, y = make_classification(n_samples=200, n_features=4, random_state=42)
model = LogisticRegression().fit(X, y)
joblib.dump(model, "model/model.pkl")
np.save("model/ref_data.npy", X)
print("Model trained and saved.")
