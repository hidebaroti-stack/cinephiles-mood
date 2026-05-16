import os
import re
import requests
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

# ============================================================
# CONSTANTS
# ============================================================
COUNTRIES = ["Any", "Hollywood", "Korean", "French", "Japanese", "Italian", "Spanish", "British"]
GENRES = ["Any", "Psychological Thriller", "Drama", "Horror", "Sci-Fi", "Crime", "Romance", "Mystery", "Animation"]

# ============================================================
# CLIENTS
# ============================================================
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# ============================================================
# AI FUNCTION
# ============================================================
def get_film_recommendation(mood, year_from, year_to, country, genre, exclude_titles):
    """Send mood + filters to Groq and get 5 film recommendations"""
    exclude_text = ""
    if exclude_titles:
        exclude_text = f"Do NOT recommend any of these films (already watched or in watchlist): {', '.join(exclude_titles)}"

    country_text = f"Prioritize films from {country}." if country != "Any" else ""
    genre_text = f"All 5 films must be from this genre: {genre}." if genre != "Any" else "Cover 5 different genres: Psychological Thriller, Drama, Horror, Sci-Fi, and Crime."

    prompt = f"""
    You are a cinephile film critic with deep knowledge of world cinema.
    The user is feeling: "{mood}"

    {genre_text}
    {country_text}
    Only recommend films released between {year_from} and {year_to}.
    {exclude_text}

    Recommend exactly 5 films. Respond in this exact format and nothing else:

    1.
    TITLE: [film title]
    YEAR: [year]
    GENRE: [genre]
    REASON: [2 sentences explaining why this film matches the mood]

    2.
    TITLE: [film title]
    YEAR: [year]
    GENRE: [genre]
    REASON: [2 sentences explaining why this film matches the mood]

    3.
    TITLE: [film title]
    YEAR: [year]
    GENRE: [genre]
    REASON: [2 sentences explaining why this film matches the mood]

    4.
    TITLE: [film title]
    YEAR: [year]
    GENRE: [genre]
    REASON: [2 sentences explaining why this film matches the mood]

    5.
    TITLE: [film title]
    YEAR: [year]
    GENRE: [genre]
    REASON: [2 sentences explaining why this film matches the mood]

    Only recommend critically acclaimed or cult classic films.
    Keep REASON to exactly 2 sentences, no bullet points.
    """

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content

# ============================================================
# PARSER
# ============================================================
def parse_recommendations(text):
    """Parse Groq's response into a list of film dictionaries"""
    films = []
    entries = re.split(r'\n\d+\.\n', text.strip())
    entries = [e for e in entries if e.strip()]

    for entry in entries:
        film = {}
        reason_lines = []
        in_reason = False

        for line in entry.strip().split('\n'):
            if line.startswith('TITLE:'):
                film['title'] = line.replace('TITLE:', '').strip()
                in_reason = False
            elif line.startswith('YEAR:'):
                film['year'] = line.replace('YEAR:', '').strip()
                in_reason = False
            elif line.startswith('GENRE:'):
                film['genre'] = line.replace('GENRE:', '').strip()
                in_reason = False
            elif line.startswith('REASON:'):
                reason_lines.append(line.replace('REASON:', '').strip())
                in_reason = True
            elif in_reason and line.strip():
                reason_lines.append(line.strip())

        film['reason'] = ' '.join(reason_lines)
        if film.get('title'):
            films.append(film)

    return films

# ============================================================
# TMDB FUNCTIONS
# ============================================================
def get_film_details(title, year):
    """Fetch film poster, rating and details from TMDB"""
    tmdb_key = os.getenv("TMDB_API_KEY")
    search_url = f"https://api.themoviedb.org/3/search/movie?api_key={tmdb_key}&query={title}&year={year}"
    search_response = requests.get(search_url).json()

    if not search_response.get("results"):
        return None

    film = search_response["results"][0]
    poster_path = film.get("poster_path")
    poster_url = f"https://image.tmdb.org/t/p/w500{poster_path}" if poster_path else None

    return {
        "title": film.get("title"),
        "year": film.get("release_date", "")[:4],
        "rating": round(film.get("vote_average", 0), 1),
        "overview": film.get("overview"),
        "poster_url": poster_url,
        "tmdb_id": film.get("id")
    }

def get_trailer_url(title, year):
    """Generate YouTube trailer search URL"""
    return f"https://www.youtube.com/results?search_query={title.replace(' ', '+')}+{year}+trailer"