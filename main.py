import streamlit as st
import json
import os
import random
from dotenv import load_dotenv
from app import (
    get_film_recommendation,
    parse_recommendations,
    get_film_details,
    get_trailer_url,
    COUNTRIES,
    GENRES
)

load_dotenv()

DATA_FILE = "data.json"

EXAMPLE_MOODS = [
    "melancholic and hollow", "anxious and restless",
    "existential dread", "quietly hopeful",
    "nostalgic for something you never had", "numb and disconnected",
    "fiercely alive", "bittersweet and reflective",
    "paranoid and suspicious", "lonely in a crowd"
]

RANDOM_MOODS = [
    "like the world is ending slowly", "like a ghost in my own life",
    "strangely euphoric", "trapped but calm", "hungry for meaning",
    "like watching life through glass", "electric and dangerous",
    "grief without knowing why", "small and insignificant",
    "like something beautiful is ending"
]

VAGUE_MOODS = ["good","bad","ok","fine","okay","happy",
               "sad","angry","tired","bored","great","nice"]

def load_data():
    try:
        with open(DATA_FILE,"r") as f:
            return json.load(f)
    except:
        return {"watchlist":[],"watched":[],"history":[]}

def save_data(data):
    with open(DATA_FILE,"w") as f:
        json.dump(data,f,indent=4)

def is_vague(mood):
    return mood.strip().lower() in VAGUE_MOODS or len(mood.strip()) < 4

st.set_page_config(
    page_title="A Cinephile's Mood",
    page_icon="🎬",
    layout="centered"
)

# ── SESSION STATE ──
if "page" not in st.session_state:
    st.session_state.page = "home"
if "current_mood" not in st.session_state:
    st.session_state.current_mood = ""
if "films" not in st.session_state:
    st.session_state.films = []
if "film_details" not in st.session_state:
    st.session_state.film_details = {}
if "data" not in st.session_state:
    st.session_state.data = load_data()

data = st.session_state.data

# ── THEME CSS ──
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;0,700;1,400&family=Inter:wght@300;400;500&display=swap');

html, body, .stApp {
    background-color: #F2EDE4 !important;
    font-family: 'Inter', sans-serif;
}

#MainMenu, footer, header { visibility: hidden; }
.stDeployButton { display: none; }

.stApp h1 {
    font-family: 'Playfair Display', serif !important;
    font-weight: 400 !important;
    color: #1C1A17 !important;
}

.stTextInput > div > div > input {
    background: #EDE7DC !important;
    border: 1.5px solid #C8BFB0 !important;
    border-radius: 8px !important;
    color: #1C1A17 !important;
    font-family: 'Inter', sans-serif !important;
}

.stButton > button {
    border-radius: 8px !important;
    font-family: 'Inter', sans-serif !important;
    border: 1.5px solid #C8BFB0 !important;
    background: #EDE7DC !important;
    color: #1C1A17 !important;
}

.stButton > button[kind="primary"] {
    background: #1C1A17 !important;
    color: #F2EDE4 !important;
    border: none !important;
}

.stSelectbox > div > div {
    background: #EDE7DC !important;
    border: 1.5px solid #C8BFB0 !important;
    border-radius: 8px !important;
}

.film-card {
    background: #EDE7DC;
    border-radius: 14px;
    padding: 20px;
    margin-bottom: 16px;
    border-left: 4px solid #1C1A17;
}

.film-title {
    font-family: 'Playfair Display', serif;
    font-size: 20px;
    color: #1C1A17;
    font-weight: 400;
    margin-bottom: 4px;
}

.film-reason {
    color: #5C5248;
    font-size: 14px;
    line-height: 1.7;
    margin-top: 8px;
}

.genre-tag {
    background: #D8D0C4;
    color: #5C5248;
    padding: 3px 10px;
    border-radius: 12px;
    font-size: 11px;
    display: inline-block;
    margin-right: 6px;
}

.rating { color: #C4821A; font-size: 13px; }

.section-title {
    font-family: 'Playfair Display', serif;
    font-size: 28px;
    color: #1C1A17;
    font-weight: 400;
}

.stat-box {
    background: #EDE7DC;
    border-radius: 12px;
    padding: 20px;
    text-align: center;
    border: 1.5px solid #C8BFB0;
}

.stat-number {
    font-family: 'Playfair Display', serif;
    font-size: 40px;
    color: #1C1A17;
}

.stat-label { font-size: 13px; color: #9C9080; }

.vague-warning {
    background: #FDF3DC;
    border: 1.5px solid #E8C97A;
    border-radius: 8px;
    padding: 12px 16px;
    font-size: 13px;
    color: #7A5C1A;
    margin-bottom: 12px;
}

.empty-state {
    text-align: center;
    color: #9C9080;
    font-size: 14px;
    padding: 32px;
}

.stTabs [data-baseweb="tab"] {
    font-family: 'Inter', sans-serif !important;
    color: #5C5248 !important;
}

div[data-testid="stExpander"] {
    background: #EDE7DC !important;
    border-radius: 8px !important;
    border: 1.5px solid #C8BFB0 !important;
}
</style>
""", unsafe_allow_html=True)

# ══════════════════════════════════════
# HOME PAGE
# ══════════════════════════════════════
if st.session_state.page == "home":

    # Top bar
    col_profile, col_space, col_refresh = st.columns([1, 8, 1])
    with col_profile:
        if st.button("👤", help="Profile"):
            st.session_state.page = "profile"
            st.rerun()
    with col_refresh:
        if st.button("↻", help="Refresh results"):
            if st.session_state.current_mood:
                st.session_state.do_refresh = True
            else:
                st.warning("Search for a mood first!")

    # Title
    st.markdown('<h1 style="text-align:center; font-size:clamp(40px,6vw,72px); margin-bottom:8px;">A Cinephile\'s Mood</h1>', unsafe_allow_html=True)
    st.markdown('<p style="text-align:center; color:#9C9080; font-size:15px; margin-bottom:24px;">Tell me how you feel. I\'ll find your film.</p>', unsafe_allow_html=True)

    # Search row
    col_input, col_random = st.columns([5, 1])
    with col_input:
        mood_input = st.text_input(
            "",
            placeholder="melancholic and hollow...",
            value=st.session_state.current_mood,
            label_visibility="collapsed"
        )
    with col_random:
        if st.button("🎲", help="Random mood"):
            st.session_state.current_mood = random.choice(RANDOM_MOODS)
            st.rerun()

    col_search, col_ref = st.columns([3, 1])
    with col_search:
        search_clicked = st.button(
            "Find My Films →",
            type="primary",
            use_container_width=True
        )
    with col_ref:
        refresh_clicked = st.button(
            "🔄 Refresh",
            use_container_width=True
        )

    # Mood chips
    st.markdown('<p style="color:#9C9080;font-size:12px;margin-top:8px;">Try a mood:</p>', unsafe_allow_html=True)
    chip_cols = st.columns(5)
    for i, chip in enumerate(EXAMPLE_MOODS):
        with chip_cols[i % 5]:
            if st.button(chip, key=f"chip_{i}", use_container_width=True):
                st.session_state.current_mood = chip
                st.rerun()

    st.markdown("---")

    # Filters
    st.markdown("**🎛️ Filters**")
    col1, col2, col3 = st.columns(3)
    with col1:
        year_range = st.slider("📅 Year", 1920, 2026, (1920, 2026))
    with col2:
        country = st.selectbox("🌍 Country", COUNTRIES)
    with col3:
        genre = st.selectbox("🎭 Genre", GENRES)

    st.markdown("")

    # Excluded titles
    exclude_titles = (
        [f['title'] for f in data['watchlist']] +
        [f['title'] for f in data['watched']]
    )

    # Search logic
    current_mood = mood_input or st.session_state.current_mood

    if search_clicked and current_mood:
        st.session_state.current_mood = current_mood
        st.session_state.films = []
        st.session_state.film_details = {}

        if is_vague(current_mood):
            st.markdown(
                f'<div class="vague-warning">💡 Your mood is a bit vague — try being more descriptive for better results. e.g. instead of "{current_mood}" try "quietly grieving and disconnected"</div>',
                unsafe_allow_html=True
            )

        with st.spinner("🎬 Finding your perfect films..."):
            try:
                raw = get_film_recommendation(
                    current_mood,
                    year_range[0], year_range[1],
                    country, genre, exclude_titles
                )
                films = parse_recommendations(raw)
                st.session_state.films = films
                film_details = {}
                for film in films:
                    details = get_film_details(film['title'], film['year'])
                    film_details[film['title']] = details
                st.session_state.film_details = film_details
                history_entry = {
                    "mood": current_mood,
                    "films": [f['title'] for f in films],
                    "reasons": {f['title']: f['reason'] for f in films}
                }
                data['history'].insert(0, history_entry)
                data['history'] = data['history'][:20]
                save_data(data)
            except Exception as e:
                st.error(f"❌ Something went wrong: {str(e)}")

    elif refresh_clicked and st.session_state.current_mood:
        st.session_state.films = []
        st.session_state.film_details = {}
        with st.spinner("🔄 Finding different films..."):
            try:
                raw = get_film_recommendation(
                    st.session_state.current_mood,
                    year_range[0], year_range[1],
                    country, genre, exclude_titles
                )
                films = parse_recommendations(raw)
                st.session_state.films = films
                film_details = {}
                for film in films:
                    details = get_film_details(film['title'], film['year'])
                    film_details[film['title']] = details
                st.session_state.film_details = film_details
            except Exception as e:
                st.error(f"❌ Something went wrong: {str(e)}")

    elif refresh_clicked and not st.session_state.current_mood:
        st.warning("Search for a mood first!")

    # Display results
    if st.session_state.films:
        st.markdown("---")
        st.markdown(
            f'<p style="color:#9C9080;font-size:13px;">🎬 {len(st.session_state.films)} films for <em>{st.session_state.current_mood}</em></p>',
            unsafe_allow_html=True
        )

        for film in st.session_state.films:
            details = st.session_state.film_details.get(film['title'])

            col_poster, col_info = st.columns([1, 5])

            with col_poster:
                if details and details.get('poster_url'):
                    st.image(details['poster_url'], width=110)
                else:
                    st.markdown("🎬")

            with col_info:
                st.markdown(
                    f'<p class="film-title">{film["title"]} ({film["year"]})</p>',
                    unsafe_allow_html=True
                )
                rating = f"★ {details['rating']}" if details else ""
                st.markdown(
                    f'<span class="genre-tag">{film["genre"]}</span>'
                    f'<span class="rating">&nbsp;&nbsp;{rating}</span>',
                    unsafe_allow_html=True
                )
                st.markdown(
                    f'<p class="film-reason">{film["reason"]}</p>',
                    unsafe_allow_html=True
                )

                if details and details.get('overview'):
                    with st.expander("📖 Plot"):
                        st.markdown(f'<p style="color:#7A7060;font-size:13px;line-height:1.6;font-style:italic;">{details["overview"]}</p>', unsafe_allow_html=True)

                b1, b2, b3, _ = st.columns([1, 1, 1, 2])
                with b1:
                    st.link_button("▶ Trailer", get_trailer_url(film['title'], film['year']))
                with b2:
                    if st.button("♡ Watchlist", key=f"wl_{film['title']}"):
                        if not any(f['title'] == film['title'] for f in data['watchlist'] + data['watched']):
                            data['watchlist'].append({
                                "title": film['title'], "year": film['year'],
                                "genre": film['genre'],
                                "poster_url": details.get('poster_url') if details else None
                            })
                            st.session_state.data = data
                            save_data(data)
                            st.success("Added! ♡")
                            st.rerun()
                        else:
                            st.warning("Already saved!")
                with b3:
                    if st.button("✓ Watched", key=f"w_{film['title']}"):
                        if not any(f['title'] == film['title'] for f in data['watched']):
                            data['watched'].append({
                                "title": film['title'], "year": film['year'],
                                "genre": film['genre'],
                                "poster_url": details.get('poster_url') if details else None
                            })
                            data['watchlist'] = [f for f in data['watchlist'] if f['title'] != film['title']]
                            st.session_state.data = data
                            save_data(data)
                            st.success("Marked watched! ✓")
                            st.rerun()
                        else:
                            st.warning("Already watched!")

            st.markdown("---")

# ══════════════════════════════════════
# PROFILE PAGE
# ══════════════════════════════════════
elif st.session_state.page == "profile":

    if st.button("← Back"):
        st.session_state.page = "home"
        st.rerun()

    st.markdown('<h1 style="font-family:Playfair Display,serif;font-size:48px;font-weight:400;">Profile</h1>', unsafe_allow_html=True)

    # Stats
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f'<div class="stat-box"><div class="stat-number">{len(data["watched"])}</div><div class="stat-label">Films watched</div></div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="stat-box"><div class="stat-number">{len(data["watchlist"])}</div><div class="stat-label">In watchlist</div></div>', unsafe_allow_html=True)
    with c3:
        st.markdown(f'<div class="stat-box"><div class="stat-number">{len(data["history"])}</div><div class="stat-label">Mood searches</div></div>', unsafe_allow_html=True)

    st.markdown("---")

    tab1, tab2, tab3 = st.tabs(["♡ Watchlist", "✓ Watched", "📜 History"])

    with tab1:
        if not data['watchlist']:
            st.markdown('<div class="empty-state">Your watchlist is empty 🎬</div>', unsafe_allow_html=True)
        else:
            for i, film in enumerate(data['watchlist']):
                c_p, c_i, c_a = st.columns([1, 4, 1])
                with c_p:
                    if film.get('poster_url'):
                        st.image(film['poster_url'], width=60)
                with c_i:
                    st.markdown(f"**{film['title']}** ({film['year']})")
                    st.markdown(f'<span class="genre-tag">{film["genre"]}</span>', unsafe_allow_html=True)
                with c_a:
                    if st.button("✓", key=f"mv_{i}", help="Mark as Watched"):
                        moved = data['watchlist'].pop(i)
                        data['watched'].append(moved)
                        st.session_state.data = data
                        save_data(data)
                        st.rerun()
                    if st.button("✕", key=f"dlwl_{i}", help="Remove"):
                        data['watchlist'].pop(i)
                        st.session_state.data = data
                        save_data(data)
                        st.rerun()
                st.markdown("---")

    with tab2:
        if not data['watched']:
            st.markdown('<div class="empty-state">No watched films yet ✓</div>', unsafe_allow_html=True)
        else:
            for i, film in enumerate(data['watched']):
                c_p, c_i, c_a = st.columns([1, 4, 1])
                with c_p:
                    if film.get('poster_url'):
                        st.image(film['poster_url'], width=60)
                with c_i:
                    st.markdown(f"**{film['title']}** ({film['year']})")
                    st.markdown(f'<span class="genre-tag">{film["genre"]}</span>', unsafe_allow_html=True)
                with c_a:
                    if st.button("✕", key=f"dlw_{i}", help="Remove"):
                        data['watched'].pop(i)
                        st.session_state.data = data
                        save_data(data)
                        st.rerun()
                st.markdown("---")

    with tab3:
        if not data['history']:
            st.markdown('<div class="empty-state">No history yet 📜</div>', unsafe_allow_html=True)
        else:
            for i, entry in enumerate(data['history']):
                with st.expander(f"🎭 {entry['mood']}"):
                    for title in entry['films']:
                        reason = entry.get('reasons', {}).get(title, "")
                        st.markdown(f"**• {title}**")
                        if reason:
                            st.caption(reason)
                    if st.button("🔍 Search Again", key=f"hist_{i}"):
                        st.session_state.current_mood = entry['mood']
                        st.session_state.films = []
                        st.session_state.page = "home"
                        st.rerun()