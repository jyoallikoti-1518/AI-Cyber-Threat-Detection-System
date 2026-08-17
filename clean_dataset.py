import pandas as pd
import numpy as np

# Load the merged dataset
data = pd.read_csv("dataset/combined_dataset.csv")

print("Original Shape:", data.shape)

# Remove extra spaces from column names
data.columns = data.columns.str.strip()

# Check missing values
print("\nMissing Values:")
print(data.isnull().sum())

# Remove duplicate rows
data = data.drop_duplicates()

# Replace infinite values with NaN
data.replace([np.inf, -np.inf], np.nan, inplace=True)

# Remove rows containing NaN values
data = data.dropna()

print("\nCleaned Shape:", data.shape)

# Save the cleaned dataset
data.to_csv("dataset/cleaned_dataset.csv", index=False)

print("\n✅ Dataset cleaned successfully!")
print("Cleaned dataset saved as: dataset/cleaned_dataset.csv")