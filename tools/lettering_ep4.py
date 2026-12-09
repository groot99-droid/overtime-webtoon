"""OVERTIME Ep.4 "Trial and Error" lettering, v1 (2026-12-08). Imported by build_reader.py when run with `ep4`.

Same item format as lettering.py. Bands mark the three flashbacks.
Positions were placed from contact-sheet thumbnails, then checked in the browser.
"""
C, S, X = "cap", "say", "sfx"

SETS = [
    ("cin", [("0.1", [(C, "tl", "Kirk Corp, sub-level nine. Hour six.")])]),
    ("grid", [("0.2a", [(C, "tl", "Nobody had said a word.")]),
              ("0.2b", []),
              ("0.2c", [(C, "bl", "So each of them went somewhere else.")])]),

    ("band", "Cal, age 17"),
    ("cin", [("1.1", [(C, "tl", "Mill Falls, eleven years ago. Rourke Fabrication had six weeks left.")])]),
    ("grid", [("1.2a", [(C, "bl", "His father gave him one bracket to weld. One.")]),
              ("1.2b", [(C, "bc", "It looked like chewed gum.")]),
              ("1.2c", [(X, "tc", "KRAK")])]),
    ("grid", [("1.3a", [(C, "tl", "He didn't go home.")]),
              ("1.3b", [(X, "tr", "SKRRRR")])]),
    ("vid", [("1.4v", [(C, "tl", "Attempt thirty-one.")])]),
    ("grid", [("1.5a", [(C, "tl", "Morning.")]),
              ("1.5b", [])]),
    ("cin", [("2.1", [(S, "tc", "Open at seven. Don't be late.")])]),
    ("grid", [("2.2a", [(C, "bl", "He never once said “good job.”")]),
              ("2.2b", [(C, "bl", "He said it the only way he knew how.")])]),

    ("band", "Theo, age 20"),
    ("cin", [("3.1", [(C, "tr", "Three applications. Three letters that began “unfortunately.”")])]),
    ("grid", [("3.2a", [(C, "tl", "The third one came on his birthday.")]),
              ("3.2b", []),
              ("3.2c", [(X, "tl", "FWOOMP")])]),
    ("grid", [("3.3a", [(C, "bl", "Then he did the thing nobody teaches you.")]),
              ("3.3b", [(C, "bl", "He wrote down exactly how he got it wrong.")])]),
    ("vid", [("3.4v", [(C, "tl", "Attempt fifty-four.")])]),
    ("grid", [("3.5a", [(S, "bl", "…oh.")]),
              ("3.5b", [])]),
    ("cin", [("4.1", [(C, "tc", "He took the notebook to the one professor who answered his email.")])]),
    ("grid", [("4.2a", [(S, "tl", "You burned a hole in a desk.")]),
              ("4.2b", [(S, "bl", "The good part, Mr Marchetti. Most people throw it away.")])]),

    ("band", "Bastien, age 15"),
    ("cin", [("5.1", [(C, "tc", "Bastien Leroux was the smallest kid Mill Falls High ever let on the team.")])]),
    ("grid", [("5.2a", [(C, "bl", "He dropped every lift. Every one.")]),
              ("5.2b", []),
              ("5.2c", [(C, "tl", "He stayed late, mostly so nobody would see him leave.")])]),
    ("grid", [("5.3a", [(S, "bl", "You think strong is the bar going up?")]),
              ("5.3b", [(S, "tr", "Strong is showing up again tomorrow.")])]),
    ("vid", [("5.4v", [(C, "tr", "Tomorrow. And the one after.")])]),
    ("grid", [("5.5a", []),
              ("5.5b", [(C, "tr", "He was first in the next morning. He still is.")])]),
    ("cin", [("6.1", [(C, "tr", "Mill Falls, last month.")])]),
    ("grid", [("6.2a", [(S, "tl", "One. Just one. I've got all night.")]),
              ("6.2b", [(S, "bc", "I DID ONE!")])]),

    ("band", "Now"),
    ("cin", [("7.1", [(C, "tl", "Then Cal knocked on the wall.")])]),
    ("grid", [("7.2a", [(X, "br", "TOK TOK")]),
              ("7.2b", [("small", "bl", "tok. tok. tok.")]),
              ("7.2c", [(S, "br", "Ha! We are terrible at prison.")])]),
    ("grid", [("7.3a", [(C, "tl", "“Take this. Don't ask what it does.”")]),
              ("7.3b", [(S, "bl", "…guys?")])]),
    ("vid", [("7.4v", [(X, "tc", "VMMMMMM"), (C, "bl", "It answers anyone who asks. Cal had knocked first.")])]),
    ("cin", [("7.5", [(S, "bc", "Round two.")])]),
    ("band", "End of episode 4"),
]
