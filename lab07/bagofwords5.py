
from collections import Counter
import re
import json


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

    def save(self, filename):
        """Zapisuje dane obiektu do pliku JSON."""
        with open(filename, 'w', encoding='utf-8') as file:
            json.dump(
                self._counts,
                file,
                ensure_ascii=False,
                indent=4
            )

    @classmethod
    def load(cls, filename):
        """Odczytuje dane z pliku JSON i tworzy obiekt."""
        with open(filename, 'r', encoding='utf-8') as file:
            data = json.load(file)

        result = cls()
        result._counts = Counter(data)

        return result


# Przykładowe użycie

words = BagOfWords(
    "Hamlet Hamlet Shakespeare Shakespeare drama"
)

# Zapis do JSON
words.save("hamlet.json")

print("Zapisano dane do pliku hamlet.json")

# Odczyt z JSON
loaded_words = BagOfWords.load("hamlet.json")

print("\nOdczytane dane:")
print(loaded_words)

print("\nLiczba wystąpień słowa Hamlet:")
print(loaded_words["hamlet"])
