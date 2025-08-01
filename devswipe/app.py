from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
import requests
import os
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config['SECRET_KEY'] = 'devswipe-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///devswipe.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Database Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    liked_repos = db.relationship('LikedRepo', backref='user', lazy=True)

class LikedRepo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    repo_id = db.Column(db.Integer, nullable=False)
    repo_name = db.Column(db.String(200), nullable=False)
    repo_url = db.Column(db.String(500), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

# Routes
@app.route('/')
def home():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id
            return redirect(url_for('home'))
        flash('Invalid credentials')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = generate_password_hash(request.form['password'])
        new_user = User(username=username, password=password)
        db.session.add(new_user)
        db.session.commit()
        flash('Account created! Please login.')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/swipe')
def swipe():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    # Fetch random GitHub repo (Python projects)
    response = requests.get('https://api.github.com/search/repositories?q=language:python&sort=stars&per_page=100')
    repo = response.json()['items'][0]  # First result (improve later)
    
    return render_template('swipe.html', repo=repo)

@app.route('/like', methods=['POST'])
def like_repo():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    repo_id = request.form['repo_id']
    repo_name = request.form['repo_name']
    repo_url = request.form['repo_url']
    
    new_like = LikedRepo(
        repo_id=repo_id,
        repo_name=repo_name,
        repo_url=repo_url,
        user_id=session['user_id']
    )
    db.session.add(new_like)
    db.session.commit()
    
    return redirect(url_for('swipe'))

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    return redirect(url_for('login'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()  # Create tables
    app.run(debug=True)