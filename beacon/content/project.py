"""Programme content: research question, contributions, work packages, risks.

Text mirrors the two-page BEACON outline. Month numbers refer to a 36-month
programme. Colours are the work-package colours used across the site and in
the architecture figure.
"""
from __future__ import annotations

PROJECT = {
    "acronym": "BEACON",
    "title": "Backup-Energy-Aware Coverage for Outage-resilient Networks",
    "strapline": "AI digital twins and multi-operator planning to keep UK 999 access alive in power cuts",
    "duration_months": 36,
    "status": "Proposal in preparation for an EPSRC standard research grant",
    "budget": "To be finalised with the research offices of both universities; three PDRAs over 36 months",
    "institutions": ["Northumbria University", "Durham University"],
    "research_question": (
        "When the grid fails, how can the UK's mobile networks keep 999 access alive for the "
        "longest time at the lowest cost, by deciding where to place which backup energy, how to "
        "reconfigure the radio network in outage mode, and how competing operators should "
        "coordinate, under uncertain, correlated power-cut risk and with a quantified guarantee?"
    ),
    "guarantee": "999 access for at least T hours with probability at least 1-α",
}

# The four contributions are BEACON's own: they carry no citations by design.
CONTRIBUTIONS = [
    {
        "key": "ear",
        "title": "Emergency-Access-at-Risk (EaR)",
        "wp": "WP1",
        "text": (
            "A tail-risk measure (VaR and CVaR) of how many people could lose 999 access, hour by "
            "hour, as correlated grid outages drain mast batteries. It extends population-level "
            "resilience metrics with time-resolved backup depletion and with outage correlation taken "
            "from real DNO records."
        ),
    },
    {
        "key": "coplan",
        "title": "Multi-operator backup co-planning",
        "wp": "WP3",
        "text": (
            "Network-wide, risk-constrained planning of where to place which backup energy, from "
            "lithium-ion to fuel-cell and hydrogen hybrids, across competing operators. A "
            "privacy-preserving protocol means no operator has to reveal its site data."
        ),
    },
    {
        "key": "control",
        "title": "Certified outage-mode control",
        "wp": "WP2",
        "text": (
            "Learning-based radio reconfiguration that stretches battery life during an outage, "
            "wrapped in runtime assurance. Certified here means a statistical guarantee under stated "
            "assumptions: with probability at least 1-α the coverage floor holds, checked on storms "
            "the controller has not seen, with a rule-based fallback whenever the guarantee cannot be met."
        ),
    },
    {
        "key": "twin",
        "title": "Outage-risk digital twin",
        "wp": "WP1",
        "text": (
            "A DNO-linked twin that turns outage records, weather and mast-feeder maps into "
            "calibrated, spatially correlated outage-duration forecasts for every mast."
        ),
    },
]

OBJECTIVES = [
    ("O1", "By month 12, build the outage-risk twin and the EaR metric for one DNO licence area, calibrated on DNO and weather records and tested on storms held out from training."),
    ("O2", "By month 30, develop outage-mode radio control with a statistical coverage guarantee, demonstrated in simulation and on a 5G testbed with hardware-in-the-loop power."),
    ("O3", "By month 30, develop risk-constrained co-planning of backup across operators and energy vectors, including a privacy-preserving version benchmarked against a central plan."),
    ("O4", "By month 32, validate the plan and the controller together on a real storm replay and on the testbed."),
    ("O5", "By month 36, release an open EaR toolkit and a guidance note for Ofcom, operators and DNOs."),
]

# Testable hypotheses with success criteria; the numbers are the targets the programme sets itself.
HYPOTHESES = [
    {"code": "H1", "wp": "WP1", "title": "Correlation changes the answer",
     "text": "Treating mast power failures as independent understates the tail of lost 999 access in storms.",
     "test": "Success: EaR estimated with and without grid-derived correlation on held-out storms; calibrated intervals cover the observed loss at the stated level."},
    {"code": "H2", "wp": "WP2", "title": "Control buys hours",
     "text": "Outage-mode control keeps a site above the emergency floor for at least 50% longer than rule-based sleep on the same battery.",
     "test": "Success: measured on the testbed with hardware-in-the-loop power, with floor violations below the stated ε."},
    {"code": "H3", "wp": "WP3", "title": "Coordination beats spreading",
     "text": "For the same budget, co-planned backup reduces EaR at the 95th percentile by at least 30% compared with adding the same hours of battery uniformly at every site.",
     "test": "Success: shown for one DNO licence area across the storm ensemble from WP1."},
    {"code": "H4", "wp": "WP3", "title": "Privacy costs little",
     "text": "Privacy-preserving coordination reaches a plan within 5% of the cost of a central plan that sees all site data, at the same EaR target.",
     "test": "Success: benchmarked on the same instances as H3, reporting the privacy level used."},
]

# How data comes in: the programme can start on open data and gains precision as partners join.
DATA_TIERS = [
    {"tier": "Tier 1, in hand", "title": "Open data",
     "text": "More than 46 million customer interruptions with start and restoration times from DNO open archives, live power-cut feeds from three DNOs and Ofcom's published backup shares. Open mast locations are added in WP1. Enough to build and test the twin and EaR at regional scale."},
    {"tier": "Tier 2, from partners", "title": "Aggregated operator data under NDA",
     "text": "Backup hours and power class by area, shared in aggregated form through the privacy-preserving protocol of WP3, with Digital Catapult as a neutral broker."},
    {"tier": "Tier 3, pilot", "title": "Site-level pilot in one area",
     "text": "Site-level data for one licence area from one operator, used only inside the secure environment for validation in WP4."},
]

RESOURCES = [
    ("PDRA 1, Northumbria", "36 months", "WP1 outage-risk twin and EaR, then the storm replay in WP4."),
    ("PDRA 2, Durham", "24 months", "WP2 outage-mode control and testbed work."),
    ("PDRA 3, Northumbria", "24 months", "WP3 co-planning, privacy-preserving coordination and laboratory tests of hybrid units."),
    ("Investigators", "throughout", "Jiang (WP1 lead), Sun (WP2 lead), Allahham (WP3 lead); all three lead WP4."),
    ("Equipment and consumables", "WP2 to WP4", "Battery emulator and power metering for the testbed; consumables for hybrid-unit demonstration."),
    ("Engagement", "throughout", "Advisory board, two partner workshops, open-access publication and toolkit release."),
]

IMPACT_PLAN = [
    ("Month 3", "Advisory board formed with operator, DNO, supplier and Digital Catapult members; Ofcom invited as observer."),
    ("Month 12", "EaR tool version 1 shared with partners for their own areas."),
    ("Month 18", "Partner workshop on co-planning and the privacy protocol."),
    ("Month 30", "Controller and planning tool demonstrated on the testbed; restoration-priority maps trialled with a DNO."),
    ("Month 36", "Open toolkit released under an open licence; guidance note for Ofcom, operators and DNOs."),
]

RELATIONSHIP = (
    "BEACON is distinct from the investigators' current awards and duplicates none of them. CHEDDAR4 "
    "studies the energy and carbon footprint of future networks in normal operation; SAT-Guard and "
    "VPP-WARD protect energy services and distributed energy from hazards. BEACON asks a different "
    "question, keeping 999 reachable when the grid fails, and reuses their models, data relationships "
    "and testbeds without charging their work to this grant."
)

# A real sequence (hours into an outage), so numbered markers are meaningful here.
CASCADE = [
    {
        "marker": "Hour 0",
        "title": "Mains power fails at many masts at once",
        "text": (
            "Storms cut whole feeders. Outages are spatially correlated, so neighbouring masts of "
            "different operators often lose mains together."
        ),
        "refs": [],
        "tone": "grid",
    },
    {
        "marker": "Hour 1",
        "title": "Most masts are already on borrowed time",
        "text": "Only about 20% of UK mobile sites hold at least one hour of battery backup.",
        "refs": [1],
        "tone": "amber",
    },
    {
        "marker": "Hour 6",
        "title": "Coverage holes open",
        "text": (
            "About 5% of sites hold six hours or more. Where every operator's mast in an area has "
            "gone dark, nobody there can reach 999."
        ),
        "refs": [1],
        "tone": "signal",
    },
    {
        "marker": "31 Jan 2027",
        "title": "Landlines stop being a fallback",
        "text": (
            "The copper telephone network closes. Digital landlines need mains power or a "
            "battery, so reliance on mobile networks in a power cut keeps rising."
        ),
        "refs": [2],
        "tone": "ink",
    },
]

WORK_PACKAGES = [
    {
        "id": "WP1",
        "title": "Outage-risk twin and EaR",
        "short": "Outage-risk twin and EaR",
        "lead": "jiang",
        "start": 1,
        "end": 12,
        "color": "#2F5D9F",
        "summary": "Turns grid, weather and mast data into correlated outage forecasts and the EaR metric.",
        "tasks": [
            ("T1.1", "Correlated outage-duration model: hierarchical Bayesian survival model (alternative: spatio-temporal graph neural network) on DNO and Ofgem outage records and Met Office data."),
            ("T1.2", "Mast-feeder assignment: probabilistic mapping from open mast locations and DNO asset maps, with the mapping uncertainty carried into EaR."),
            ("T1.3", "999 reachability maps per operator from open coverage data, including emergency roaming."),
            ("T1.4", "EaR by Monte Carlo simulation with importance sampling for tail events."),
        ],
        "deliverables": [("D1.1", "EaR tool, version 1", 12)],
    },
    {
        "id": "WP2",
        "title": "Certified outage-mode AI control",
        "short": "Outage-mode AI control",
        "lead": "sun",
        "start": 7,
        "end": 30,
        "color": "#3C7A4F",
        "summary": "Stretches battery life through radio reconfiguration without losing an emergency-access floor.",
        "tasks": [
            ("T2.1", "RAN power model calibrated on an open-source 5G testbed (srsRAN or OpenAirInterface) with power metering."),
            ("T2.2", "Graph reinforcement-learning controller: layer and carrier shutdown, power and tilt, handover to neighbours and an emergency-only mode; baselines are rule-based sleep and model predictive control."),
            ("T2.3", "Runtime assurance: digital-twin what-if analysis plus a conformal-calibrated coverage floor, falling back to a rule-based emergency mode when uncertainty is high."),
            ("T2.4", "Fallback layer: capacity of satellite direct-to-device links for 999 voice and SMS."),
        ],
        "deliverables": [("D2.1", "Journal paper", 20), ("D2.2", "Controller and hardware-in-the-loop results", 30)],
    },
    {
        "id": "WP3",
        "title": "Multi-operator, multi-vector backup co-planning",
        "short": "Backup co-planning",
        "lead": "allahham",
        "start": 7,
        "end": 30,
        "color": "#3C7A4F",
        "summary": "Decides where to place which backup energy across operators, against the EaR target.",
        "tasks": [
            ("T3.1", "Backup technology models and laboratory tests: lithium-ion, fuel-cell and hydrogen hybrids, long-duration storage; cost, life and emissions."),
            ("T3.2", "Two-stage stochastic mixed-integer programme minimising cost subject to an EaR (CVaR) limit (alternative: greedy submodular selection)."),
            ("T3.3", "Privacy-preserving coordination: operators share only aggregated or obfuscated site data (ADMM with differential privacy), benchmarked against a centralised plan."),
            ("T3.4", "Restoration priority: feeder priority for critical masts and shared mobile-generator dispatch with DNO data."),
        ],
        "deliverables": [("D3.1", "Journal paper", 20), ("D3.2", "Planning tool and hybrid-unit demonstration", 30)],
    },
    {
        "id": "WP4",
        "title": "Validation and guidance",
        "short": "Validation and guidance",
        "lead": "all",
        "start": 25,
        "end": 36,
        "color": "#C2652A",
        "summary": "Tests the joint plan and controller on real storm data and a 5G testbed, then publishes the toolkit.",
        "tasks": [
            ("T4.1", "Replay a storm outage cluster (for example Storm Arwen) with DNO records."),
            ("T4.2", "Joint plan and controller test on a 5G standalone testbed with a battery emulator (power and communications co-simulation)."),
            ("T4.3", "Open EaR toolkit and guidance for Ofcom, operators and DNOs."),
        ],
        "deliverables": [("D4.1", "Validation report", 32), ("D4.2", "Toolkit and guidance", 36)],
    },
]

# (risk, likelihood, impact, mitigation)
RISKS = [
    ("Access to operator site data", "Medium", "High", "The programme starts on open data already in hand (Tier 1); operator data arrive in aggregated form under NDA (Tier 2); Digital Catapult acts as a neutral broker; a site-level pilot needs only one partner and one area (Tier 3)."),
    ("Coverage of DNO outage data", "Low", "Medium", "Archives from three DNOs are already downloaded and analysed; Ofgem statistics and weather data fill gaps, and the remaining uncertainty is reported through EaR."),
    ("Safety of the learned controller", "Medium", "High", "Runtime assurance with a rule-based fallback (T2.3); every controller is verified in simulation and on the testbed before any claim about live networks."),
    ("Security of vulnerability maps", "Medium", "High", "Site-level risk maps are never published; outputs are released only at aggregated level after review with operators, following national protective security guidance."),
    ("Overlap with existing awards", "Low", "Medium", "Distinct question and objectives from CHEDDAR4, SAT-Guard and VPP-WARD; no staff or costs are shared; reused tools are acknowledged."),
    ("Recruitment of researchers", "Medium", "Medium", "Early advertising through both universities and the national telecoms hubs; WP2 and WP3 start at month 7, which leaves time to recruit."),
    ("Regulatory change", "Low", "Low", "A modular risk target, so fixed-hours or risk-based rules plug into the same planner."),
]

DATA_STATEMENT = (
    "BEACON uses no personal data. Operator site data stay under non-disclosure agreements and are "
    "used only in aggregated or obfuscated form; the co-planning protocol is designed so that no "
    "operator sees another operator's sites. Maps that could reveal which masts are most vulnerable "
    "are treated as security-sensitive and released only in aggregated form. Code and open datasets "
    "are published under open licences, following a data management plan agreed with partners."
)

# Gap analysis. Ratings: 2 = addressed, 1 = partly addressed, 0 = not addressed.
# Based on a structured search (IEEE Xplore, arXiv, Crossref; November 2026) and the
# papers' published abstracts.
POSITIONING = {
    "columns": [
        ("grid", "Grid-outage risk"),
        ("multi", "Multiple operators"),
        ("emergency", "Emergency-access objective"),
        ("tail", "Tail-risk measure"),
        ("planning", "Backup planning"),
        ("control", "Outage-mode control"),
        ("guarantee", "Guarantee"),
    ],
    "rows": [
        {"ref": 4, "label": "Tower-level backup sharing", "scores": {"multi": 2, "planning": 2, "emergency": 1}},
        {"ref": 5, "label": "Battery allocation from outage traces", "scores": {"grid": 1, "planning": 2}},
        {"ref": 6, "label": "Backup allocation with reliability limits", "scores": {"planning": 2, "guarantee": 1}},
        {"ref": 7, "label": "Network-level power reserves", "scores": {"grid": 1, "planning": 2}},
        {"ref": 8, "label": "Rule-based disaster operation", "scores": {"emergency": 2, "control": 2}},
        {"ref": 9, "label": "RL layer management in O-RAN", "scores": {"control": 2}},
        {"ref": 10, "label": "National-roaming resilience", "scores": {"multi": 2, "emergency": 1, "grid": 1}},
        {"ref": 11, "label": "Digital twin for multi-hazard risk", "scores": {"grid": 1}},
        {"ref": 12, "label": "Safe RL for O-RAN energy", "scores": {"tail": 1, "control": 1, "guarantee": 1}},
    ],
    "beacon": {"grid": 2, "multi": 2, "emergency": 2, "tail": 2, "planning": 2, "control": 2, "guarantee": 2},
}
