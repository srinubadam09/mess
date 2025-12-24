from flask import Flask, render_template, redirect, url_for, request, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, login_required, logout_user, current_user, UserMixin
import datetime

# Initialize app
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SECRET_KEY'] = 'your_secret_key'
db = SQLAlchemy(app)

# ----------------- MODELS -----------------
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50))
    password = db.Column(db.String(50))
    role = db.Column(db.String(20))

class Attendance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.String(50))
    meal = db.Column(db.String(20))
    entry_time = db.Column(db.DateTime)
    inside_status = db.Column(db.Boolean)

class SpecialItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.String(50))
    item_name = db.Column(db.String(50))
    taken_time = db.Column(db.DateTime)

class Complaint(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.String(50))
    text = db.Column(db.Text)
    image = db.Column(db.String(200))
    status = db.Column(db.String(20), default="Submitted")

class News(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    headline = db.Column(db.String(200))
    timestamp = db.Column(db.DateTime, default=datetime.datetime.now)

# ----------------- LOGIN -----------------
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ----------------- ROUTES -----------------
@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username, password=password).first()
        if user:
            login_user(user)
            if user.role == "Student":
                return redirect(url_for('student_dashboard'))
            elif user.role == "MR":
                return redirect(url_for('mr_dashboard'))
            elif user.role == "Supervisor":
                return redirect(url_for('supervisor_dashboard'))
            elif user.role == "Committee":
                return redirect(url_for('committee_dashboard'))
        else:
            flash("Invalid credentials")
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

# ----------------- DASHBOARDS -----------------
@app.route('/student')
@login_required
def student_dashboard():
    return render_template('student_dashboard.html')

@app.route('/mr')
@login_required
def mr_dashboard():
    return render_template('mr_dashboard.html')

@app.route('/supervisor')
@login_required
def supervisor_dashboard():
    return render_template('supervisor_dashboard.html')

@app.route('/committee')
@login_required
def committee_dashboard():
    return render_template('committee_dashboard.html')

# ----------------- CHATBOT -----------------
from groq import Groq
API_KEY = ""
client = Groq(api_key=API_KEY)

@app.route('/chat', methods=['POST'])
@login_required
def chat():
    message = request.json.get('message')
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": "You are MessID AI chatbot."},
            {"role": "user", "content": message}
        ],
        temperature=0.3
    )
    answer = response.choices[0].message.content
    return jsonify({"answer": answer})

# ----------------- RUN -----------------
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
