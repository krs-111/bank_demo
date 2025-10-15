from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from pathlib import Path


db = SQLAlchemy()


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY="dev",
        SQLALCHEMY_DATABASE_URI="sqlite:///{}/bank.db".format(
            Path(app.instance_path) / "bank.db"
        ),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
    )

    if test_config:
        app.config.update(test_config)

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)

    db.init_app(app)

    from .routes import bp as bank_bp

    app.register_blueprint(bank_bp)

    with app.app_context():
        db.create_all()

    return app
