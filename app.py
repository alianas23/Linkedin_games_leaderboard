import streamlit as st
import pandas as pd

st.set_page_config(page_title="Friends Game Leaderboard", layout="wide")
st.title("🎮 Friends Daily & All-time Games Leaderboard")

# ---- Load the pre-parsed CSV (updated by you via parser) ----
# Put leaderboard.csv inside your repo (e.g., in a 'data' folder)
CSV_PATH = "leaderboard.csv"
df = pd.read_csv(CSV_PATH)

# ---- Preprocess ----
df["Date_dt"] = pd.to_datetime(df["Date"], format="%d/%m/%y", errors="coerce")
df["Seconds"] = df["Score"].apply(lambda x: int(x.split(":")[0])*60 + int(x.split(":")[1]))

# ---- Toggle between Daily and All-time ----
view_mode = st.radio("Choose leaderboard view:", ["Daily", "All-time"], horizontal=True)

if view_mode == "Daily":
    latest_date = df["Date_dt"].max()
    selected_date = st.date_input(
        "Select date for leaderboard",
        value=latest_date,
        min_value=df["Date_dt"].min(),
        max_value=latest_date
    )

    df_day = df[df["Date_dt"] == pd.to_datetime(selected_date)].copy()

    if df_day.empty:
        st.warning(f"No game results found for {selected_date.strftime('%d/%m/%Y')}.")
    else:
        st.write(f"### Leaderboards for {selected_date.strftime('%d/%m/%Y')}")
        
        for game in df_day["Game"].unique():
            st.write(f"## 🏆 {game} Leaderboard")
            gdf = df_day[df_day["Game"] == game].copy()

            gdf["Rank"] = gdf["Seconds"].rank(method="min").astype(int)
            gdf["Edition"] = gdf.apply(
                lambda row: f"{row['Game']} #{int(row['Edition_num'])}" if pd.notna(row['Edition_num']) else row['Game'],
                axis=1
            )

            display_df = gdf.sort_values("Rank")[["Rank", "Player", "Edition", "Score"]].reset_index(drop=True)
            st.dataframe(display_df, use_container_width=True)

else:  # All-time leaderboard
    st.write("### 🌍 All-time Leaderboards")

    for game in df["Game"].unique():
        st.write(f"## 🏆 {game} All-time Leaderboard")
        gdf = df[df["Game"] == game].copy()

        avg_df = gdf.groupby("Player")["Seconds"].mean().reset_index()
        avg_df["Rank"] = avg_df["Seconds"].rank(method="min").astype(int)
        avg_df["Avg Score"] = avg_df["Seconds"].apply(lambda s: f"{int(s//60)}:{int(s%60):02d}")

        display_df = avg_df.sort_values("Rank")[["Rank", "Player", "Avg Score"]].reset_index(drop=True)
        st.dataframe(display_df, use_container_width=True)
