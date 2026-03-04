from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///ticketing.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ── MODELS ──
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    fullname = db.Column(db.String(120), nullable=False)
    contact = db.Column(db.String(20))
    birthdate = db.Column(db.String(20))
    password = db.Column(db.String(200), nullable=False)

# ── LOGIN REQUIRED DECORATOR ──
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login', next=request.url))
        return f(*args, **kwargs)
    return decorated

# ── ROUTES ──
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        data = request.get_json()
        user = User.query.filter_by(username=data.get('username')).first()
        if user and check_password_hash(user.password, data.get('password', '')):
            session['user_id'] = user.id
            session['username'] = user.username
            next_url = session.pop('next_url', None)
            return jsonify({'success': True, 'redirect': next_url or url_for('booking')})
        return jsonify({'success': False, 'message': 'Invalid username or password.'})
    # Save where to redirect after login
    if request.args.get('next'):
        session['next_url'] = request.args.get('next')
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        data = request.get_json()
        if User.query.filter_by(email=data.get('email')).first():
            return jsonify({'success': False, 'message': 'Email already registered.'})
        if User.query.filter_by(username=data.get('email')).first():
            return jsonify({'success': False, 'message': 'Username already taken.'})
        new_user = User(
            username=data.get('email'),  # use email as username
            email=data.get('email'),
            fullname=data.get('fullname'),
            contact=data.get('contact'),
            birthdate=data.get('birthdate'),
            password=generate_password_hash(data.get('password'))
        )
        db.session.add(new_user)
        db.session.commit()
        session['user_id'] = new_user.id
        session['username'] = new_user.username
        return jsonify({'success': True, 'redirect': url_for('booking')})
    return render_template('signup.html')

@app.route('/booking')
@login_required
def booking():
    return render_template('book.html')

@app.route('/schedule')
def schedule():
    return render_template('schedule.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

# ── INIT DB & RUN ──
with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000, debug=True)