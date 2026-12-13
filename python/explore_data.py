
import pandas as pd

# Load IPL dataset
df = pd.read_csv("Dataset/IPL.csv")

# Display first 5 rows
print("\n--- FIRST 5 ROWS ---")
print(df.head())

# Display column names
print("\n--- COLUMN NAMES ---")
print(df.columns.tolist())

# Dataset information
print("\n--- DATASET INFORMATION ---")
print(df.info())

# Total rows and columns
print("\n--- DATASET SHAPE ---")
print(df.shape)
