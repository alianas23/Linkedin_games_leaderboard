import streamlit as st
import pandas as pd

# --- Streamlit page config ---
st.set_page_config(page_title="Friends Game Leaderboard", layout="wide")
st.title("🎮 Friends Daily Games Leaderboard")

# --- Load preprocessed leaderboard CSV ---
try:
    df = pd.read_csv("leaderboard.csv")
except FileNotFoundError:
    st.error("Leaderboard CSV not found. Please upload 'leaderboard.csv' in the app folder.")
    st.stop()

# Ensure the Date column is datetime
df["Date_dt"] = pd.to_datetime(df["Date"], format="%d/%m/%y")
if df.empty:
    st.info("Leaderboard data is empty. Please update 'leaderboard.csv'.")
    st.stop()

latest_date = df["Date_dt"].max()

# --- Date picker ---
selected_date = st.date_input(
    "Select date for leaderboard",
    value=latest_date,
    min_value=df["Date_dt"].min(),
    max_value=latest_date
)

# Filter leaderboard for selected date
df_day = df[df["Date_dt"] == pd.to_datetime(selected_date)].copy()

if df_day.empty:
    st.warning(f"No game results found for {selected_date.strftime('%d/%m/%Y')}.")
else:
    st.write(f"### Leaderboards for {selected_date.strftime('%d/%m/%Y')}")
    
    # Display leaderboard for each game
    for game in df_day["Game"].unique():
        st.write(f"## 🏆 {game} Leaderboard")
        gdf = df_day[df_day["Game"] == game].copy()
        
        # Convert "MM:SS" Score to total seconds for ranking
        gdf["Seconds"] = gdf["Score"].apply(lambda x: int(x.split(":")[0])*60 + int(x.split(":")[1]))
        gdf["Rank"] = gdf["Seconds"].rank(method="min").astype(int)
        
        # Format edition nicely
        gdf["Edition"] = gdf["Game"] + " #" + gdf["Edition_num"].astype(int).astype(str)
        
        # Prepare DataFrame for display (drop index)
        display_df = gdf.sort_values("Rank")[["Rank", "Player", "Edition", "Score"]].reset_index(drop=True)
        
        # Show leaderboard table
        st.table(display_df.to_dict("records"))
