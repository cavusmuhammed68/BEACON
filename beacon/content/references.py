"""Numbered references, in order of first citation on the site."""
from __future__ import annotations

REFERENCES = [
    {"id": 1, "text": "Ofcom, “Mobile RAN power resilience: technical report and CFI update,” 10 February 2025.",
     "url": "https://www.ofcom.org.uk/siteassets/resources/documents/consultations/category-1-10-weeks/272921-resilience-guidance-and-mobile-ran-power-back-up/associated-documents/mobile-ran-power-resilience-technical-report-cfi-update.pdf"},
    {"id": 2, "text": "Ofcom, “Future of landline calls.”",
     "url": "https://www.ofcom.org.uk/phones-and-broadband/landline-phones/future-of-landline-calls"},
    {"id": 3, "text": "Ofcom, “Network and service resilience guidance for communication providers,” statement, June 2026.",
     "url": "https://www.ofcom.org.uk/internet-based-services/network-security/resilience-guidance"},
    {"id": 4, "text": "M. N. H. Nguyen et al., “Fair sharing of backup power supply in multi-operator wireless cellular towers,” IEEE Trans. Wireless Commun., vol. 17, no. 3, pp. 2080-2093, 2018.",
     "doi": "10.1109/TWC.2017.2789195"},
    {"id": 5, "text": "F. Wang, X. Fan, F. Wang and J. Liu, “Backup battery analysis and allocation against power outage for cellular base stations,” IEEE Trans. Mobile Comput., vol. 18, no. 3, pp. 520-533, 2019.",
     "doi": "10.1109/TMC.2018.2842733"},
    {"id": 6, "text": "G. Tang, Y. Wang and H. Lu, “ShiftGuard: towards reliable 5G network by optimal backup power allocation,” Proc. IEEE SmartGridComm, 2020.",
     "doi": "10.1109/SmartGridComm47815.2020.9303003"},
    {"id": 7, "text": "G. P. O'Reilly and C. K. Chu, “Optimal deployment of power reserves across telecom critical infrastructures,” Bell Labs Tech. J., vol. 12, no. 4, pp. 127-141, 2008.",
     "doi": "10.1002/bltj.20271"},
    {"id": 8, "text": "R. D. Hofmann, “Smart operation of a mobile network in event of disaster,” Proc. IEEE INTELEC, 2008.",
     "doi": "10.1109/INTLEC.2008.4664066"},
    {"id": 9, "text": "S. Baş et al., “RL-assisted RAT layer management for energy-efficient disaster recovery in O-RAN,” Proc. BalkanCom, 2026.",
     "doi": "10.1109/BalkanCom71095.2026.11605000"},
    {"id": 10, "text": "L. Weedage, S. R. C. Magalhães, C. Stegehuis and S. Bayhan, “On the resilience of cellular networks: how can national roaming help?,” IEEE Trans. Netw. Service Manag., vol. 21, no. 2, pp. 1702-1714, 2024.",
     "doi": "10.1109/TNSM.2024.3352168"},
    {"id": 11, "text": "I. F. Mercimek, K. Polat and M. D. Yazar, “A digital twin framework for multi-hazard risk assessment in telecommunication infrastructure,” Proc. IEEE ICC Workshops, 2026.",
     "doi": "10.1109/ICCWorkshops63917.2026.11586601"},
    {"id": 12, "text": "L. Dong, “Lyapunov-guided safe reinforcement learning and risk-budget feasibility for energy-aware O-RAN scheduling,” IEEE Trans. Cogn. Commun. Netw., 2026.",
     "doi": "10.1109/TCCN.2026.3754550"},
    {"id": 13, "text": "M. Cavus, J. Jiang, A. Allahham and H. Sun, “A physics-informed machine learning framework for climate-aware digital twins in decentralised energy systems,” Applied Energy, vol. 416, art. 128013, 2026.",
     "doi": "10.1016/j.apenergy.2026.128013"},
    {"id": 14, "text": "Cellnex UK, response to Ofcom's consultation on its Plan of Work 2026/27, January 2026.",
     "url": "https://www.ofcom.org.uk/siteassets/resources/documents/consultations/category-1-10-weeks/consultation-plan-of-work-2026-27/responses/cellnex.pdf"},
    {"id": 15, "text": "ISPreview, “Ofcom update guidance on power backup and resilience in UK mobile networks,” 16 June 2026.",
     "url": "https://www.ispreview.co.uk/index.php/2026/06/ofcom-update-guidance-on-power-backup-and-resilience-in-uk-mobile-networks.html"},
    {"id": 16, "text": "Durham University, “Working together to develop greener, smarter communication networks” (CHEDDAR4), 11 December 2026.",
     "url": "https://www.durham.ac.uk/news-events/latest-news/2026/12/working-together-to-develop-greener-smarter-communication-networks-/"},
    {"id": 17, "text": "University of Oxford, “Oxford-led research hub awarded £17.5 million to advance the future of connectivity” (HASC), 2026.",
     "url": "https://eng.ox.ac.uk/news/oxford-led-research-hub-awarded-175-million-to-advance-the-future-of-connectivity"},
    {"id": 18, "text": "UKRI, “£80 million boost for Future Connectivity Hubs.”",
     "url": "https://www.ukri.org/news/80-million-boost-for-future-connectivity-hubs/"},
    {"id": 19, "text": "Northumbria University, “Satellites could hold the key to keeping the lights turned on” (SAT-Guard), 29 October 2024.",
     "url": "https://www.northumbria.ac.uk/about-us/news-events/news/satellites-could-hold-the-key-to-keeping-the-lights-turned-on/"},
    {"id": 20, "text": "Durham University, “Durham researchers awarded new funding to harness the power of artificial intelligence” (VPP-WARD), June 2023.",
     "url": "https://www.durham.ac.uk/news-events/latest-news/2023/06/durham-researchers-awarded-new-funding-to-harness-the-power-of-artificial-intelligence/"},
    {"id": 21, "text": "DAFNI, Newsletter, December 2024 (NIRD and D-RES projects).",
     "url": "https://www.dafni.ac.uk/news-and-events/newsletters/newsletter-december-2024/"},
    {"id": 22, "text": "UKRI, “Future communications research hubs for a connected UK,” March 2025.",
     "url": "https://ukri.org/news/future-communications-research-hubs-for-a-connected-uk"},
    {"id": 23, "text": "Northumbria University, staff profile of Professor Jing Jiang (VPP-WARD, SAT-Guard and SustainAIRA6G awards).",
     "url": "https://www.northumbria.ac.uk/about-us/our-staff/j/jing-jiang/"},
]


def reference_by_id(ref_id: int) -> dict | None:
    """Return the reference dictionary for a numeric id, or None."""
    for ref in REFERENCES:
        if ref["id"] == ref_id:
            return ref
    return None


def reference_link(ref: dict) -> str:
    """Best link for a reference: DOI resolver first, then URL."""
    if ref.get("doi"):
        return "https://doi.org/" + ref["doi"]
    return ref.get("url", "")
