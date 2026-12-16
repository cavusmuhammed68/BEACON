"""Plain-language walkthrough of the architecture figure, one step at a time.

"focus" lists the parts of the figure that light up (ids from tools/architecture_figure.py);
"links" draws problem-to-solution arrows between parts, written as "from>to".
"""
from __future__ import annotations

STORY = [
    {"focus": ["all"], "links": [],
     "title": "BEACON in one picture",
     "text": "This diagram shows how BEACON keeps 999 calls working when the power goes off. The top row is the problem, the three columns are the research, and the bottom row is the result. Press play for a guided tour."},
    {"focus": ["risk-panel", "risk-1"], "links": [],
     "title": "1. A storm cuts the power",
     "text": "A storm or a fault cuts mains electricity to a whole area. Masts of different operators often hang on the same power lines, so many lose power together."},
    {"focus": ["risk-panel", "risk-1", "chev-1", "risk-2"], "links": [],
     "title": "2. Masts switch to batteries",
     "text": "The phone masts keep working on backup batteries, so at first nobody notices that anything is wrong."},
    {"focus": ["risk-panel", "risk-2", "chev-2", "risk-3"], "links": [],
     "title": "3. The batteries run out",
     "text": "Most batteries are small: about 80% of UK mast sites hold less than one hour. When a battery runs out, its mast goes silent."},
    {"focus": ["risk-panel", "risk-3", "chev-3", "risk-4"], "links": [],
     "title": "4. Nobody nearby can call 999",
     "text": "When every mast within reach is silent, a phone cannot connect to any network, and nobody in that area can call for help."},
    {"focus": ["down-1", "p1-panel", "p1-data", "p1-model", "p1-ear"], "links": ["risk-1>p1-model", "risk-4>p1-ear"],
     "title": "5. WP1 measures the risk",
     "text": "BEACON first builds a digital twin that combines power-cut records, weather and mast data to predict where the power will fail and for how long. It then counts how many people could lose 999, hour by hour: a number called Emergency-Access-at-Risk, or EaR."},
    {"focus": ["arrow-1", "down-2", "mid-panel", "wp2-panel", "wp2-rl", "wp2-assure"], "links": ["risk-3>wp2-rl"],
     "title": "6. WP2 makes each battery last longer",
     "text": "An AI controller switches off the parts of a mast that are not needed in an emergency, so its battery lasts longer. A safety layer makes sure coverage never drops below an agreed minimum."},
    {"focus": ["mid-panel", "wp3-panel", "wp3-energy", "wp3-admm"], "links": ["risk-2>wp3-energy", "risk-4>wp3-admm"],
     "title": "7. WP3 puts backup where it matters most",
     "text": "Operators plan together where to add batteries, fuel cells or hydrogen, so that every area keeps at least one working mast, without showing each other their confidential site data. WP2 and WP3 run at the same time, with equal weight."},
    {"focus": ["arrow-2", "down-3", "p3-panel", "p3-replay", "p3-5g", "p3-toolkit"], "links": ["wp2-rl>p3-5g", "wp3-admm>p3-toolkit"],
     "title": "8. WP4 tests everything for real",
     "text": "The whole system is replayed on records of real storms and tested on a 5G testbed with real battery hardware. The results are released as an open toolkit, with guidance for Ofcom, operators and power companies."},
    {"focus": ["impact-panel", "impact-guarantee", "impact-dno"], "links": ["p3-5g>impact-guarantee", "p1-model>impact-dno"],
     "title": "9. The result",
     "text": "A certified promise that 999 keeps working for at least T hours with high probability, and maps that tell power companies which masts to restore first."},
    {"focus": ["all"], "links": ["risk-1>p1-model", "risk-3>wp2-rl", "risk-2>wp3-energy", "risk-4>p1-ear"],
     "title": "How it all connects",
     "text": "Each problem in the top row has an answer below it: power cuts are predicted (WP1), short battery life is stretched (WP2), backup is placed where it matters most (WP3), and everything is proven on real data (WP4)."},
]
