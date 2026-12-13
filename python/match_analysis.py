
import pandas as pd
import os

# Load IPL Dataset
df = pd.read_csv("Dataset/IPL.csv")

# Remove duplicate ball records
matches = df.drop_duplicates(subset="match_id").copy()

print("\n===== IPL MATCH ANALYSIS =====")

# Total Matches
print("\nTotal Matches:")
print(matches["match_id"].nunique())

# Season Wise Matches
print("\nMatches Played Each Season:")
print(matches.groupby("season")["match_id"].nunique())

# Venue Wise Matches
print("\nTop 10 Venues:")
print(matches["venue"].value_counts().head(10))

# Toss Decisions
print("\nToss Decisions:")
print(matches["toss_decision"].value_counts())

# Match Results
print("\nMatch Result Types:")
print(matches["result_type"].value_counts())

# Save Results
os.makedirs("Output", exist_ok=True)

matches.to_csv("Output/match_analysis.csv", index=False)

print("\n===== MATCH ANALYSIS COMPLETED =====")
