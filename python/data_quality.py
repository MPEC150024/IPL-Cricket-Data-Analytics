
import pandas as pd

# Load IPL dataset
df = pd.read_csv("Dataset/IPL.csv", low_memory=False)

print("\n===== IPL DATA QUALITY REPORT =====")

# Total rows and columns
print("\nDataset Shape:")
print(df.shape)

# Duplicate records
print("\nDuplicate Records:")
print(df.duplicated().sum())

# Missing values
print("\nMissing Values:")
print(df.isnull().sum().sort_values(ascending=False).head(15))

# Available seasons
print("\nIPL Seasons:")
print(sorted(df["season"].dropna().unique()))

# Available teams
print("\nIPL Teams:")
print(sorted(df["batting_team"].dropna().unique()))

print("\n===== ANALYSIS COMPLETED =====")