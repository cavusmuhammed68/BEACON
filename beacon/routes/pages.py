"""HTML pages."""
from __future__ import annotations

import json

from flask import Blueprint, current_app, render_template
from markupsafe import Markup

from ..content import (BEACON_POINT, CASCADE, COLLABORATION, CONTRIBUTIONS, DATA_STATEMENT, ENGAGEMENT,
                       EVIDENCE, EXPERTISE_MATRIX, INSTITUTIONS, INVESTIGATORS, JOINT_OUTPUTS, LANDSCAPE,
                       LETTER_CHECKLIST, OBJECTIVES, POSITIONING, REFERENCES, RISKS, SECTORS, STATS,
                       STORY, STRATEGIC_FIT, TRACK_RECORD, VISUALS, WHY_NOW, WORK_PACKAGES, HYPOTHESES, DATA_TIERS,
                       RESOURCES, IMPACT_PLAN, RELATIONSHIP)
from ..content.references import reference_link
from ..models import gantt_svg, precompute_presets
from ..models.ear import EaRParams, STRATEGIES
from ..models.landscape import landscape_svg
from ..services.historic_outages import HISTORIC_SOURCES, analyse_folder
from ..services.letters import SECTOR_LABELS, template_spec
from ..services.live_outages import SOURCES as LIVE_SOURCES, get_live

bp = Blueprint("pages", __name__)

LEADS = {inv["key"]: inv["short"] for inv in INVESTIGATORS}
LEADS["all"] = "All investigators"


def _architecture_svg() -> Markup:
    """The vector architecture figure, inlined so the walkthrough can animate its parts."""
    with open(f"{current_app.static_folder}/img/beacon-architecture.svg", encoding="utf-8") as handle:
        return Markup(handle.read())


def _json_script(data) -> Markup:
    """JSON safe to embed inside <script type="application/json">."""
    return Markup(json.dumps(data, separators=(",", ":")).replace("</", "<\\/"))


@bp.route("/")
def home():
    return render_template("index.html", page_id="home", cascade=CASCADE, evidence=EVIDENCE,
                           why_now=WHY_NOW, contributions=CONTRIBUTIONS, investigators=INVESTIGATORS,
                           institutions=INSTITUTIONS, joint=JOINT_OUTPUTS[0], sectors=SECTORS, visuals=VISUALS,
                           stats=STATS, team_awards=[p for p in LANDSCAPE if p["team"]],
                           story=STORY, architecture_svg=_architecture_svg(),
                           landscape_chart=Markup(landscape_svg(LANDSCAPE, BEACON_POINT, width=700, height=520)))


@bp.route("/walkthrough/")
def walkthrough():
    """Full-screen version of the animated architecture walkthrough, for presentations."""
    return render_template("walkthrough.html", page_id="walkthrough", story=STORY, architecture_svg=_architecture_svg())


@bp.route("/landscape/")
def landscape():
    return render_template("landscape.html", page_id="landscape", landscape=LANDSCAPE, fit=STRATEGIC_FIT,
                           chart=Markup(landscape_svg(LANDSCAPE, BEACON_POINT)))


def _preliminary_evidence() -> dict | None:
    """Customer-weighted outage durations from the DNO archives (or their summary) in data/."""
    cfg = current_app.config
    timed = [h for h in analyse_folder(cfg["DATA_DIR"], cfg.get("HISTORIC_CACHE")) if h.get("has_durations")]
    if not timed:
        return None
    total = sum(h["timed_customers"] for h in timed)
    def share(key):
        return sum(h["share_over"][key] * h["timed_customers"] for h in timed) / total
    return {"total": total, "over1": share("1"), "over6": share("6"), "over24": share("24"),
            "rows": [{"dno": h["dno"], "period": h["period"], "customers": h["timed_customers"],
                      "over1": h["share_over"]["1"], "over6": h["share_over"]["6"],
                      "median": h["median_h"], "p90": h["p90_h"]} for h in timed]}


@bp.route("/research/")
def research():
    return render_template("research.html", page_id="research", contributions=CONTRIBUTIONS,
                           objectives=OBJECTIVES, positioning=POSITIONING, cascade=CASCADE,
                           hypotheses=HYPOTHESES, evidence=_preliminary_evidence(), relationship=RELATIONSHIP)


@bp.route("/work-programme/")
def work_programme():
    svg = Markup(gantt_svg(WORK_PACKAGES, LEADS))
    return render_template("workplan.html", page_id="workplan", work_packages=WORK_PACKAGES,
                           gantt=svg, risks=RISKS, leads=LEADS, data_statement=DATA_STATEMENT,
                           data_tiers=DATA_TIERS, resources=RESOURCES, impact_plan=IMPACT_PLAN)


@bp.route("/ear-lab/")
def ear_lab():
    presets = None
    if current_app.config["SITE_MODE"] == "static":
        presets = _json_script(precompute_presets())
    return render_template("lab.html", page_id="lab", defaults=EaRParams(), strategies=STRATEGIES,
                           presets_json=presets)


@bp.route("/real-data/")
def real_data():
    cfg = current_app.config
    live = get_live(use_network=cfg.get("LIVE_DATA", False))
    historic = analyse_folder(cfg["DATA_DIR"], cfg.get("HISTORIC_CACHE"))
    outline = (current_app.static_folder and
               open(f"{current_app.static_folder}/data/uk_outline.json", encoding="utf-8").read())
    return render_template("real_data.html", page_id="real-data", live=live, live_json=_json_script(live),
                           outline_json=Markup(outline.replace("</", "<\\/")), historic=historic,
                           historic_json=_json_script(historic), historic_sources=HISTORIC_SOURCES,
                           live_sources=LIVE_SOURCES)


@bp.route("/visualisations/")
def visuals():
    return render_template("visuals.html", page_id="visuals", visuals={v["id"]: v for v in VISUALS},
                           order=[v["id"] for v in VISUALS])


@bp.route("/team/")
def team():
    return render_template("team.html", page_id="team", investigators=INVESTIGATORS,
                           institutions=INSTITUTIONS, matrix=EXPERTISE_MATRIX, track_record=TRACK_RECORD,
                           joint=JOINT_OUTPUTS, collaboration=COLLABORATION, work_packages=WORK_PACKAGES)


@bp.route("/work-with-us/")
def partners():
    spec = _json_script(template_spec()) if current_app.config["SITE_MODE"] == "static" else None
    return render_template("partners.html", page_id="partners", sectors=SECTORS, engagement=ENGAGEMENT,
                           checklist=LETTER_CHECKLIST, sector_labels=SECTOR_LABELS, letter_spec_json=spec,
                           form={}, errors={}, interest_errors={}, interest_form={})


@bp.route("/references/")
def references():
    return render_template("references.html", page_id="references", references=REFERENCES,
                           link=reference_link)
