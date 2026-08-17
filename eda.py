import pandas as pd

# Load cleaned dataset
data = pd.read_csv("dataset/cleaned_dataset.csv")

print("Dataset Shape:", data.shape)

print("\nColumn Names:")
print(data.columns)

print("\nData Types:")
print(data.dtypes)

print("\nMissing Values:")
print(data.isnull().sum())

print("\nAttack Distribution:")
print(data["Label"].value_counts())