# Mood Song Recommender (NLP, beginner project)

Type how you feel, choose your favourite singers, get songs that match your mood.

**Singers:** Arijit Singh, Atif Aslam, Shreya Ghoshal, Taylor Swift, Ed Sheeran, The Weeknd, Bipul Chettri, Sajjan Raj Vaidya, Narayan Gopal
**Moods:** happy, sad, romantic, angry
**Dataset:** real data, `dair-ai/emotion` from Hugging Face (about 20,000 English tweets with an emotion label)

## Folder map
```
data/       songs.csv, download_data.py  (emotion_*.csv are created by the download script)
notebooks/  mood_song_recommender.ipynb   (cleaning, charts, 4 models, saves the model)
models/     mood_model.joblib, model_info.json  (created by the notebook)
backend/    recommender.py (the logic), main.py (FastAPI)
frontend/   index.html, style.css, app.js
```

## Run it (Windows PowerShell)
```
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python data/download_data.py
```
Now open `notebooks/mood_song_recommender.ipynb` (VS Code or `jupyter notebook`) and **Run All**. It trains the models and saves `models/mood_model.joblib`. Then:
```
uvicorn backend.main:app --reload
```
If activation is blocked: `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned`

Open **http://127.0.0.1:8000/app/** (website) or **http://127.0.0.1:8000/docs** (API test page).

Mac/Linux: activate with `source venv/bin/activate`.

## Order matters
1. `python data/download_data.py` (needs internet, once)
2. Run all cells of the notebook (creates the model)
3. `uvicorn backend.main:app --reload`

## Add a singer or songs
Open `data/songs.csv` and add rows: `song_id,title,singer,language,mood,mood2,keywords`
- `mood` must be one of: happy, sad, romantic, angry; `mood2` is optional (can be empty)
- `keywords`: a few words describing the feel of the song (do not paste lyrics)
Restart uvicorn. The new singer appears on the website automatically.

## Honest limits
- Mood labels of songs are the author's judgement. Edit them in `songs.csv` if you disagree. Only 4 songs are tagged angry.
- Tweets are labelled by hashtag patterns, so the labels are not perfect.
- Fear and surprise from the dataset are dropped because no songs fit them.
- No lyrics are used.

Read **HOW_IT_WORKS.md** to understand every part.
