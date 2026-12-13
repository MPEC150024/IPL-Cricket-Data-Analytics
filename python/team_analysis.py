
import pandas as pd

df = pd.read_csv("Dataset/IPL.csv", low_memory=False)

print("\n===== MATCH WINNER DATA CHECK =====")

print("\nMatch Won By:")
print(df["match_won_by"].value_counts().head(15))

print("\nWin Outcome:")
print(df["win_outcome"].value_counts())

print("\nUnique Match IDs:")
print(df["match_id"].nunique())

print("\n===== CHECK COMPLETED =====")

