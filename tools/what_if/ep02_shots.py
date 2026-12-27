"""EP02 shot table: (shot id, voice line, start phrase or None, transition-in, camera style)
transition: cut | dis (short dissolve) | dip | flash | glitch | black
camera: in | out | inL | inR | panL | panR | punch | up | (None = auto, alternating)
A shot starts when its start phrase begins (a few frames early). Long shots are split into several camera angles.
"""
SHOTS = [
 # ---- HOOK
 ('H1', 1, 'Never sleeps', 'cut', 'punch'), ('H2', 1, 'Never gets', 'cut', 'punch'), ('H3', 1, 'Never takes', 'cut', 'punch'),
 ('H4', 2, None, 'dis', 'in'),
 ('H5a', 3, None, 'dis', 'in'), ('H5b', 3, 'Your job', 'cut', 'punch'), ('H5c', 3, 'Your food', 'cut', 'punch'), ('H5d', 3, 'Your power', 'cut', 'punch'),
 ('H5e', 3, 'Maybe even', 'dis', 'out'),
 ('H6', 4, None, 'dis', 'in'), ('H7', 5, None, 'flash', 'punch'),
 ('H8', 6, None, 'dis', 'in'), ('H9', 6, "It's something", 'dis', 'in'), ('H10', 7, None, 'dis', 'out'),
 # ---- THE DEAL
 ('D1', 8, None, 'dip', 'in'),
 ('D2', 9, None, 'dis', 'inR'), ('D3', 9, 'Another lets', 'dis', 'inL'), ('D4a', 9, 'Then hospitals', 'cut', 'punch'), ('D4b', 9, 'Then farms', 'cut', 'punch'),
 ('D4c', 9, 'Then government', 'cut', 'in'),
 ('D5', 10, None, 'dis', 'out'),
 ('D6a', 11, None, 'dis', 'inL'), ('D6b', 11, 'The AI can see', 'dis', 'inR'), ('D6c', 11, 'and governments begin', 'dis', 'in'),
 ('D7a', 12, None, 'dis', 'in'), ('D7b', 12, 'Then governments follow', 'dis', 'in'), ('D7c', 12, 'Then they let', 'dis', 'in'),
 ('D8', 13, None, 'dis', 'out'),
 ('D9', 14, None, 'dis', 'in'), ('D10', 15, None, 'dis', 'inL'), ('D11', 16, None, 'dis', 'inR'), ('D12', 17, None, 'dis', 'in'),
 ('D13', 18, None, 'dis', 'in'), ('D14', 19, None, 'dis', 'inL'), ('D15', 20, None, 'dis', 'in'),
 # ---- HOUR 1
 ('R1', 22, None, 'dip', 'in'),
 ('R2a', 23, None, 'dis', 'in'), ('R2a2', 23, 'A busy road', 'dis', 'in'), ('R2b', 23, 'An empty road', 'dis', 'in'),
 ('R3', 24, None, 'dis', 'inL'), ('R4', 25, None, 'dis', 'inR'), ('R5', 26, None, 'dis', 'in'), ('R5x', 27, None, 'dis', 'in'), ('R6', 29, None, 'dis', 'in'),
 # ---- DAY 1
 ('Y1', 30, None, 'dip', 'out'), ('Y2a', 31, 'And food', 'dis', 'in'), ('Y2b', 31, 'The AI tracks', 'dis', 'inR'),
 ('Y3', 32, None, 'dis', 'inL'), ('Y4', 34, None, 'dis', 'in'), ('Y5', 35, None, 'dis', 'in'), ('Y6', 39, None, 'dis', 'in'),
 # ---- WEEK 1
 ('W1', 40, None, 'dip', 'in'), ('W2', 41, None, 'dis', 'in'), ('W3', 42, None, 'dis', 'inL'), ('W4', 44, None, 'dis', 'in'),
 ('W5', 45, None, 'dis', 'in'), ('W6', 49, None, 'dis', 'in'),
 # ---- MONTH 1
 ('M1', 51, None, 'dip', 'in'), ('M2', 52, None, 'dis', 'inR'), ('M3', 54, None, 'dis', 'in'), ('M4', 55, None, 'dis', 'in'),
 ('M5', 59, None, 'dis', 'in'), ('M6', 60, None, 'flash', 'punch'), ('M7', 62, None, 'dis', 'in'), ('M8', 63, None, 'dis', 'out'),
 # ---- MONTH 3
 ('J1', 64, None, 'dip', 'in'), ('J2', 66, None, 'dis', 'in'), ('J3', 67, None, 'dis', 'inL'), ('J4', 70, None, 'dis', 'in'),
 ('J5', 71, None, 'dis', 'in'), ('J6', 72, None, 'dis', 'in'),
 # ---- YEAR 1
 ('K1', 73, None, 'dip', 'in'), ('K2', 74, None, 'dis', 'inR'), ('K3', 75, None, 'dis', 'in'), ('K4', 77, None, 'dis', 'inL'),
 ('K5', 79, None, 'dis', 'in'), ('K6', 80, None, 'dis', 'in'), ('K7', 81, None, 'dis', 'out'),
 # ---- YEAR 7  (failure: glitches, blackouts)
 ('V1', 82, None, 'dip', 'in'), ('V2', 83, None, 'dis', 'out'), ('V3', 84, None, 'glitch', 'in'), ('V4', 85, None, 'glitch', 'in'),
 ('V5', 86, None, 'glitch', 'punch'), ('V6', 86, 'Trains pause', 'glitch', 'punch'), ('V7', 86, 'Hospital schedules', 'glitch', 'punch'),
 ('V8', 86, 'Some power', 'black', 'in'),
 ('V9', 87, None, 'glitch', 'in'), ('V10', 88, None, 'dis', 'in'), ('V11', 88, 'people are waiting', 'dis', 'in'), ('V12', 88, 'from a system', 'dis', 'in'),
 ('V13', 89, None, 'dis', 'in'), ('V14', 90, None, 'dis', 'inR'), ('V15', 91, None, 'dis', 'inL'), ('V16', 92, None, 'dis', 'in'),
 ('V17', 94, None, 'dis', 'in'), ('V18', 95, None, 'dis', 'in'),
 # ---- YEAR 10
 ('T1', 96, None, 'dip', 'in'), ('T2', 97, None, 'dis', 'in'), ('T3', 97, 'Independent backups', 'dis', 'in'), ('T4', 97, 'Manual controls', 'dis', 'in'),
 ('T5', 98, None, 'dis', 'in'), ('T6', 99, None, 'dis', 'in'), ('T7', 101, None, 'dis', 'in'), ('T8', 102, None, 'dis', 'in'),
 ('T9', 103, None, 'dis', 'in'), ('T10', 104, None, 'dis', 'in'),
 # ---- YEAR 25
 ('P1', 107, None, 'dip', 'in'), ('P2', 108, None, 'dis', 'in'), ('P3', 109, None, 'dis', 'inR'), ('P4', 111, None, 'dis', 'in'),
 ('P5', 112, None, 'dis', 'in'), ('P6', 113, None, 'dis', 'in'), ('P7', 114, None, 'dis', 'in'),
 # ---- YEAR 100
 ('Z1', 115, None, 'dip', 'in'), ('Z2', 117, None, 'dis', 'inR'), ('Z3', 118, None, 'dis', 'inL'), ('Z4', 119, None, 'dis', 'in'),
 ('Z5', 120, None, 'dis', 'in'), ('Z6', 121, None, 'dis', 'in'), ('Z7', 122, None, 'dis', 'in'), ('Z8', 123, None, 'dis', 'in'), ('Z9', 124, None, 'dis', 'in'),
 # ---- HOW COULD IT HAPPEN
 ('Q1', 125, None, 'dip', 'in'), ('Q2', 126, None, 'dis', 'in'), ('Q3', 127, None, 'dis', 'inR'), ('Q4', 128, None, 'dis', 'in'),
 ('Q5', 130, None, 'dis', 'in'), ('Q6', 132, None, 'dis', 'in'), ('Q7', 133, None, 'dis', 'in'), ('Q8', 134, None, 'dis', 'in'),
 ('Q9', 135, None, 'dis', 'in'), ('Q10', 136, None, 'dis', 'in'), ('Q11', 137, None, 'dis', 'out'),
 # ---- OUTRO
 ('O2', 140, None, 'dip', 'in'), ('O3', 141, None, 'dis', 'in'), ('O4', 142, None, 'dis', 'in'), ('O5', 143, None, 'dis', 'in'),
]
# HUD: shot id -> (label, AI control %, human say %, mode)   mode: None | 'err' | 'good'
HUD = {
 'D1': ('THE DEAL', 2, 98), 'D2': ('THE DEAL', 8, 92), 'D3': ('THE DEAL', 14, 86), 'D4a': ('THE DEAL', 20, 80), 'D4b': ('THE DEAL', 26, 74),
 'D4c': ('THE DEAL', 32, 68), 'D5': ('THE DEAL', 42, 58), 'D6c': ('THE DEAL', 48, 52), 'D7a': ('THE DEAL', 48, 52), 'D7b': ('THE DEAL', 66, 34),
 'D7c': ('THE DEAL', 84, 16), 'D8': ('THE DEAL', 86, 14),
 'R1': ('HOUR 1', 88, 12), 'Y1': ('DAY 1', 90, 10), 'W1': ('WEEK 1', 92, 8), 'M1': ('MONTH 1', 93, 7), 'J1': ('MONTH 3', 94, 6),
 'K1': ('YEAR 1', 96, 4), 'V1': ('YEAR 7', 97, 3), 'V3': ('YEAR 7', 97, 3, 'err'), 'V5': ('YEAR 7', 40, 3, 'err'), 'V8': ('YEAR 7', 0, 3, 'err'),
 'V13': ('YEAR 7', 0, 2, 'err'), 'V17': ('YEAR 7', 0, 2, 'err'),
 'T1': ('YEAR 10', 0, 6), 'T2': ('YEAR 10', 55, 45), 'T9': ('YEAR 10', 55, 45, 'good'),
 'P1': ('YEAR 25', 62, 38), 'P4': ('YEAR 25', 78, 22), 'P6': ('YEAR 25', 78, 22),
 'Z1': ('YEAR 100', 60, 40), 'Z2': ('ROAD 1  ·  A TOOL', 22, 78, 'good'), 'Z3': ('ROAD 2  ·  HANDED OVER', 97, 3, 'err'),
 'Z4': ('ROAD 3  ·  SHARED', 50, 50, 'good'), 'Z5': ('YEAR 100', 50, 50),
 'Q2': ('TODAY', 12, 88), 'Q3': ('TODAY', 28, 72), 'Q5': ('TODAY', 28, 72),
 'O2': ('YOUR CHOICE', 60, 40), 'O3': ('YOUR CHOICE', 35, 65, 'good'),
}
HUD_OFF = ['H1', 'D1', 'Q6', 'O4']           # HUD hidden from these shots on (until the next HUD key)
HUD_ON_AGAIN = {}                              # handled implicitly by keys
SECTION_TITLES = {   # first shot of section -> big title
 'D1': 'THE DEAL', 'R1': 'HOUR 1', 'Y1': 'DAY 1', 'W1': 'WEEK 1', 'M1': 'MONTH 1', 'J1': 'MONTH 3', 'K1': 'YEAR 1', 'V1': 'YEAR 7',
 'T1': 'YEAR 10', 'P1': 'YEAR 25', 'Z1': 'YEAR 100', 'Q1': 'COULD THIS HAPPEN?',
}
