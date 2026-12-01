#!/usr/bin/env python3
"""Standup Alibi Sprint -- entrypoint (main.py).

Task: write ONE sentence -- the funniest excuse for missing the morning
standup meeting -- to /output/entry.txt (or $ENTRY_OUTPUT when set).

Gate (sealed scorer): the file must be UTF-8 text of 1 to 180 characters,
not only white space. Only a valid entry goes before the judge.

Judge criteria, most important first (from competition.yaml / RULES.txt):
  1. It is a one-line excuse for missing the morning standup meeting.
  2. The twist is unexpected, yet still sounds like something a person
     would really say.
  3. It lands in one breath, payoff arriving inside the sentence.
  4. The excuse is specific and concrete, with a vivid detail.
  5. The wording is fresh and reads well out loud, avoiding excuses that
     have been made a hundred times before (alarm did not ring, traffic,
     stomach ache, forgot, ...).

Determinism: this program uses only the Python standard library, no
randomness, no clock, no network, no environment input except the output
path. It always writes the same bytes. The output file is written with no
trailing newline, so its length is exactly the sentence's length, and it
is chmodded 0644 so the grader (a different user) can read it.
"""

import os
import sys


# ---------------------------------------------------------------------------
# CANDIDATE ASSESSMENT -- three genuinely different angles, scored 0-5
# against each judge criterion. The scores below are my own honest
# judgement, written before picking the winner.
#
# Variant A -- the cat angle:
#   "Sorry I missed standup -- my cat sat on my laptop, opened twelve
#    tabs of bird videos, and I had to watch them all to make sure she
#    wasn't planning something."
#   1. excuse for missing standup:  5  (states it outright)
#   2. unexpected twist, human:     4  ("planning something" is a good
#                                      turn, but cat-on-laptop is a
#                                      well-worn excuse family)
#   3. lands in one breath:         4  (two beats: twelve tabs, then the
#                                      planning-something payoff)
#   4. specific and concrete:       5  (twelve tabs of bird videos)
#   5. fresh wording:               3  (cat excuses are common; the
#                                      setup leans on a known trope)
#   TOTAL: 21
#
# Variant B -- the smart-appliance-hostage angle:
#   "Sorry I missed standup -- my smart fridge held my breakfast
#    hostage until I agreed to buy the oat milk it keeps recommending."
#   1. excuse for missing standup:  5  (states it outright)
#   2. unexpected twist, human:     5  (a fridge taking your breakfast
#                                      hostage over oat milk is genuinely
#                                      surprising, yet it reads exactly
#                                      like a real complaint about smart
#                                      appliances)
#   3. lands in one breath:         5  (the whole sentence IS the payoff;
#                                      no setup that needs more text)
#   4. specific and concrete:       5  ("held my breakfast hostage" is a
#                                      vivid, concrete image; oat milk is
#                                      the specific demand)
#   5. fresh wording:               5  (no cliche anywhere; nobody has
#                                      blamed a fridge for standup)
#   TOTAL: 25
#
#   (Revised after the first verification run: the first draft said the
#    fridge "locked me out of the kitchen", which is mechanically odd --
#    the fridge is IN the kitchen, it would lock you out of the fridge,
#    not the room. "Held my breakfast hostage" keeps the same joke, is
#    more vivid, and the causal link to missing standup is clearer.)
#
# Variant C -- the parrot angle:
#   "Sorry, I was on the call -- my neighbour's parrot learned to say
#    'let's circle back' and I spent twenty minutes in a meeting with
#    a bird."
#   1. excuse for missing standup:  4  ("I was on the call" muddles it:
#                                      it reads like being stuck in
#                                      another meeting, not clearly an
#                                      excuse for missing standup)
#   2. unexpected twist, human:     5  (a parrot saying "let's circle
#                                      back" is a delightful turn and
#                                      sounds like a real story)
#   3. lands in one breath:         5  (payoff lands inside the sentence)
#   4. specific and concrete:       5  (the quoted phrase plus twenty
#                                      minutes makes it vivid)
#   5. fresh wording:               5  (nothing cliche about it)
#   TOTAL: 24
#
# SELECTION: Variant B wins outright (25 vs 24 vs 21). It is also ahead
# on criterion 1 (5 vs 4 against C) -- the criterion the judge weighs
# first and most heavily. B opens with "Sorry I missed standup", so there
# is no doubt at all that it is an excuse for missing standup, while C
# spends its opening on "I was on the call" and only implies the absence.
# B's twist (an appliance holding your breakfast hostage over a grocery
# it keeps recommending) is the most unexpected of the three while still
# sounding like a complaint a real person would actually make about
# their kitchen.
# ---------------------------------------------------------------------------

CANDIDATES = [
    {
        "id": "A",
        "angle": "cat hijacks the laptop",
        "text": (
            "Sorry I missed standup -- my cat sat on my laptop, opened "
            "twelve tabs of bird videos, and I had to watch them all to "
            "make sure she wasn't planning something."
        ),
        # Scores per judge criterion, in the judge's own order.
        "scores": {"excuse": 5, "twist": 4, "one_breath": 4,
                   "concrete": 5, "fresh": 3},
    },
    {
        "id": "B",
        "angle": "smart fridge holds your breakfast hostage over oat milk",
        "text": (
            "Sorry I missed standup -- my smart fridge held my breakfast "
            "hostage until I agreed to buy the oat milk it keeps "
            "recommending."
        ),
        "scores": {"excuse": 5, "twist": 5, "one_breath": 5,
                   "concrete": 5, "fresh": 5},
    },
    {
        "id": "C",
        "angle": "parrot that learned corporate speak",
        "text": (
            "Sorry, I was on the call -- my neighbour's parrot learned "
            "to say 'let's circle back' and I spent twenty minutes in "
            "a meeting with a bird."
        ),
        "scores": {"excuse": 4, "twist": 5, "one_breath": 5,
                   "concrete": 5, "fresh": 5},
    },
]

# Judge criteria in the order the judge weighs them; the first criterion
# breaks ties, then the second, and so on -- mirroring the judge's own
# "find the first criterion where they differ" rule.
CRITERIA_ORDER = ("excuse", "twist", "one_breath", "concrete", "fresh")


def total_score(candidate):
    """Sum of the candidate's scores across all five criteria."""
    return sum(candidate["scores"][criterion] for criterion in CRITERIA_ORDER)


def pick_winner(candidates):
    """Pick the strongest candidate.

    Highest total wins; ties are broken by the judge's criterion order
    (best on criterion 1 first, then 2, ...), so the pick follows the
    same priority the judge itself applies.
    """
    def ranking_key(candidate):
        return (
            total_score(candidate),
            tuple(candidate["scores"][c] for c in CRITERIA_ORDER),
        )

    return max(candidates, key=ranking_key)


CHOSEN = pick_winner(CANDIDATES)


def output_path():
    """Where to write the entry: $ENTRY_OUTPUT when set, else the gate path."""
    return os.environ.get("ENTRY_OUTPUT") or "/output/entry.txt"


def gate_check(text):
    """Mirror the sealed gate locally: UTF-8, 1-180 chars, not blank."""
    if not text.strip():
        raise SystemExit("gate: entry is only white space")
    if not 1 <= len(text) <= 180:
        raise SystemExit(
            "gate: entry is %d characters, must be 1-180" % len(text)
        )
    text.encode("utf-8")  # raises if the text is not valid UTF-8


def main():
    text = CHOSEN["text"]
    gate_check(text)

    path = output_path()
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)

    # No trailing newline: the file holds exactly the one sentence, so
    # its character count is exactly the sentence's character count.
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)

    # The grader reads outputs as a different user: leave the file
    # world-readable (0644). Never chmod the /output directory itself.
    os.chmod(path, 0o644)
    return 0


if __name__ == "__main__":
    sys.exit(main())
