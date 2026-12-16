"""BEACON website: Flask application factory."""
from __future__ import annotations

from flask import Flask, render_template, url_for
from markupsafe import Markup, escape

from config import CONFIGS, INSTANCE_DIR
from .content import PROJECT, reference_by_id
from .services.security import csrf_token, security_headers
from .services.storage import InterestStore

NAVIGATION = [
    ("pages.home", "Home"),
    ("pages.real_data", "Real data"),
    ("pages.research", "Research"),
    ("pages.work_programme", "Work programme"),
    ("pages.ear_lab", "EaR Lab"),
    ("pages.visuals", "Live visuals"),
    ("pages.team", "Team"),
    ("pages.partners", "Work with us"),
]
FOOTER_NAVIGATION = NAVIGATION + [("pages.landscape", "Funding landscape"), ("pages.references", "References")]


def create_app(config_name: str = "default") -> Flask:
    app = Flask(__name__, instance_path=str(INSTANCE_DIR), instance_relative_config=False)
    app.config.from_object(CONFIGS.get(config_name, CONFIGS["default"]))

    store = InterestStore(app.config["DATABASE_PATH"])
    store.init()
    app.extensions["interest_store"] = store

    from .routes.api import bp as api_bp
    from .routes.pages import bp as pages_bp
    from .routes.partners import bp as partners_bp

    app.register_blueprint(pages_bp)
    app.register_blueprint(api_bp, url_prefix="/api")
    app.register_blueprint(partners_bp, url_prefix="/partners")

    @app.template_global()
    def cite(*ref_ids: int) -> Markup:
        """Inline numbered citation linking to the references page."""
        links = []
        for ref_id in ref_ids:
            ref = reference_by_id(int(ref_id))
            title = escape(ref["text"]) if ref else ""
            href = url_for("pages.references") + f"#ref-{int(ref_id)}"
            links.append(f'<a href="{href}" title="{title}">{int(ref_id)}</a>')
        return Markup('<sup class="cite">[' + ", ".join(links) + "]</sup>")

    from flask import g, request
    from .i18n import LANGUAGES, pick, translate_html

    @app.before_request
    def choose_language():
        g.lang = pick(request.args.get("lang") or request.cookies.get("beacon_lang"))

    @app.after_request
    def apply_language(response):
        lang = getattr(g, "lang", "en")
        if "lang" in request.args:
            response.set_cookie("beacon_lang", lang, max_age=365 * 24 * 3600, samesite="Lax")
        if lang != "en" and response.mimetype == "text/html" and not response.direct_passthrough:
            response.set_data(translate_html(response.get_data(as_text=True), lang))
        return response

    def lang_url(code: str) -> str:
        if app.config["SITE_MODE"] == "static":      # rewritten by build_static.py
            return f"/__lang__/{code}{request.path}"
        return f"{request.path}?lang={code}"

    @app.context_processor
    def site_globals() -> dict:
        return {
            "languages": LANGUAGES,
            "current_lang": getattr(g, "lang", "en"),
            "lang_url": lang_url,
            "project": PROJECT,
            "navigation": NAVIGATION,
            "footer_navigation": FOOTER_NAVIGATION,
            "site_mode": app.config["SITE_MODE"],
            "contact_email": app.config["CONTACT_EMAIL"],
            "csrf_token": csrf_token if app.config["SITE_MODE"] == "server" else (lambda: ""),
        }

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("error.html", code=404, page_id="error",
                               message="This page does not exist. Use the menu to find what you need."), 404

    @app.errorhandler(413)
    def too_large(_error):
        return render_template("error.html", code=413, page_id="error",
                               message="That form was too large to process. Shorten the longer answers and try again."), 413

    @app.errorhandler(500)
    def server_error(_error):
        return render_template("error.html", code=500, page_id="error",
                               message="Something went wrong on our side. Reload the page; if it happens again, contact the team."), 500

    app.after_request(security_headers)
    return app
