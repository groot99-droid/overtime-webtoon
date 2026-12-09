"""OVERTIME season 2, episode 4 "Everything They Hold Dear" lettering, v1 (2026-12-09).
Imported by build_reader.py when run with `ep9`.

Same item format as lettering.py. Frames ending in `m` are moving panels; frames ending in `v`
are the big play-once clips. Bands mark the three flashbacks, which continue season 1 episode 4.
Positions were placed from contact-sheet thumbnails, then checked in the browser.
"""
C, S, X = "cap", "say", "sfx"

SETS = [
    ("vid", [("0.1v", [(C, "tl", "The Golden Citadel. Nobody offered them a chair.")])]),
    ("grid", [("0.2a", [(C, "tl", "Three sets of handcuffs. One very long staircase.")]),
              ("0.2b", [(S, "bl", "Cheap cuffs. Pot metal.")]),
              ("0.2c", [(S, "tl", "Mind the marble. It is worth more than your town.")])]),
    ("cin", [("0.3m", [(C, "bl", "It hung where a chandelier should be.")])]),
    ("cin", [("1.1", [(S, "br", "You break things. I buy things. Guess which one lasts.")])]),
    ("grid", [("1.2a", [(S, "bl", "Is there a point coming?")]),
              ("1.2b", [(S, "bl", "…It is beautiful, though.")]),
              ("1.2c", [(X, "tl", "HNNNGH")])]),
    ("cin", [("1.3m", [(C, "tl", "Upstairs, the Council of the Stonks Lords was already celebrating.")])]),
    ("grid", [("1.4a", [(S, "bl", "Much liquidation.")]),
              ("1.4b", [(S, "bl", "Bullish.")])]),
    ("cin", [("1.5", [(S, "bl", "Phase two. I call it the Great Liquidation.")])]),
    ("vid", [("2.1v", [(C, "tr", "Every town that costs more than it makes.")])]),
    ("grid", [("2.2a", [(C, "bl", "First on the list: Mill Falls.")]),
              ("2.2b", [(S, "bl", "…That's my dad's shop.")]),
              ("2.2c", [(S, "tl", "Your severance, gentlemen.")])]),
    ("grid", [("2.3a", [(S, "bc", "You can't just delete a town!")]),
              ("2.3b", [(S, "bl", "Nothing personal. It never is.")])]),

    ("band", "Cal"),
    ("cin", [("3.1", [(C, "tl", "Cal thought about the shop.")])]),
    ("grid", [("3.2a", [(C, "bl", "Attempt thirty-one was still on the wall. His father hung it there himself.")]),
              ("3.2b", [(C, "bl", "He still never said “good job.”")]),
              ("3.2c", [(C, "tl", "Last spring he slid the keys across the bench instead.")])]),
    ("cin", [("3.3m", [(C, "tl", "That was the whole speech.")])]),
    ("grid", [("3.4a", [(C, "tl", "Phase two had a line for Rourke Fabrication.")]),
              ("3.4b", [(C, "bl", "It was one word long.")])]),
    ("cin", [("3.5m", [(X, "tl", "KRRRUMMM")])]),

    ("band", "Theo"),
    ("cin", [("4.1", [(C, "tl", "Theo thought about the one professor who answered his email.")])]),
    ("grid", [("4.2a", [(C, "bl", "She still circled his mistakes. She still called them “the good part.”")]),
              ("4.2b", [(S, "bl", "A lab coat, Mr Marchetti. You earned the stains.")]),
              ("4.2c", [(C, "tl", "Coil Mark One. That was mostly tape too.")])]),
    ("cin", [("4.3m", [(X, "bl", "ZZAKK!")])]),
    ("grid", [("4.4a", [(C, "tl", "Phase two closed every lab that had never turned a profit.")]),
              ("4.4b", [(C, "bl", "Hers never had. That was the point of it.")])]),

    ("band", "Bastien"),
    ("cin", [("5.1", [(C, "tl", "Bastien thought about six in the morning.")])]),
    ("grid", [("5.2a", [(S, "bl", "Showing up. That's all it ever was.")]),
              ("5.2b", [(C, "tl", "The kid in the red shirt was up to eleven.")]),
              ("5.2c", [(C, "bl", "Coach put him on the wall.")])]),
    ("cin", [("5.3m", [(X, "tr", "YEAHHH!")])]),
    ("grid", [("5.4a", [(C, "tl", "Phase two sold the building for the land.")]),
              ("5.4b", [(C, "bl", "Nobody told the kid.")])]),
    ("cin", [("5.5m", [(C, "bl", "He showed up anyway.")])]),

    ("band", "Now"),
    ("cin", [("6.1", [(C, "tl", "He had made one mistake."), (C, "br", "He had shown them the list.")])]),
    ("grid", [("6.2a", [(S, "bl", "No.")]),
              ("6.2b", [(S, "bl", "Not them.")]),
              ("6.2c", [(S, "bl", "Not one of them.")])]),
    ("cin", [("6.3m", [(C, "bl", "Worth nothing kept. Everything spent.")])]),
    ("grid", [("6.4a", [(S, "bl", "Orang. Why is it doing that?")]),
              ("6.4b", [(S, "bl", "They asked, sir. For someone else. You only bought it.")])]),
    ("vid", [("6.5v", [(X, "tl", "KRAK!")])]),
    ("cin", [("6.6m", [(X, "tl", "FWOOOOM")])]),
    ("grid", [("6.7a", [(C, "tl", "Somewhere, a clock ran past five.")]),
              ("6.7b", [(S, "bl", "What ARE they?")])]),
    ("cin", [("6.8m", [(C, "bl", "Back home they had a word for this.")])]),
    ("vid", [("6.9v", [(C, "tl", "Overtime.")])]),
    ("grid", [("6.10a", [(X, "tl", "RRAAAHH!")]),
              ("6.10b", []),
              ("6.10c", [])]),
    ("cin", [("6.11", [(C, "bl", "To be continued.")])]),
    ("band", "End of episode 4"),
]
