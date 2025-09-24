import streamlit as st
import re
import pandas as pd

st.set_page_config(page_title="Friends Game Leaderboard", layout="wide")
st.title("🎮 Friends Daily Games Leaderboard")

GAME_RULES = {
    "Zip": {"metric": "time", "lower_is_better": True},
    "Queens": {"metric": "time", "lower_is_better": True},
    "Tango": {"metric": "time", "lower_is_better": True},
    "Mini Sudoku": {"metric": "time", "lower_is_better": True}
}

uploaded_file = st.file_uploader("Upload exported WhatsApp chat (.txt)", type="txt")

if uploaded_file:
    text = uploaded_file.read().decode("utf-8")
    lines = text.splitlines()
    
    data = []
    current_msg_lines = []
    current_date = current_player = None

    timestamp_pattern = re.compile(r"(\d{2}/\d{2}/\d{2}), (\d{1,2}:\d{2}\s?[ap]m) - (.*?): (.*)", re.IGNORECASE)

    for line in lines:
        ts_match = timestamp_pattern.match(line)
        if ts_match:
            if current_msg_lines:
                full_msg = " ".join(current_msg_lines)
                game_detected = None
                for g in GAME_RULES.keys():
                    if re.search(g, full_msg, re.IGNORECASE):
                        game_detected = g
                        break
                if game_detected:
                    edition_match = re.search(r"#(\d+)", full_msg)
                    edition = int(edition_match.group(1)) if edition_match else None
                    score_match = re.search(r"\|?\s?(\d{1,2}:\d{2})", full_msg)
                    score = score_match.group(1) if score_match else None
                    if score:
                        data.append([current_date, current_player, game_detected, edition, score])
            
            current_date, time_str, current_player, first_line = ts_match.groups()
            current_msg_lines = [first_line]
        else:
            if line.strip() != "":
                current_msg_lines.append(line.strip())
    
    if current_msg_lines:
        full_msg = " ".join(current_msg_lines)
        game_detected = None
        for g in GAME_RULES.keys():
            if re.search(g, full_msg, re.IGNORECASE):
                game_detected = g
                break
        if game_detected:
            edition_match = re.search(r"#(\d+)", full_msg)
            edition = int(edition_match.group(1)) if edition_match else None
            score_match = re.search(r"\|?\s?(\d{1,2}:\d{2})", full_msg)
            score = score_match.group(1) if score_match else None
            if score:
                data.append([current_date, current_player, game_detected, edition, score])

    if data:
        df = pd.DataFrame(data, columns=["Date", "Player", "Game", "Edition_num", "Score"])
        df["Date_dt"] = pd.to_datetime(df["Date"], format="%d/%m/%y")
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
                
                                # Convert Seconds to Rank (whole number)
                gdf["Seconds"] = gdf["Score"].apply(lambda x: int(x.split(":")[0])*60 + int(x.split(":")[1]))
                gdf["Rank"] = gdf["Seconds"].rank(method="min").astype(int)

                # Format Edition nicely as string
                gdf["Edition"] = gdf["Game"] + " #" + gdf["Edition_num"].astype(int).astype(str)

                # Sort by Rank and reset index for display
                display_df = gdf.sort_values("Rank")[["Rank", "Player", "Edition", "Score"]].reset_index(drop=True)

                # Display in Streamlit
                st.dataframe(display_df, use_container_width=True)



