"""
The brain of the project. No web code here, only: text -> mood -> songs.

Steps inside recommend():
  1. clean the user's text
  2. the trained model guesses the mood (it gives a probability for each mood)
  3. keep only songs of the singers the user selected
  4. give every song a score and return the best ones
        score = 0.8 * mood_match + 0.2 * text_match
        mood_match = P(song's main mood) + 0.5 * P(song's second mood)
        text_match = TF-IDF cosine similarity between user text and song keywords
"""
import re
from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

BASE = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE / "models" / "mood_model.joblib"
SONGS_PATH = BASE / "data" / "songs.csv"

MOODS = ["happy", "sad", "romantic", "angry"]
LOW_CONFIDENCE = 0.50  # below this we tell the user "I am not sure"


def clean_text(text):
    """lowercase, remove punctuation, remove extra spaces."""
    text = str(text).lower()
    text = re.sub(r"[^a-z\s]", " ", text)  # keep only letters and spaces
    text = re.sub(r"\s+", " ", text).strip()
    return text


# ---- load everything once, when the server starts ----
_model = None  # loaded the first time we need it (so the notebook can import clean_text before the model exists)


def get_model():
    global _model
    if _model is None:
        _model = joblib.load(MODEL_PATH)
    return _model


songs = pd.read_csv(SONGS_PATH).fillna("")
songs["keywords_clean"] = songs["keywords"].apply(clean_text)

# TF-IDF for matching the user's words with song keywords
keyword_vectorizer = TfidfVectorizer()
keyword_matrix = keyword_vectorizer.fit_transform(songs["keywords_clean"])


def list_singers():
    return sorted(songs["singer"].unique().tolist())


def predict_mood(text):
    """Return a dict like {'happy': 0.1, 'sad': 0.6, ...}."""
    cleaned = clean_text(text)
    model = get_model()
    probs = model.predict_proba([cleaned])[0]
    return {mood: float(p) for mood, p in zip(model.classes_, probs)}


def recommend(text, singers, mood_override=None, top_n=8):
    cleaned = clean_text(text)
    mood_probs = predict_mood(text)

    if mood_override:  # the user picked a mood by hand
        mood_probs = {m: (1.0 if m == mood_override else 0.0) for m in MOODS}

    best_mood = max(mood_probs, key=mood_probs.get)
    confidence = mood_probs[best_mood]

    # keep only songs of the selected singers
    chosen = songs[songs["singer"].isin(singers)].copy()
    if chosen.empty:
        return {"mood": best_mood, "confidence": confidence, "mood_probs": mood_probs,
                "low_confidence": False, "songs": []}

    # score each song
    text_sim = cosine_similarity(keyword_vectorizer.transform([cleaned]), keyword_matrix[chosen.index])[0]
    scores = []
    for i, (_, row) in enumerate(chosen.iterrows()):
        mood_match = mood_probs[row["mood"]]
        if row["mood2"]:
            mood_match += 0.5 * mood_probs[row["mood2"]]
        scores.append(0.8 * mood_match + 0.2 * float(text_sim[i]))
    chosen["score"] = scores
    chosen = chosen.sort_values("score", ascending=False).head(top_n)

    result = [{
        "title": r["title"], "singer": r["singer"], "language": r["language"],
        "mood": r["mood"], "score": round(float(r["score"]), 3),
    } for _, r in chosen.iterrows()]

    return {
        "mood": best_mood,
        "confidence": round(confidence, 3),
        "mood_probs": {m: round(p, 3) for m, p in mood_probs.items()},
        "low_confidence": (not mood_override) and confidence < LOW_CONFIDENCE,
        "songs": result,
    }
