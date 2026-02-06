import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

# Set the style to a professional dark theme
plt.style.use('dark_background')
sns.set_palette("bright")

# Custom colors for a premium look
colors = ['#FF9933', '#FFFFFF', '#138808', '#00008B', '#FFD700', '#C0C0C0', '#cd7f32', 
          '#FF1493', '#00BFFF', '#32CD32']

def clean_data(df):
    """Cleans the dataframe by standardizing team names and handling known issues."""
    # Fix Rising Pune Supergiants issue
    df['batting_team'] = df['batting_team'].replace('Rising Pune Supergiants', 'Rising Pune Supergiant')
    
    # We could do more team merging here (e.g. Delhi Capitals/Daredevils), 
    # but per plan we are keeping them distinct unless asked.
    return df

def create_dashboard(file_path, output_path='ipl_dashboard.png'):
    print("Loading data...")
    try:
        df = pd.read_csv(file_path)
    except FileNotFoundError:
        print(f"Error: File not found at {file_path}")
        return

    df = clean_data(df)
    print("Data loaded and cleaned.")

    # Create figure and grid spec
    fig = plt.figure(figsize=(20, 14), facecolor='#121212')
    gs = fig.add_gridspec(2, 2, hspace=0.3, wspace=0.2)
    
    # Title
    fig.suptitle('IPL Analysis Dashboard (2008 - 2022)', fontsize=32, color='white', weight='bold', y=0.96)
    
    # --- Plot 1: Top 10 Run Scorers ---
    ax1 = fig.add_subplot(gs[0, 0])
    
    # Agregate runs by batter
    batter_runs = df.groupby('batter')['batsman_run'].sum().sort_values(ascending=False).head(10)
    
    sns.barplot(x=batter_runs.values, y=batter_runs.index, ax=ax1, palette='magma', hue=batter_runs.index, legend=False)
    
    ax1.set_title('Top 10 Run Scorers', fontsize=18, pad=15, color='#F0F0F0')
    ax1.set_xlabel('Total Runs', fontsize=12)
    ax1.set_ylabel('')
    ax1.tick_params(colors='#CCCCCC')
    
    # Add labels to bars
    for i, v in enumerate(batter_runs.values):
        ax1.text(v + 100, i, str(v), color='white', va='center', fontweight='bold')

    # --- Plot 2: Top 10 Wicket Takers ---
    ax2 = fig.add_subplot(gs[0, 1])
    
    # Filter for wickets (exclude run outs, retired hurt etc for "Bowler's wicket")
    # 'iswicket_delivery' includes run outs. 'dismisal_kind' helps differentiate.
    # Wickets credited to bowler: caught, bowled, lbw, stumped, caught and bowled, hit wicket
    bowler_wickets_kinds = ['caught', 'bowled', 'lbw', 'stumped', 'caught and bowled', 'hit wicket']
    mask_wickets = df['dismisal_kind'].isin(bowler_wickets_kinds)
    
    bowler_wickets = df[mask_wickets].groupby('bowler')['iswicket_delivery'].sum().sort_values(ascending=False).head(10)
    
    sns.barplot(x=bowler_wickets.values, y=bowler_wickets.index, ax=ax2, palette='viridis', hue=bowler_wickets.index, legend=False)
    
    ax2.set_title('Top 10 Wicket Takers', fontsize=18, pad=15, color='#F0F0F0')
    ax2.set_xlabel('Total Wickets', fontsize=12)
    ax2.set_ylabel('')
    ax2.tick_params(colors='#CCCCCC')

    for i, v in enumerate(bowler_wickets.values):
        ax2.text(v + 2, i, str(v), color='white', va='center', fontweight='bold')

    # --- Plot 3: Average Runs per Over (Scoring Rate Analysis) ---
    ax3 = fig.add_subplot(gs[1, 0])
    
    # Group by over number (0-19) and calculate average total runs (batsman + extras)
    # Note: 'overs' in CSV is likely 0-indexed (0.1 to 19.6 for a full match). 
    # Let's verify grouping.
    
    # Aggregating sum of runs per over index across all matches, then dividing by count of valid balls isn't quite "Runs per Over".
    # Better: Sum total runs for each over number across history / Total count of that over number occurring (approx)
    # Or simpler: Average Runs scored in Over X across all innings.
    
    # Let's aggregate by (match_id, innings, overs) -> sum(total_run) -> then mean by overs
    
    over_summary = df.groupby(['id', 'innings', 'overs'])['total_run'].sum().reset_index()
    avg_runs_per_over = over_summary.groupby('overs')['total_run'].mean()
    
    # Create the line plot
    # x axis is 0-19, map to 1-20 for display
    x_overs = avg_runs_per_over.index + 1
    
    ax3.plot(x_overs, avg_runs_per_over.values, marker='o', linestyle='-', linewidth=3, color='#00BFFF')
    ax3.fill_between(x_overs, avg_runs_per_over.values, alpha=0.2, color='#00BFFF')
    
    ax3.set_title('Average Runs Scored per Over', fontsize=18, pad=15, color='#F0F0F0')
    ax3.set_xlabel('Over Number (1-20)', fontsize=12)
    ax3.set_ylabel('Average Runs', fontsize=12)
    ax3.set_xticks(range(1, 21))
    ax3.grid(True, linestyle='--', alpha=0.3)
    ax3.tick_params(colors='#CCCCCC')


    # --- Plot 4: Dismissal Kind Distribution ---
    ax4 = fig.add_subplot(gs[1, 1])
    
    dismissal_counts = df['dismisal_kind'].value_counts().head(6) 
    # Taking top 6 to avoid clutter, label the rest as 'Other' if needed, but top 6 covers most.
    
    wedges, texts, autotexts = ax4.pie(dismissal_counts.values, labels=dismissal_counts.index, 
                                       autopct='%1.1f%%', startangle=140, pctdistance=0.85, 
                                       colors=sns.color_palette('pastel'), 
                                       textprops=dict(color="white"), explode=[0.05]*len(dismissal_counts))
    
    # Draw circle for Donut Chart
    centre_circle = plt.Circle((0,0),0.70,fc='#121212')
    fig.gca().add_artist(centre_circle)
    
    ax4.set_title('Types of Dismissals', fontsize=18, pad=15, color='#F0F0F0')


    # --- Final Touches ---
    plt.figtext(0.5, 0.02, 'Generated by Antigravity | Data: IPL 2008-2022', ha='center', fontsize=12, color='gray')
    
    output_full_path = output_path
    plt.savefig(output_full_path, dpi=300, bbox_inches='tight', facecolor='#121212')
    print(f"Dashboard saved successfully to {output_full_path}")
    plt.close()

if __name__ == "__main__":
    file_path = r'c:\Users\vpuri\Desktop\ipl-dashboard\ipl_ball_by_ball_2008_2022.csv'
    create_dashboard(file_path)
