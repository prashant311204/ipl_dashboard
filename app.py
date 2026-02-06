import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Set page config
st.set_page_config(page_title="IPL Analytics Dashboard", page_icon="🏏", layout="wide")

# Constants
FILE_PATH = r'c:\Users\vpuri\Desktop\ipl-dashboard\ipl_ball_by_ball_2008_2022.csv'

@st.cache_data
def load_data():
    try:
        df = pd.read_csv(FILE_PATH)
        # Data Cleaning
        df['batting_team'] = df['batting_team'].replace('Rising Pune Supergiants', 'Rising Pune Supergiant')
        
        # Extract Season/Year logic
        # The 'id' often correlates with year, or we might need a separate mapping. 
        # For this dataset, let's assume 'id' can map to a season or we treat 'id' as match units.
        # Actually, extracting 'Season' from just ball-by-ball without a matches file is tricky.
        # But wait, usually the first few digits of ID or a separate column match date exists.
        # Let's check columns again: ['id', 'innings', ...]. 
        # Without a date column, exact Year is hard. 
        # HOWEVER, the user said "2008 to 2022".
        # Let's keep it simple: Filter by 'Batting Team' and 'Match ID' count as a proxy for time if needed,
        # OR just act on the aggregate data for now. 
        # OPTION: We can't easily extract Year from just this CSV without external metadata or map.
        # Let's handle "All Time" analysis primarily, and filter by Team.
        return df
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return pd.DataFrame()

df = load_data()

if df.empty:
    st.stop()

# --- Sidebar ---
st.sidebar.header("Configuration")

# Team Filter
teams = sorted(df['batting_team'].unique())
selected_teams = st.sidebar.multiselect("Select Teams", teams, default=teams[:2])

# Filter Data based on selection (if any selected, else show all)
if selected_teams:
    filtered_df = df[df['batting_team'].isin(selected_teams) | df['bowler'].isin(selected_teams)] # Approx filtering
    # Better: Filter where batting_team is in selection (for batting stats)
    batting_df = df[df['batting_team'].isin(selected_teams)]
else:
    batting_df = df

st.title("🏏 IPL Analytics Dashboard (2008 - 2022)")
st.markdown("Interactive insights into the Indian Premier League.")

# --- KPIs ---
col1, col2, col3, col4 = st.columns(4)

total_runs = batting_df['total_run'].sum()
total_wickets = batting_df[batting_df['iswicket_delivery'] == 1].shape[0]
total_sixes = batting_df[batting_df['batsman_run'] == 6].shape[0]
total_fours = batting_df[batting_df['batsman_run'] == 4].shape[0]

with col1:
    st.metric("Total Runs", f"{total_runs:,.0f}")
with col2:
    st.metric("Total Wickets", f"{total_wickets:,.0f}")
with col3:
    st.metric("Total Sixes", f"{total_sixes:,.0f}")
with col4:
    st.metric("Total Fours", f"{total_fours:,.0f}")

st.markdown("---")

# --- Charts Row 1 ---
col_chart1, col_chart2 = st.columns(2)

with col_chart1:
    st.subheader("Top Run Scorers")
    batter_runs = batting_df.groupby('batter')['batsman_run'].sum().sort_values(ascending=False).head(10).reset_index()
    fig_bat = px.bar(batter_runs, x='batsman_run', y='batter', orientation='h', 
                     title="Most Runs", color='batsman_run', color_continuous_scale='Viridis')
    st.plotly_chart(fig_bat, use_container_width=True)

with col_chart2:
    st.subheader("Top Wicket Takers")
    # For bowling, we should technically look at 'bowler' regardless of batting team filter, 
    # but consistency implies we look at matches involving these teams.
    # For now, let's just take the filtered dataset (which filters by Batting Team, so we see bowlers AGAINST the selected teams).
    # That might be confusing. Let's stick to global data for Bowlers if no specific team filter logic is requested.
    # OR better: Apply filter to the dataset generally.
    
    dismissal_kinds = ['caught', 'bowled', 'lbw', 'stumped', 'caught and bowled', 'hit wicket']
    wicket_df = batting_df[batting_df['dismisal_kind'].isin(dismissal_kinds)]
    bowler_wickets = wicket_df.groupby('bowler')['iswicket_delivery'].sum().sort_values(ascending=False).head(10).reset_index()
    
    fig_bowl = px.bar(bowler_wickets, x='iswicket_delivery', y='bowler', orientation='h',
                      title="Most Wickets", color='iswicket_delivery', color_continuous_scale='Magma')
    st.plotly_chart(fig_bowl, use_container_width=True)

# --- Charts Row 2 ---
col_chart3, col_chart4 = st.columns(2)

with col_chart3:
    st.subheader("Run Distribution by Over")
    # Avg runs per over number
    over_stats = batting_df.groupby('overs')['total_run'].mean().reset_index()
    # 'overs' is 0-19, let's map to 1-20
    over_stats['Over Number'] = over_stats['overs'] + 1
    
    fig_line = px.line(over_stats, x='Over Number', y='total_run', markers=True,
                       title="Average Runs per Over", labels={'total_run': 'Avg Runs'})
    st.plotly_chart(fig_line, use_container_width=True)

with col_chart4:
    st.subheader("Dismissal analysis")
    dismissal_counts = batting_df['dismisal_kind'].value_counts().head(5).reset_index()
    dismissal_counts.columns = ['Type', 'Count']
    
    fig_pie = px.pie(dismissal_counts, values='Count', names='Type', title="Top Dismissal Types", hole=0.4)
    st.plotly_chart(fig_pie, use_container_width=True)

# --- Detailed Data View ---
with st.expander("View Raw Data"):
    st.dataframe(batting_df.head(100))

st.sidebar.info("Select teams to filter the batting statistics.")
