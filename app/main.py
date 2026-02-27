import pandas as pd
import streamlit as st
from app.scoring import knn_recommend

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    .stApp {
        background: linear-gradient(135deg, #0f0c29, #1a1a2e, #16213e);
        color: #e0e0e0;
        font-family: 'Inter', sans-serif;
    }

    .song-card {
        background: rgba(255, 255, 255, 0.06);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 20px;
        margin-bottom: 12px;
        backdrop-filter: blur(10px);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .song-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 24px rgba(29, 185, 84, 0.15);
        border-color: rgba(29, 185, 84, 0.3);
    }

    .song-title {
        font-size: 1.05rem;
        font-weight: 600;
        color: #ffffff;
        margin-bottom: 4px;
    }
    .song-artist {
        font-size: 0.9rem;
        color: #a0a0b0;
        margin-bottom: 10px;
    }
    .spotify-link {
        display: inline-block;
        background: #1db954;
        color: #fff !important;
        padding: 6px 16px;
        border-radius: 20px;
        text-decoration: none;
        font-size: 0.82rem;
        font-weight: 600;
        letter-spacing: 0.3px;
    }
    .spotify-link:hover {
        background: #1ed760;
        color: #fff !important;
    }

    .score-bar-bg {
        background: rgba(255,255,255,0.08);
        border-radius: 6px;
        height: 6px;
        width: 100%;
        margin-top: 10px;
    }
    .score-bar-fill {
        background: linear-gradient(90deg, #1db954, #1ed760);
        height: 6px;
        border-radius: 6px;
    }
    .score-label {
        font-size: 0.75rem;
        color: #6b6b80;
        margin-top: 4px;
    }

    h2 {
        color: #ffffff !important;
        font-weight: 700 !important;
    }
    .stCaption p {
        color: #8888a0 !important;
        font-size: 1rem !important;
    }

    div[data-testid="stFormSubmitButton"] button {
        background: linear-gradient(135deg, #1db954, #1aa34a) !important;
        color: #fff !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.6rem 2rem !important;
        font-weight: 600 !important;
        font-size: 1rem !important;
    }
    div[data-testid="stFormSubmitButton"] button:hover {
        background: linear-gradient(135deg, #1ed760, #1db954) !important;
    }

    div[data-testid="stForm"] {
        background: rgba(255, 255, 255, 0.04);
        border: 1px solid rgba(255, 255, 255, 0.06);
        border-radius: 20px;
        padding: 28px;
    }

    .stSlider > div > div > div {
        color: #FFCCCB !important;
    }
            
    .stSuccess {
        background-color: rgba(29, 185, 84, 0.1) !important;
        border-radius: 12px !important;
        border-left-color: #1db954 !important;
    }
    div[data-baseweb="radio"] > label {
        font-family: 'Inter', sans-serif !important;
        font-size: 26px !important;
        font-weight: 700 !important;
        color: #ffffff !important;
    }
</style>
""", unsafe_allow_html=True)

st.set_page_config(
    page_title="MavTunes",
    page_icon="🎵",
    layout="wide"
)

st.markdown("""
<h1 style="
    font-family: 'Montserrat', sans-serif;    
    font-size: 48px; 
    font-weight: 700; 
    color: #e0e0e0; 
    margin: 0; 
    line-height: 1.1;
">
🎵 MavTunes
</h1>
""", unsafe_allow_html=True)
st.caption("Find the perfect vibe for your event.")
st.divider()

df = pd.read_csv("data/spotify_clustered.csv")
features = [
    "energy",
    "tempo",
    "danceability",
    "liveness",
    "track_popularity",
    "instrumentalness",
]
cluster_means = df.groupby("cluster")[features].mean()

study_cluster = cluster_means.sort_values(
    by=["instrumentalness", "energy"],
    ascending=[False, True]
).index[0]

party_cluster = cluster_means.sort_values(
    by=["energy", "danceability"],
    ascending=[False, False]
).index[0]

workout_cluster = cluster_means.sort_values(
    by=["tempo", "energy"],
    ascending=[False, False]
).index[0]

st.markdown("""
<h2 style="
    font-family: Inter; 
    font-size: 20px; 
    color: #1db954; 
    margin-bottom: 0px; 
    margin-top: 0px;
">
Select Vibe of Playlist
</h2>
""", unsafe_allow_html=True)

mode = st.radio(
        "Generate a custom playlist based on the vibe or generate a curated playlist based on the event",
        [":rainbow[Custom Vibe]", "Study", "Party", "Workout", "Least Popular", "Most Popular", "🎲 Chaos"],
        horizontal=True
    )

if mode == ":rainbow[Custom Vibe]":

    # FORM START
    with st.form("preference_form"):
        


        col1, col2 = st.columns(2)

        with col1:
            energy = st.slider("Energy", 0.0, 1.0, 0.5, help="Intensity and activity level of a track.")
            danceability = st.slider("Danceability", 0.0, 1.0, 0.5, help="How suitable a track is for dancing.")
            liveness = st.slider("Liveness", 0.0, 1.0, 0.5, help="Detects presence of a live audience.")

        with col2:
            popularity = st.slider("Popularity", 0.0, 1.0, 0.5, help="Popularity of the song.")
            instrumentalness = st.slider("Instrumentalness", 0.0, 1.0, 0.5, help="Likelihood the track contains no vocals.")
            tempo_input = st.number_input("Tempo (40-250 BPM)", 40, 250, 120, help="Tempo of the song in beats per minute.")

        num_songs = st.slider("Number of Songs", 1, 100, 10, help="Number of songs in playlist.")

        submitted = st.form_submit_button("🎧 Generate Playlist")

    # FORM END

else:
    # FORM START
    with st.form("preference_form"):
        
        num_songs = st.slider("Number of Songs", 1, 100, 10, help="Number of songs in playlist.")

        submitted = st.form_submit_button("🎧 Generate Playlist")

    # FORM END

if submitted:
    st.balloons()
    if mode == ":rainbow[Custom Vibe]":
        # Normalize tempo
        tempo_normalized = (tempo_input - 40) / (250 - 40)

        user_sliders = {
            "energy": energy,
            "tempo": tempo_normalized,
            "danceability": danceability,
            "liveness": liveness,
            "track_popularity": popularity,
            "instrumentalness": instrumentalness
        }

        top_tracks = knn_recommend(df, user_sliders, top_n=num_songs)
        top_tracks = top_tracks.sample(frac=1).reset_index(drop=True)
    else:
        if mode == "Study":
            top_tracks = df[df["cluster"] == study_cluster].sample(num_songs)
        elif mode == "Party":
            top_tracks = df[df["cluster"] == party_cluster].sample(num_songs)
        elif mode == "Workout":
            top_tracks = df[df["cluster"] == workout_cluster].sample(num_songs)
        elif mode == "🎲 Chaos":
            top_tracks = df.sample(num_songs, replace=False)
        elif mode == "Least Popular":
            top_tracks = df.sample(
                n=num_songs,
                weights=1 / (df['track_popularity'] + 0.01),
                replace=False,
                random_state=None
            )
        elif mode == "Most Popular":
            top_tracks = df.sample(
                n=num_songs,
                weights=df['track_popularity'] + 0.01,
                replace=False,
                random_state=None
            )

    st.success(f"{mode} Playlist Generated!")

    cols = st.columns(2)

    for i, (_, row) in enumerate(top_tracks.iterrows()):
        with cols[i % 2]:
            score_pct = int((1 - row.get('distance', 0.5)) * 100) if 'distance' in row else ""
            score_html = ""
            if score_pct:
                score_html = f"""
                <div class="score-bar-bg">
                    <div class="score-bar-fill" style="width:{score_pct}%"></div>
                </div>
                <div class="score-label">Match: {score_pct}%</div>
                """

            st.markdown(f"""
            <div class="song-card">
                <div class="song-title">{row['track_name']}</div>
                <div class="song-artist">{row['track_artist']}</div>
                <a class="spotify-link" href="{row['track_href']}" target="_blank">
                    ▶ Listen on Spotify
                </a>
                {score_html}
            </div>
            """, unsafe_allow_html=True)
