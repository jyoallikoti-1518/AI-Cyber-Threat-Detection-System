import pandas as pd
import glob
import os

# Folder containing all CSV files
folder_path = "dataset"

# Get all CSV files from the folder
csv_files = glob.glob(os.path.join(folder_path, "*.csv"))

# Create an empty list
dataframes = []

# Read each CSV file
for file in csv_files:
    print(f"Reading: {file}")
    df = pd.read_csv(file)
    dataframes.append(df)

# Merge all datasets
combined_dataset = pd.concat(dataframes, ignore_index=True)

# Save the merged dataset
combined_dataset.to_csv("dataset/combined_dataset.csv", index=False)

# Display information
print("\n✅ All CSV files merged successfully!")
print("Total Rows:", combined_dataset.shape[0])
print("Total Columns:", combined_dataset.shape[1])
print("Merged file saved as: dataset/combined_dataset.csv")