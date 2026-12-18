# import string
# from itertools import permutations
# from collections import Counter
from collections import defaultdict

with open('wordlist.txt', 'r') as f:
    dutch_words = f.read().split('\n')
f.close()


def filter_by_pattern(words):
    result = []
    for w in words:
        w = w.lower()
        if (
            len(w) == 5  and
            'k' in w     and
            'c' in w     and
            'i' in w     and
            'g' in w
        ):

            result.append(w)
            
            print(w)

    return result

filter_by_pattern(dutch_words)

def filter_11d(words):
    result = []
    words = sorted(set(w.strip().lower() for w in words))

    lookup = defaultdict(list)

    for w in words:
        if (
            len(w) == 6 and
            w.isalpha() and
            len(set(w)) == 6
        ):
            key = (w[1], w[2], w[4], w[5])
            lookup[key].append(w)

    for w in words:
        if (
            len(w) == 10 and
            w.isalpha() and
            w[5] == w[8] and
            len(set(w)) == len(w) - 1
        ):
            key = (w[2], w[3], w[1], w[5])

            for w1 in lookup.get(key, []):
                if w1[0] not in w and w1[3] not in w:
                    print(w1, w)
                    result.append((w1, w))

    return result

# filter_11d(dutch_words)

def double_pattern(words):
    words_6 =  [w for w in words if len(w) == 6]
    words_10 = [w for w in words if len(w) == 10]
    for w1 in words_6:
        for w2 in words_10:
            if (
                w2[5] == w2[8]  and
                w1[1] == w2[2]  and
                w1[2] == w2[3]  and
                w1[4] == w2[1]
            ):
                print(w1, w2)

# double_pattern(dutch_words)