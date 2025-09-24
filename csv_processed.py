import re
import pandas as pd

# -------------------------
# CONFIGURE GAME RULES
# -------------------------
GAME_RULES = {
    "Zip": {"metric": "time", "lower_is_better": True},
    "Queens": {"metric": "time", "lower_is_better": True},
    "Tango": {"metric": "time", "lower_is_better": True},
    "Mini Sudoku": {"metric": "time", "lower_is_better": True}
}

# -------------------------
# INPUT FILE
# -------------------------
chat_file = "whatsapp_chat.txt"  # Replace with your exported chat file

with open(chat_file, "r", encoding="utf-8") as f:
    lines = f.read().splitlines()

# -------------------------
# PARSE CHAT
# -------------------------
data = []
current_msg_lines = []
current_date = current_player = None

# WhatsApp timestamp pattern
timestamp_pattern = re.compile(
    r"(\d{2}/\d{2}/\d{2}), (\d{1,2}:\d{2}\s?[ap]m) - (.*?): (.*)", re.IGNORECASE
)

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

# Handle the last message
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

# -------------------------
# CREATE DATAFRAME
# -------------------------
if data:
    df = pd.DataFrame(data, columns=["Date", "Player", "Game", "Edition_num", "Score"])
    
    # Convert Date to datetime
    df["Date_dt"] = pd.to_datetime(df["Date"], format="%d/%m/%y")
    
    # Convert Score "MM:SS" to total seconds
    # Convert Score to seconds
    def parse_score(s):
        try:
            minutes, seconds = map(int, s.split(":"))
            return minutes*60 + seconds
        except:
            return None

    df["Seconds"] = df["Score"].apply(parse_score)

    # Drop rows with invalid Seconds
    df = df.dropna(subset=["Seconds"]).copy()

    # Rank safely
    df["Rank"] = df.groupby(["Date", "Game"])["Seconds"].rank(method="min").astype(int)

    # Optional: format Edition string
    df["Edition_num"] = df["Edition_num"].fillna(0)
    df["Edition"] = df["Game"] + " #" + df["Edition_num"].astype(int).astype(str)

    
    # Sort nicely
    df = df.sort_values(["Date_dt", "Game", "Rank"]).reset_index(drop=True)
    
    # Save leaderboard CSV
    df.to_csv("leaderboard.csv", index=False)
    print("leaderboard.csv generated successfully!")

else:
    print("No game data found in the chat.")
