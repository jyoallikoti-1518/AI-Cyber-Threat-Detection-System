import joblib

model = joblib.load("model/live_model.pkl")

print(model.feature_names_in_)