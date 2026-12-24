# How it works (read this first)

## The flow
```
Browser (app.js)  --POST /recommend-->  main.py  -->  recommender.py
 text + singers                                         1. clean_text
                                                        2. model.predict_proba  -> mood probabilities
                                                        3. keep selected singers' songs
                                                        4. score and sort
Browser  <-- JSON: mood, confidence, songs --
```

## Each file in one line
- `data/songs.csv`: 95 songs, each with a mood (happy, sad, romantic, angry), an optional second mood and a few keywords.
- `data/download_data.py`: downloads the real Hugging Face dataset `dair-ai/emotion` (train, validation, test) and renames labels: sadness=sad, joy=happy, love=romantic, anger=angry.
- `notebooks/...ipynb`: cleans data, draws charts, trains 4 models, picks the best on validation, tests once on the test set, saves the model.
- `backend/recommender.py`: cleaning, mood prediction and scoring.
- `backend/main.py`: three URLs: `/singers`, `/recommend`, `/app/` (website).
- `frontend/`: the page. `app.js` calls the API with `fetch`.

## NLP ideas used
1. **Cleaning**: lowercase, remove punctuation, extra spaces.
2. **TF-IDF**: turns a sentence into numbers. Rare, meaningful words get more weight than common ones. We also use word pairs (bigrams) so "not happy" differs from "happy".
3. **Classification**: the model learns which words go with which mood. We compared Naive Bayes, Logistic Regression, Random Forest, Decision Tree. Logistic Regression won on validation.
4. **Probabilities**: `predict_proba` gives e.g. sad 60%, romantic 25%. We use all of them, not only the top one.
5. **Cosine similarity**: compares the user's words with each song's keywords (small bonus, 20% of the score).

## The score formula
`score = 0.8 x mood_match + 0.2 x text_match`
- `mood_match` = probability of the song's main mood + half the probability of its second mood
- `text_match` = TF-IDF cosine similarity between your sentence and the song's keywords
Many songs of the same mood get similar scores, so their order can be close. That is expected.

## Honest testing (3 splits)
- **train**: the model learns from it (about 13,500 sentences after keeping 4 moods)
- **validation**: we compare the 4 models on it and choose the best (F1 macro)
- **test**: used once at the end for the final score. The dataset already comes split like this.

## Low confidence
If the best mood is below 50% the website shows "I am not very sure". The user can then choose the mood by hand (the dropdown).

## Possible viva questions
**Why TF-IDF and not just counting words?** Counting treats "the" like "heartbroken". TF-IDF lowers the weight of words that appear everywhere.

**Why F1 macro?** The moods are not equal in size (happy has the most). Accuracy can hide a weak small class; macro F1 treats each mood equally.

**Why Logistic Regression?** It had the best validation score, is fast, and gives good probabilities.

**Why only 4 moods?** The real dataset has 6 emotions. Fear and surprise have no matching songs, so we dropped them.

**Where is the data from?** Hugging Face `dair-ai/emotion` (Saravia et al., 2018), English tweets labelled with 6 emotions.

**Why not use lyrics?** Lyrics are copyrighted. Keywords are our own short descriptions.

**How were song moods decided?** By the author's judgement; moods are personal. They can be edited in `songs.csv`.

**Weakness of the data?** Labels come from hashtags in tweets (noisy), and tweets are not the same as how a person types a mood in our app.

**What if the user writes something unclear?** The confidence is low, we show a warning and allow a manual mood.

**How would you improve it?** More real sentences from real users, more songs, tune the model, add more moods, use a language model for embeddings.

**What is CORS / Pydantic / uvicorn?** CORS lets a browser page call the API from another address. Pydantic checks the request (text length, at least one singer). uvicorn is the server that runs FastAPI.
