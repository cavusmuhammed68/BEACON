"""Recent UKRI and EPSRC awards around BEACON, and the policy context they sit in.

Every entry is taken from a public announcement (see the "ref" number in references.py).
Positions on the landscape chart are the BEACON team's reading of each project's published
focus: horizontal from energy systems to telecom networks, vertical from normal operation to
resilience in outages and hazards. They are labelled as such on the site.
"""
from __future__ import annotations

LANDSCAPE = [
    {
        "key": "cheddar4", "name": "CHEDDAR4", "theme": "telecom",
        "funder": "EPSRC", "value": "£17.67m within a £22m programme", "value_m": 17.67,
        "lead": "Imperial College London; Durham work led by Prof Hongjian Sun", "dates": "2026 to 2030",
        "focus": "Sustainable, AI-native 6G networks: energy and carbon baselines, joint sensing and computing.",
        "link": "Adds what happens to the same networks when the grid fails, and to 999 access in particular.",
        "team": True, "ref": 16, "x": 0.86, "y": 0.30,
    },
    {
        "key": "hasc", "name": "HASC Phase 2", "theme": "telecom",
        "funder": "EPSRC", "value": "£17.5m", "value_m": 17.5,
        "lead": "University of Oxford", "dates": "2026 to 2030",
        "focus": "All-spectrum connectivity: spectrum science, hollow-core fibre and physical-layer technologies.",
        "link": "Plans the power that physical-layer advances still need at the mast in an emergency.",
        "team": False, "ref": 17, "x": 0.94, "y": 0.16,
    },
    {
        "key": "titan", "name": "TITAN", "theme": "telecom",
        "funder": "UKRI Technology Missions Fund", "value": "£4.3m uplift (2025)", "value_m": 4.3,
        "lead": "University of Cambridge", "dates": "2023 to 2030",
        "focus": "Seamless, intelligent and resilient network-of-networks technologies.",
        "link": "Gives network-of-networks resilience a power-outage test through the emergency-access metric.",
        "team": False, "ref": 22, "x": 0.80, "y": 0.47,
    },
    {
        "key": "joiner", "name": "JOINER", "theme": "telecom",
        "funder": "UKRI Technology Missions Fund", "value": "£3.6m uplift (2025)", "value_m": 3.6,
        "lead": "University of Bristol", "dates": "2023 to 2030",
        "focus": "National experimentation platform for 6G and future networks.",
        "link": "Could take the WP4 controller and co-planning trials beyond a single testbed.",
        "team": False, "ref": 22, "x": 0.72, "y": 0.20,
    },
    {
        "key": "satguard", "name": "SAT-Guard", "theme": "energy",
        "funder": "UKRI cross-council responsive mode", "value": "about £1m (MR/Z50578X/1)", "value_m": 1.0,
        "lead": "Durham University (Prof Hongjian Sun) with Northumbria (Prof Jing Jiang)", "dates": "2025 to 2027",
        "focus": "Satellite-aided digital twins to protect energy services from climate hazards; one of 36 projects funded from 900 applications.",
        "link": "Builds the WP1 outage-risk twin directly on SAT-Guard's hazard-aware grid twins.",
        "team": True, "ref": 23, "x": 0.28, "y": 0.74,
    },
    {
        "key": "vppward", "name": "VPP-WARD", "theme": "energy",
        "funder": "EPSRC", "value": "£1.84m (EP/Y005376/1)", "value_m": 1.84,
        "lead": "Durham University with Northumbria", "dates": "2023 to 2026",
        "focus": "Physics-informed AI for virtual power plants that keep distributed energy resilient to hazards.",
        "link": "Uses VPP-WARD's energy-side models and DNO relationships in WP1 and WP3.",
        "team": True, "ref": 20, "x": 0.16, "y": 0.58,
    },
    {
        "key": "nird", "name": "NIRD", "theme": "cross",
        "funder": "UKRI via DAFNI", "value": "part of £1.4m for eight projects", "value_m": None,
        "lead": "University of Oxford", "dates": "2023 onwards",
        "focus": "National stress tests of interdependent electricity, transport, water and telecom networks under floods and storms.",
        "link": "Moves from national cascades between sectors to backup decisions at each mast, judged by 999 access.",
        "team": False, "ref": 21, "x": 0.50, "y": 0.86,
    },
    {
        "key": "dres", "name": "D-RES", "theme": "energy",
        "funder": "UKRI via DAFNI", "value": "DAFNI sandpit award (2024)", "value_m": None,
        "lead": "University of Edinburgh with University of Bristol", "dates": "2024 onwards",
        "focus": "Electric vehicles as distributed grid resilience during storms, with a digital twin of part of the GB network.",
        "link": "Applies the same resilience thinking to the telecom sites people rely on to call for help.",
        "team": False, "ref": 21, "x": 0.12, "y": 0.86,
    },
]

BEACON_POINT = {"name": "BEACON", "x": 0.68, "y": 0.90}

STRATEGIC_FIT = [
    {"title": "Ofcom has set expectations, not hours",
     "text": "Ofcom's resilience guidance, updated in June 2026, clarifies what mobile operators should do about backup power at masts without fixing a number of hours, and Ofcom has studied power resilience where operators' coverage overlaps.",
     "refs": [3]},
    {"title": "Industry is moving towards shared backup",
     "text": "Tower company Cellnex has argued that shared, multi-tenant backup power is the most cost-efficient way to raise mobile resilience, and Vodafone has started extending backup at around 10,000 key sites across Europe and Africa.",
     "refs": [14, 15]},
    {"title": "The national telecoms programme is focused on 6G",
     "text": "The UK's Future Connectivity Hubs received a further £80 million to advance connectivity research. Their published themes centre on spectrum, network-of-networks and AI-native 6G, which leaves emergency access during long power cuts open.",
     "refs": [18, 17, 16]},
    {"title": "Landlines will depend on power too",
     "text": "The copper telephone network closes in January 2027, and digital landlines need mains power or a battery, so mobile networks carry more of the burden in power cuts.",
     "refs": [2]},
]

STATS = [
    {"value": "About 20%", "label": "of UK mast sites hold at least one hour of battery backup", "refs": [1]},
    {"value": "£0.9bn to £1.8bn", "label": "estimated cost of one hour of backup at every UK site", "refs": [1]},
    {"value": "5 days", "label": "of power loss Ofcom now expects core network sites to survive; masts have no fixed figure", "refs": [3]},
    {"value": "31 Jan 2027", "label": "copper landlines close, so mobile carries more of every power cut", "refs": [2]},
]
