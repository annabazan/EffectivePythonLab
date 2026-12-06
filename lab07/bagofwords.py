
from collections import Counter
import re
import urllib.request
import pickle
import os
import time
import io


class BagOfWords:
    def __init__(self, source=''):
        self._counts = Counter()

        if isinstance(source, str):
            self._add_text(source)
        else:
            for line in source:
                self._add_text(line)

    def _add_text(self, text):
        words = re.findall(r"[^\W\d_]+", text.casefold(), re.UNICODE)
        self._counts.update(words)

    def __iter__(self):
        return iter(sorted(
            self._counts,
            key=lambda w: (-self._counts[w], w)
        ))

    def __str__(self):
        return ', '.join(
            f'{w}:{self._counts[w]}' for w in self
        )

    def __contains__(self, word):
        return word.casefold() in self._counts

    def __add__(self, other):
        result = BagOfWords()
        result._counts = self._counts + other._counts
        return result

    def __getitem__(self, word):
        return self._counts[word.casefold()]

    def __setitem__(self, word, count):
        self._counts[word.casefold()] = count


url = "https://www.gutenberg.org/cache/epub/1787/pg1787.txt"

with urllib.request.urlopen(url) as response:
    text = response.read().decode('utf-8')

words = BagOfWords(text)

print("Liczba wystąpień słowa Hamlet:", words["hamlet"])


# ==================================
# METODA 1: pickle.dump() i pickle.load()
# ==================================

start = time.perf_counter()

with open("hamlet.pkl", "wb") as file:
    pickle.dump(words, file)

save_time = time.perf_counter() - start

start = time.perf_counter()

with open("hamlet.pkl", "rb") as file:
    loaded_words = pickle.load(file)

load_time = time.perf_counter() - start

file_size = os.path.getsize("hamlet.pkl")

print("\n--- METODA 1: dump() / load() ---")
print("Czas zapisu:", save_time, "sekundy")
print("Czas odczytu:", load_time, "sekundy")
print("Rozmiar pliku:", file_size, "bajtów")


# ==================================
# METODA 2: pickle.dumps() i pickle.loads()
# ==================================

start = time.perf_counter()

data = pickle.dumps(words)

save_time_2 = time.perf_counter() - start

start = time.perf_counter()

loaded_words_2 = pickle.loads(data)

load_time_2 = time.perf_counter() - start

print("\n--- METODA 2: dumps() / loads() ---")
print("Czas zapisu:", save_time_2, "sekundy")
print("Czas odczytu:", load_time_2, "sekundy")
print("Rozmiar danych:", len(data), "bajtów")


# ==================================
# PORÓWNANIE PROTOKOŁÓW PICKLE
# ==================================

print("\n--- PORÓWNANIE PROTOKOŁÓW ---")

for protocol in range(pickle.HIGHEST_PROTOCOL + 1):
    serialized = pickle.dumps(words, protocol=protocol)
    print(
        f"Protokół {protocol}: "
        f"{len(serialized)} bajtów"
    )


# ==================================
# SPRAWDZENIE POPRAWNOŚCI
# ==================================

print("\n--- SPRAWDZENIE ODCZYTU ---")

print("Oryginalny Hamlet:", words["hamlet"])
print("Odczytany z pliku:", loaded_words["hamlet"])
print("Odczytany z pamięci:", loaded_words_2["hamlet"])

print(
    "Czy obiekty są zgodne:",
    words._counts == loaded_words._counts
)
