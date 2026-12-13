
import os
import re

import streamlit as st
import pandas as pd
import mysql.connector
import plotly.express as px

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="IPL Analytics Pro",
    page_icon="🏏",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# 2. CUSTOM BLUE THEME
# ==========================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: linear-gradient(135deg, #07111f, #0b1424, #101b2e);
    color: #edf3ff;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0b1526, #101d32);
    border-right: 1px solid rgba(148,163,184,.15);
}

h1, h2, h3 {
    color: #f4f7ff !important;
}

.hero {
    padding: 30px;
    border: 1px solid rgba(148,163,184,.20);
    border-radius: 20px;
    background: linear-gradient(120deg, rgba(30,64,175,.40), rgba(15,23,42,.90));
    margin-bottom: 25px;
    text-align: center;
}

.hero-kicker {
    color: #93c5fd;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 2px;
    text-align: center;
}

.hero-title {
    color: white;
    font-size: 36px;
    font-weight: 800;
    margin: 8px 0;
    text-align: center;
    width: 100%;
}

.hero-sub {
    color: #cbd5e1;
    font-size: 15px;
    text-align: center;
    width: 100%;
}

.metric-card {
    background: linear-gradient(145deg, #1e293b, #0f172a);
    border: 1px solid rgba(148,163,184,.20);
    border-radius: 16px;
    padding: 20px;
    min-height: 115px;
}

.metric-label {
    color: #9fb0c8;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 1px;
}

.metric-value {
    color: white;
    font-size: 30px;
    font-weight: 800;
    margin-top: 8px;
}

.metric-note {
    color: #7dd3fc;
    font-size: 11px;
}

.stButton > button {
    background: #1d4ed8;
    color: white;
    border-radius: 10px;
    font-weight: 700;
    border: none;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. DATABASE CONNECTION
# ==========================================

def get_db_config():

    try:
        secret = st.secrets.get("mysql", {})
    except Exception:
        secret = {}

    return {
        "host": secret.get("host", os.getenv("MYSQL_HOST", "localhost")),
        "user": secret.get("user", os.getenv("MYSQL_USER", "root")),
        "password": secret.get("password", "Devansh@2007"),
        "database": secret.get("database", os.getenv("MYSQL_DATABASE", "ipl_analysis")),
        "port": int(secret.get("port", os.getenv("MYSQL_PORT", 3306)))
    }


@st.cache_data(ttl=600)
def load_data():

    config = get_db_config()

    if not config["password"]:
        raise ValueError(
            "MySQL password missing hai. "
            ".streamlit/secrets.toml mein password set karein."
        )

    connection = mysql.connector.connect(**config)

    try:
        data = pd.read_sql(
            "SELECT * FROM IPL_Data",
            connection
        )
    finally:
        connection.close()

    if data.empty:
        raise ValueError("IPL_Data table empty hai.")

    return data


# ==========================================
# 4. HELPER FUNCTIONS
# ==========================================

def normalise(name):
    return re.sub(r"[^a-z0-9]", "", str(name).lower())


def find_col(data, candidates):

    lookup = {
        normalise(col): col
        for col in data.columns
    }

    for candidate in candidates:
        if normalise(candidate) in lookup:
            return lookup[normalise(candidate)]

    return None


def numeric_series(data, col):

    if not col:
        return pd.Series(0, index=data.index, dtype="float64")

    return pd.to_numeric(
        data[col],
        errors="coerce"
    ).fillna(0)


def unique_count(data, col):

    if col and col in data.columns:
        return data[col].nunique()

    return 0


def style_chart(fig):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#dbeafe"),
        margin=dict(l=20, r=20, t=55, b=20),
        height=380
    )

    return fig


# ==========================================
# 5. LOAD DATA
# ==========================================

try:

    df = load_data()

except Exception as error:

    st.error("Dashboard data load nahi ho paaya.")
    st.exception(error)

    st.info(
        "MySQL service running hai ya nahi, "
        "database aur table ka naam check karein."
    )

    st.stop()


# ==========================================
# 6. DETECT DATABASE COLUMNS
# ==========================================

match_col = find_col(
    df, ["match_id", "id", "matchid"]
)

season_col = find_col(
    df, ["season", "year"]
)

bat_team_col = find_col(
    df, ["batting_team", "bat_team"]
)

bowl_team_col = find_col(
    df, ["bowling_team", "bowl_team"]
)

venue_col = find_col(
    df, ["venue", "stadium", "ground"]
)

batter_col = find_col(
    df, ["batter", "batsman", "striker"]
)

bowler_col = find_col(
    df, ["bowler", "bowler_name"]
)

batter_runs_col = find_col(
    df, ["batsman_runs", "batter_runs", "runs_off_bat"]
)

total_runs_col = find_col(
    df, ["total_runs", "total_run", "runs_total"]
)

wicket_col = find_col(
    df, ["is_wicket", "wicket"]
)

dismissal_col = find_col(
    df, ["dismissal_kind", "wicket_type", "kind"]
)


# ==========================================
# 7. CALCULATE RUNS AND WICKETS
# ==========================================

if batter_runs_col:
    df["_runs"] = numeric_series(df, batter_runs_col)
elif total_runs_col:
    df["_runs"] = numeric_series(df, total_runs_col)
else:
    df["_runs"] = 0

if total_runs_col:
    df["_total_runs"] = numeric_series(df, total_runs_col)
else:
    df["_total_runs"] = df["_runs"]

if wicket_col:

    if pd.api.types.is_numeric_dtype(df[wicket_col]):
        df["_wicket"] = (
            numeric_series(df, wicket_col).clip(0, 1)
        )
    else:
        df["_wicket"] = df[wicket_col].notna().astype(int)

elif dismissal_col:
    df["_wicket"] = df[dismissal_col].notna().astype(int)

else:
    df["_wicket"] = 0


# ==========================================
# 8. SIDEBAR NAVIGATION
# ==========================================

st.sidebar.markdown("## 🏏 IPL DASHBOARD")
st.sidebar.caption("Cricket Data Intelligence Platform")

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Overview",
        "Batting Analytics",
        "Bowling Analytics",
        "Teams & Venues",
        "Data Explorer"
    ],
    key="ipl_main_navigation"
)


# ==========================================
# 9. SIDEBAR FILTERS
# ==========================================

filtered = df.copy()

if season_col:

    seasons = sorted(
        df[season_col].dropna().astype(str).unique()
    )

    selected_seasons = st.sidebar.multiselect(
        "Select Season",
        seasons,
        default=seasons
    )

    if selected_seasons:
        filtered = filtered[
            filtered[season_col].astype(str).isin(selected_seasons)
        ]

if bat_team_col:

    teams = sorted(
        filtered[bat_team_col].dropna().astype(str).unique()
    )

    selected_teams = st.sidebar.multiselect(
        "Select Batting Team",
        teams
    )

    if selected_teams:
        filtered = filtered[
            filtered[bat_team_col].astype(str).isin(selected_teams)
        ]

if venue_col:

    venues = sorted(
        filtered[venue_col].dropna().astype(str).unique()
    )

    selected_venues = st.sidebar.multiselect(
        "Select Venue",
        venues
    )

    if selected_venues:
        filtered = filtered[
            filtered[venue_col].astype(str).isin(selected_venues)
        ]

st.sidebar.divider()

st.sidebar.caption(
    f"Records: {len(filtered):,}"
)

if st.sidebar.button("Refresh Data"):
    st.cache_data.clear()
    st.rerun()



# ==========================================
# 10. MAIN DASHBOARD HEADER
# ==========================================

st.markdown("""
<div class="hero">
<div class="hero-kicker">
CRICKET • DATA • INSIGHTS
</div>
<div class="hero-title">
🏏 IPL Analytics Pro
</div>
<div class="hero-sub">
Advanced Cricket Intelligence & Performance Analytics
</div>
</div>
""", unsafe_allow_html=True)

# ==========================================
# 11. KPI CARDS
# ==========================================

total_matches = (
    unique_count(filtered, match_col)
    if match_col else len(filtered)
)

total_seasons = unique_count(filtered, season_col)
total_teams = unique_count(filtered, bat_team_col)
total_venues = unique_count(filtered, venue_col)

col1, col2, col3, col4 = st.columns(4)

metrics = [
    (col1, "TOTAL MATCHES", total_matches),
    (col2, "TOTAL SEASONS", total_seasons),
    (col3, "TOTAL TEAMS", total_teams),
    (col4, "TOTAL VENUES", total_venues)
]

for col, label, value in metrics:

    with col:

        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">{label}</div>
                <div class="metric-value">{value:,}</div>
                <div class="metric-note">IPL Data Insights</div>
            </div>
            """,
            unsafe_allow_html=True
        )


st.write("")


# ==========================================
# 12. OVERVIEW PAGE
# ==========================================

if page == "Overview":

    st.subheader("📊 Executive Overview")

    left, right = st.columns(2)

    with left:

        if season_col:

            season_data = filtered.copy()
            season_data["_season"] = season_data[season_col].astype(str)

            if match_col:

                season_data = (
                    season_data.groupby("_season")[match_col]
                    .nunique()
                    .reset_index(name="Matches")
                )

            else:

                season_data = (
                    season_data.groupby("_season")
                    .size()
                    .reset_index(name="Matches")
                )

            fig = px.bar(
                season_data,
                x="_season",
                y="Matches",
                title="Matches by Season",
                color="Matches",
                color_continuous_scale="Blues"
            )

            st.plotly_chart(
                style_chart(fig),
                use_container_width=True
            )

        else:
            st.info("Season column not found.")

    with right:

        if bat_team_col:

            team_runs = (
                filtered.groupby(bat_team_col)["_total_runs"]
                .sum()
                .nlargest(10)
                .reset_index()
            )

            fig = px.bar(
                team_runs,
                x="_total_runs",
                y=bat_team_col,
                orientation="h",
                title="Top 10 Teams by Runs",
                color="_total_runs",
                color_continuous_scale="Teal"
            )

            fig.update_layout(
                yaxis={"categoryorder": "total ascending"}
            )

            st.plotly_chart(
                style_chart(fig),
                use_container_width=True
            )

        else:
            st.info("Batting team column not found.")

    left, right = st.columns(2)

    with left:

        if venue_col:

            venue_data = (
                filtered.groupby(venue_col)["_total_runs"]
                .sum()
                .nlargest(10)
                .reset_index()
            )

            fig = px.bar(
                venue_data,
                x=venue_col,
                y="_total_runs",
                title="Top 10 Venues by Runs",
                color="_total_runs",
                color_continuous_scale="Viridis"
            )

            st.plotly_chart(
                style_chart(fig),
                use_container_width=True
            )

        else:
            st.info("Venue column not found.")

    with right:

        if batter_col:

            player_data = (
                filtered.groupby(batter_col)["_runs"]
                .sum()
                .nlargest(10)
                .reset_index()
            )

            fig = px.bar(
                player_data,
                x="_runs",
                y=batter_col,
                orientation="h",
                title="Top 10 Run Scorers",
                color="_runs",
                color_continuous_scale="Blues"
            )

            fig.update_layout(
                yaxis={"categoryorder": "total ascending"}
            )

            st.plotly_chart(
                style_chart(fig),
                use_container_width=True
            )

        else:
            st.info("Batter column not found.")


# ==========================================
# 13. BATTING ANALYTICS
# ==========================================

elif page == "Batting Analytics":

    st.subheader("🏏 Batting Analytics")

    if batter_col:

        player_runs = (
            filtered.groupby(batter_col)
            .agg(
                Runs=("_runs", "sum"),
                Balls=("_runs", "count")
            )
            .reset_index()
            .sort_values("Runs", ascending=False)
        )

        player_runs["Strike Rate"] = (
            player_runs["Runs"]
            / player_runs["Balls"].replace(0, float("nan"))
            * 100
        ).round(2)

        fig = px.bar(
            player_runs.head(15),
            x="Runs",
            y=batter_col,
            orientation="h",
            title="Top 15 Batters by Runs",
            color="Runs",
            color_continuous_scale="Blues"
        )

        fig.update_layout(
            yaxis={"categoryorder": "total ascending"}
        )

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )

        st.subheader("Player Performance")

        st.dataframe(
            player_runs.head(30),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.warning("Batter column not found.")


# ==========================================
# 14. BOWLING ANALYTICS
# ==========================================

elif page == "Bowling Analytics":

    st.subheader("🎯 Bowling Analytics")

    if bowler_col:

        bowling = (
            filtered.groupby(bowler_col)
            .agg(
                Wickets=("_wicket", "sum"),
                Deliveries=("_wicket", "count"),
                Runs_Conceded=("_total_runs", "sum")
            )
            .reset_index()
            .sort_values("Wickets", ascending=False)
        )

        fig = px.bar(
            bowling.head(15),
            x="Wickets",
            y=bowler_col,
            orientation="h",
            title="Top 15 Bowlers by Wickets",
            color="Wickets",
            color_continuous_scale="Teal"
        )

        fig.update_layout(
            yaxis={"categoryorder": "total ascending"}
        )

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )

        st.subheader("Bowling Performance")

        st.dataframe(
            bowling.head(30),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.warning("Bowler column not found.")


# ==========================================
# 15. TEAMS AND VENUES
# ==========================================

elif page == "Teams & Venues":

    st.subheader("🏟️ Teams & Venues Analytics")

    col1, col2 = st.columns(2)

    with col1:

        if bat_team_col:

            team_summary = (
                filtered.groupby(bat_team_col)
                .agg(
                    Runs=("_total_runs", "sum"),
                    Wickets=("_wicket", "sum")
                )
                .reset_index()
                .sort_values("Runs", ascending=False)
            )

            fig = px.bar(
                team_summary,
                x=bat_team_col,
                y="Runs",
                title="Team-wise Runs",
                color="Runs",
                color_continuous_scale="Blues"
            )

            st.plotly_chart(
                style_chart(fig),
                use_container_width=True
            )

            st.dataframe(
                team_summary,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("Team column not found.")

    with col2:

        if venue_col:

            venue_summary = (
                filtered.groupby(venue_col)
                .agg(
                    Runs=("_total_runs", "sum"),
                    Wickets=("_wicket", "sum")
                )
                .reset_index()
                .sort_values("Runs", ascending=False)
            )

            fig = px.bar(
                venue_summary.head(15),
                x="Runs",
                y=venue_col,
                orientation="h",
                title="Venue-wise Runs",
                color="Runs",
                color_continuous_scale="Viridis"
            )

            fig.update_layout(
                yaxis={"categoryorder": "total ascending"}
            )

            st.plotly_chart(
                style_chart(fig),
                use_container_width=True
            )

            st.dataframe(
                venue_summary.head(20),
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("Venue column not found.")


# ==========================================
# 16. DATA EXPLORER
# ==========================================

elif page == "Data Explorer":

    st.subheader("🗂️ IPL Data Explorer")

    st.write(
        f"Total Rows: {len(filtered):,} | "
        f"Total Columns: {len(filtered.columns)}"
    )

    st.dataframe(
        filtered.head(1000),
        use_container_width=True,
        height=480
    )

    st.download_button(
        label="⬇️ Download CSV",
        data=filtered.to_csv(index=False).encode("utf-8"),
        file_name="ipl_filtered_data.csv",
        mime="text/csv",
        use_container_width=True
    )

    with st.expander("Detected Database Columns"):

        detected = {
            "Match ID": match_col,
            "Season": season_col,
            "Batting Team": bat_team_col,
            "Bowling Team": bowl_team_col,
            "Venue": venue_col,
            "Batter": batter_col,
            "Bowler": bowler_col,
            "Batter Runs": batter_runs_col,
            "Total Runs": total_runs_col,
            "Wicket": wicket_col or dismissal_col
        }

        detected_df = pd.DataFrame([
            {
                "Field": key,
                "Database Column": value if value else "Not Found"
            }
            for key, value in detected.items()
        ])

        st.dataframe(
            detected_df,
            use_container_width=True,
            hide_index=True
        )


# ==========================================
# 17. FOOTER
# ==========================================

st.divider()

st.caption(
    "IPL Analytics Pro | Python | MySQL | Pandas | Plotly | Streamlit"
)
