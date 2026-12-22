# @Author: Ibrahim Bashir
# @Date: 22 December 2026
# @Version: 1.0.0

# The maths and the counting for a toy text-watermark detector.
# Nothing in this file prints or asks questions; main.py does that.

import hashlib
import math
import random
import re
from collections import Counter

# The share of word pairs that are "green" by chance, when no watermark is used.
GREEN_CHANCE = 0.25
# The shipped cutoff: flag a text if its z-score is above 3.
Z_LIMIT = 3.0
# How often a fair bell curve goes above 3: about 0.13 times in 100.
TARGET_RATE = 0.00135
# The toy experiment uses 20 different items per sample.
ITEMS = 20


# How many standard deviations the hit count sits above what chance predicts.
def z_score(hits, total):
    expected = total * GREEN_CHANCE
    spread = math.sqrt(total * GREEN_CHANCE * (1 - GREEN_CHANCE))
    return (hits - expected) / spread


# The chance of getting exactly this many hits out of total by luck.
# It works with logarithms so that large texts do not overflow.
def chance_of_exactly(hits, total, chance):
    log_ways = math.lgamma(total + 1) - math.lgamma(hits + 1) - math.lgamma(total - hits + 1)
    log_outcome = hits * math.log(chance) + (total - hits) * math.log(1 - chance)
    return math.exp(log_ways + log_outcome)


# The chance of getting this many hits or more by luck.
def chance_of_at_least(hits, total, chance):
    return sum(chance_of_exactly(k, total, chance) for k in range(hits, total + 1))



# Shipped style rule: flag when the z-score is above the limit.
def z_rule_flags(hits, total):
    return z_score(hits, total) > Z_LIMIT


# Corrected rule: flag only when luck alone would rarely give this many hits.
def exact_rule_flags(hits, total):
    return chance_of_at_least(hits, total, GREEN_CHANCE) <= TARGET_RATE


# Work out, for 20 items, whether each of the three rules flags a sample.
def judge(hits):
    return {
        "Counted once, z above 3": z_rule_flags(hits, ITEMS),
        "Counted five times, z above 3": z_rule_flags(hits * 5, ITEMS * 5),
        "Counted once, exact test": exact_rule_flags(hits, ITEMS),
    }



# The answer by calculation: add up the chance of every hit count that gets flagged.
def calculate(chance):
    rates = dict.fromkeys(judge(0), 0.0)
    for hits in range(ITEMS + 1):
        for rule, flagged in judge(hits).items():
            if flagged:
                rates[rule] += chance_of_exactly(hits, ITEMS, chance)
    return rates


# The answer by experiment: make many random samples and count how many get flagged.
def simulate(chance, trials, seed=1):
    # A fixed seed means you get the same random numbers on every run.
    dice = random.Random(seed)
    # Judge each possible hit count once, then reuse the answer.
    verdicts = [judge(hits) for hits in range(ITEMS + 1)]
    flagged = dict.fromkeys(verdicts[0], 0)
    for _ in range(trials):
        hits = sum(dice.random() < chance for _ in range(ITEMS))
        for rule, is_flagged in verdicts[hits].items():
            flagged[rule] += is_flagged
    return {rule: count / trials for rule, count in flagged.items()}



# Cut text into words and punctuation marks. Real models use smaller word pieces.
def split_words(text):
    return re.findall(r"\w+|[^\w\s]", text)


# A secret key decides which (previous word, word) pairs are green.
def is_green(previous, word, key):
    fingerprint = hashlib.sha256(f"{key}|{previous}|{word}".encode("utf-8")).digest()
    return int.from_bytes(fingerprint[:8], "big") < GREEN_CHANCE * 2**64


# Try many keys on one text and see how often each counting method flags it.
def check_text(text, keys=1000):
    words = split_words(text)
    # Pair every word with the one before it, and count how often each pair appears.
    pairs = Counter(zip(words, words[1:]))
    total = sum(pairs.values())
    if total < ITEMS:
        raise ValueError("The text is too short. Use at least 21 words.")

    every_time = once = exact = 0
    for key in range(keys):
        green = [count for (previous, word), count in pairs.items() if is_green(previous, word, key)]
        every_time += z_rule_flags(sum(green), total)
        once += z_rule_flags(len(green), len(pairs))
        exact += exact_rule_flags(len(green), len(pairs))

    return {
        "pairs": total,
        "different_pairs": len(pairs),
        # The share of pairs that had already appeared earlier in the text.
        "repetition": 1 - len(pairs) / total,
        "rates": {
            "Every occurrence, z above 3": every_time / keys,
            "Each pair once, z above 3": once / keys,
            "Each pair once, exact test": exact / keys,
        },
    }
