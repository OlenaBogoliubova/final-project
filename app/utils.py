import joblib, logging
def load_model(path="model/model.pkl"):
    logging.info(f"Loading model from {path}")
    return joblib.load(path)
