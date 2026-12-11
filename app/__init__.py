import os
from pathlib import Path
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from config import Config


db = SQLAlchemy()
csrf = CSRFProtect()


def create_app():
    # Vercel functions cannot write to the deployed project directory.
    if os.getenv("VERCEL", "").lower() == "1":
        instance_path = "/tmp/samreddhe-instance"
        Path(instance_path).mkdir(parents=True, exist_ok=True)
        app = Flask(__name__, instance_path=instance_path, instance_relative_config=True)
    else:
        app = Flask(__name__, instance_relative_config=True)
        Path(app.instance_path).mkdir(parents=True, exist_ok=True)

    app.config.from_object(Config)
    db.init_app(app)
    csrf.init_app(app)

    from app.routes import main
    app.register_blueprint(main)

    # Create tables and seed the service list when the configured database is
    # reachable. A database connection error is intentionally not hidden: it
    # must be corrected in the host's DATABASE_URL/environment settings.
    with app.app_context():
        db.create_all()
        from app.models import Service
        if Service.query.count() == 0:
            defaults = [
                ("Astrology Consultation", "Personalised astrology guidance based on the details you choose to share.", "✦"),
                ("Numerology Consultation", "Explore the meaning and patterns associated with numbers in your life.", "№"),
                ("Residential Vastu", "Vastu consultation for existing homes and new residential spaces.", "⌂"),
                ("Commercial Vastu", "Vastu guidance for offices, shops and commercial premises.", "▦"),
                ("Industrial Vastu", "Vastu consultation for factories and industrial spaces.", "⌘"),
            ]
            for title, description, icon in defaults:
                db.session.add(Service(title=title, description=description, icon=icon, active=True))
            db.session.commit()
    return app
