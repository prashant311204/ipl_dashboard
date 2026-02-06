import pandas as pd

file_path = r'c:\Users\vpuri\Desktop\ipl-dashboard\ipl_ball_by_ball_2008_2022.csv'

try:
    df = pd.read_csv(file_path)
    print(f"Loaded data with {len(df)} rows.")
    
    print("\nColumns:")
    print(df.columns.tolist())
    
    print("\nUnique Batting Teams:")
    print(df['batting_team'].unique())
    
    print("\nUnique Dismissal Kinds:")
    print(df['dismisal_kind'].unique())
    
    print("\nMissing Values:")
    print(df.isnull().sum())
    
    # Check if we can group by id
    matches = df['id'].nunique()
    print(f"\nTotal Matches: {matches}")
    
except Exception as e:
    print(f"Error: {e}")
