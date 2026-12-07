from flask import Blueprint, render_template, url_for, redirect
from flask_login import login_user, login_required, logout_user

from .extensions import db, bcrypt
from .models import User
from .forms import LoginForm, RegisterForm


auth = Blueprint('auth', __name__)


@auth.route('/')
def home():
    return render_template('home.html')


@auth.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()

    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()  # is the user in the db?
        if user:
            if bcrypt.check_password_hash(user.password, form.password.data):
                login_user(user)
                return redirect(url_for('auth.dashboard'))

    return render_template('login.html', form=form)


@auth.route('/dashboard', methods=['GET', 'POST'])
@login_required
def dashboard():
    return render_template('dashboard.html')


@auth.route('/logout', methods=['POST'])
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.home'))


@auth.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()

    if form.validate_on_submit():
        hashed_password = bcrypt.generate_password_hash(form.password.data).decode('utf-8')
        new_user = User(username=form.username.data, password=hashed_password)
        db.session.add(new_user)  # Add new user to the database
        db.session.commit()  # Refresh database
        return redirect(url_for('auth.login'))

    return render_template('register.html', form=form)
