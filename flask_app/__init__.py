import os

from flask import Flask
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
migrate = Migrate()


def create_app(config_overrides=None):
    app = Flask(__name__)
    app.config.from_mapping(
        SQLALCHEMY_DATABASE_URI=os.getenv(
            'DATABASE_URL', 'sqlite:///db.sqlite3'
        ),
        ELASTICSEARCH_URL=os.getenv(
            'ELASTICSEARCH_URL', 'http://localhost:9200'
        ),
        ELASTICSEARCH_INDEX=os.getenv(
            'ELASTICSEARCH_INDEX', 'documents'
        ),
        TESTING=False,
    )
    if config_overrides:
        app.config.update(config_overrides)

    app.json.ensure_ascii = False

    db.init_app(app)
    migrate.init_app(app, db)

    from .api_views import api_bp
    from .cli_commands import register_commands
    from . import models  # noqa: F401

    app.register_blueprint(api_bp)
    register_commands(app)

    return app


app = create_app()
