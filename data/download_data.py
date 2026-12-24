"""
Download the real dataset: dair-ai/emotion from Hugging Face (about 20,000 English tweets).
Each row = a sentence + one emotion label.

Run from the project root:   python data/download_data.py
It creates:  data/emotion_train.csv, data/emotion_val.csv, data/emotion_test.csv

Original labels: 0 sadness, 1 joy, 2 love, 3 anger, 4 fear, 5 surprise
We keep 4 of them and rename them to our moods:
    sadness -> sad    joy -> happy    love -> romantic    anger -> angry
We drop fear and surprise because none of our songs fit them.
"""
from pathlib import Path
import pandas as pd

BASE = "https://huggingface.co/datasets/dair-ai/emotion/resolve/main/split/"
FILES = {"train": "train-00000-of-00001.parquet",
         "val": "validation-00000-of-00001.parquet",
         "test": "test-00000-of-00001.parquet"}
LABELS = {0: "sad", 1: "happy", 2: "romantic", 3: "angry"}  # 4 and 5 are dropped

out = Path(__file__).parent


def load(name, file):
    """Try the direct parquet link first; if it fails, use the 'datasets' library."""
    try:
        return pd.read_parquet(BASE + file)    # needs: pip install pyarrow
    except Exception as e:
        print(f"direct download failed ({e.__class__.__name__}), trying the datasets library...")
        from datasets import load_dataset      # pip install datasets
        hf_name = "validation" if name == "val" else name
        return load_dataset("dair-ai/emotion")[hf_name].to_pandas()


for name, file in FILES.items():
    df = load(name, file)
    df = df[df["label"].isin(LABELS)].copy()
    df["mood"] = df["label"].map(LABELS)
    df[["text", "mood"]].to_csv(out / f"emotion_{name}.csv", index=False)
    print(f"{name:5s} rows kept: {len(df):5d}   {df['mood'].value_counts().to_dict()}")
print("Done.")
