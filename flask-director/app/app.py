import os
from dotenv import load_dotenv
from datetime import datetime, timedelta
from flask import Flask, abort, redirect, render_template, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import FlaskForm
from sqlalchemy.exc import IntegrityError
from wtforms import StringField, SubmitField, SelectField
from wtforms.validators import InputRequired, Length, Regexp, URL

# Load the environment variables from .env
# Retrieve the SECRET_KEY
# Raise an error if SECRET_KEY not found
load_dotenv()
SECRET_KEY = os.getenv("SECRET_KEY")
if not SECRET_KEY:
    raise RuntimeError("SECRET_KEY not set")

# Retrieve the full path from where the file is
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# Store database in the data directory at the project root
DATABASE_PATH = os.environ.get("DATABASE_PATH", os.path.join(os.path.dirname(BASE_DIR), "data", "database.db"))

# Create a new Flask application and set the Flask configurations
app = Flask(__name__)
app.config.update(
    SECRET_KEY=SECRET_KEY,
    SQLALCHEMY_DATABASE_URI=f"sqlite:///{DATABASE_PATH}",
    SQLALCHEMY_TRACK_MODIFICATIONS=False,
)

# Initialise SQLAlchemy as DB for Flask
db = SQLAlchemy(app)

# Define constant variables
MAX_ALIAS_LENGTH = 50
MIN_ALIAS_LENGTH = 1
MAX_URL_LENGTH = 2048
MIN_URL_LENGTH = 1
EXPIRY_OPTIONS = {
    "never": None,
    "1": timedelta(seconds=30),
    "7": timedelta(days=7),
    "30": timedelta(days=30),
}


class LinkModel(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    destination_url = db.Column(db.String(MAX_URL_LENGTH), nullable=False)
    alias = db.Column(db.String(MAX_ALIAS_LENGTH), unique=True, index=True, nullable=False)
    expiry = db.Column(db.DateTime)


class CreateLinkForm(FlaskForm):
    destination_url = StringField(
        "URL",
        validators=[
            InputRequired(),
            Length(min=MIN_URL_LENGTH, max=MAX_URL_LENGTH),
            URL(),
        ],
        filters=[lambda value: value.strip() if value else value],
        render_kw={
            "placeholder": "Full URL",
            "maxlength": MAX_URL_LENGTH,
        },
    )
    alias = StringField(
        "URL Alias",
        validators=[
            InputRequired(),
            Length(min=MIN_ALIAS_LENGTH, max=MAX_ALIAS_LENGTH),
            Regexp(
                r"^[A-Za-z0-9_-]+$",
                message=(
                    "URL alias may only contain letters, numbers, "
                    "underscores, and dashes."
                ),
            ),
        ],
        filters=[lambda value: value.strip() if value else value],
        render_kw={
            "placeholder": "Link Alias",
            "maxlength": MAX_ALIAS_LENGTH,
        },
    )
    expiry = SelectField(
        "Expiry",
        choices=[
            ("never", "Expires: Never"),
            ("1", "Expires in: 1 day"),
            ("7", "Expires in: 7 days"),
            ("30", "Expires in: 30 days"),
        ],
        default="never",
        validators=[InputRequired()]
    )
    submit = SubmitField("Create Link")


class VisitLinkForm(FlaskForm):
    alias = StringField(
        "URL Alias",
        validators=[
            InputRequired(),
            Length(min=MIN_ALIAS_LENGTH, max=MAX_ALIAS_LENGTH),
            Regexp(
                r"^[A-Za-z0-9_-]+$",
                message=(
                    "URL alias may only contain letters, numbers, "
                    "underscores, and dashes."
                ),
            ),
        ],
        filters=[lambda value: value.strip() if value else value],
        render_kw={
            "placeholder": "Link Alias",
            "maxlength": MAX_ALIAS_LENGTH,
        },
    )
    submit = SubmitField("Visit Link")


def build_full_visit_url(alias):
    return f"https://director.dylanmoore.uk/visit/{alias}"


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/create", methods=["GET", "POST"])
def create():
    create_link_form = CreateLinkForm()

    if create_link_form.validate_on_submit():

        expiry_duration = EXPIRY_OPTIONS[create_link_form.expiry.data]
        expiry_date = (datetime.now() + expiry_duration if expiry_duration is not None else None)

        new_link = LinkModel(
            destination_url=create_link_form.destination_url.data,
            alias=create_link_form.alias.data,
            expiry=expiry_date
        )
        db.session.add(new_link)

        try:
            db.session.commit()
            full_visit_url = build_full_visit_url(new_link.alias)

            return render_template(
                "create.html",
                form=create_link_form,
                submitted=True,
                full_visit_url=full_visit_url,
            )

        except IntegrityError:
            db.session.rollback()
            create_link_form.alias.errors.append("Alias already exists")

    return render_template("create.html", form=create_link_form)


@app.route("/visit", methods=["GET", "POST"])
def visit():
    visit_link_form = VisitLinkForm()

    if visit_link_form.validate_on_submit():
        link_alias = visit_link_form.alias.data
        return redirect(url_for("visit_url", link_alias=link_alias))

    return render_template("visit.html", form=visit_link_form)


@app.route("/visit/<link_alias>")
def visit_url(link_alias):
    link = LinkModel.query.filter_by(alias=link_alias).first()

    if link is None:
        abort(404)

    if link.expiry is not None and link.expiry <= datetime.now():
        return abort(410) # HTTP status code for gone

    return redirect(link.destination_url, code=302)


@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404


with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=True)