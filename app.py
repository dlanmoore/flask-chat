import os
from dotenv import load_dotenv
from flask import Flask, render_template, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

load_dotenv() # Loads variables from inside .env

app = Flask(__name__)
db = SQLAlchemy(app) # Create the DB instance
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db' # Connect app.py to database.db
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY') # Load the secret key into config

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/login')
def login():
    return render_template('login.html')

@app.route('/register')
def register():
    return render_template('register.html')

if __name__ == '__main__':
    app.run(debug=True)