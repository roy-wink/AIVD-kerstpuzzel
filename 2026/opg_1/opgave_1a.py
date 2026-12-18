from itertools import product

letters = [
    "KL",
    "R",
    "SB",
    "AI",
    "K",
    "IA",
    "S",
    "A",
    "ABCDEFGHIJKLMNOPQRSTUVW",
    "U",
    "AJ",
    "KE",
    "AE"
]

# Woordenlijst inladen en indexeren
wordlist = {}

with open("wordlist.txt", encoding="utf-8") as f:
    for line in f:
        word = line.strip().upper()

        if len(word) == len(letters):
            key = "".join(sorted(word))
            wordlist.setdefault(key, []).append(word)

# Alle mogelijke lettercombinaties evalueren
results = set()

for combination in product(*letters):
    key = "".join(sorted(combination))
    # print(key)

    if key in wordlist:
        results.update(wordlist[key])

# Resultaten weergeven
print(f"Aantal gevonden woorden: {len(results)}")

for word in sorted(results):
    print(word)