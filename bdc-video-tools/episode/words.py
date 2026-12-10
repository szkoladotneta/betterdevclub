"""Words of one track in a range (export time).  Usage: python3 words.py K 1480 1500"""
import sys, re
from speech import load_words


def norm(w): return re.sub(r"[^\wąćęłńóśźż0-9%]", "", w.lower())


def find(who, phrase, after=0, before=1e9):
    W = load_words(who); ph = [norm(x) for x in phrase.split()]
    res = []
    for i in range(len(W) - len(ph) + 1):
        if W[i][0] < after or W[i][0] > before: continue
        if all(norm(W[i + j][2]) == ph[j] for j in range(len(ph))): res.append(i)
    return W, res


def ctx(who, a, b):
    for w in load_words(who):
        if a <= w[0] <= b: print(f"{who} {w[0]:8.3f}-{w[1]:8.3f} {w[2]} ({w[3]:.2f})")


if __name__ == '__main__':
    ctx(sys.argv[1], float(sys.argv[2]), float(sys.argv[3]))
