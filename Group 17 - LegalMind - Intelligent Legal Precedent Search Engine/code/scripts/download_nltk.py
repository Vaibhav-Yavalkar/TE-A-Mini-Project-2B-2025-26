"""Download NLTK data required for preprocessing."""

import nltk

NLTK_DATA = ["stopwords", "punkt", "punkt_tab"]

if __name__ == "__main__":
    for name in NLTK_DATA:
        print(f"Downloading NLTK {name}...")
        nltk.download(name, quiet=True)
    print("NLTK data ready.")
