
import pandas as pd
import os

# Load IPL dataset
df = pd.read_csv("Dataset/IPL.csv", low_memory=False)

# Create output folder
os.makedirs("Output", exist_ok=True)

# ORANGE CAP - Top 10 Run Scorers
orange_cap = (
    df.groupby("batter")["batter_runs"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
    .reset_index()
)

orange_cap.columns = ["Player", "Total Runs"]

print("\n===== ORANGE CAP - TOP 10 =====")
print(orange_cap.to_string(index=False))

orange_cap.to_csv("Output/orange_cap.csv", index=False)

# PURPLE CAP - Top 10 Wicket Takers
purple_cap = (
    df.groupby("bowler")["bowler_wicket"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
    .reset_index()
)

purple_cap.columns = ["Player", "Total Wickets"]

print("\n===== PURPLE CAP - TOP 10 =====")
print(purple_cap.to_string(index=False))

purple_cap.to_csv("Output/purple_cap.csv", index=False)

print("\nAnalysis completed successfully!")
