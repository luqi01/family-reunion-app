# app.py
from flask import Flask, render_template, request, redirect, url_for, send_file
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import io
import csv
import os

app = Flask(__name__)

# Use environment variable for production DB (PostgreSQL on Render)
DATABASE_URL = os.environ.get('DATABASE_URL', 'sqlite:///family.db')
app.config['SQLALCHEMY_DATABASE_URI'] = DATABASE_URL
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Attendee model
class Attendee(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    surname = db.Column(db.String(100), nullable=False)
    grandparent = db.Column(db.String(100), nullable=False)
    gender = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(100))
    cell = db.Column(db.String(20), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        surname = request.form.get('surname')
        grandparent = request.form.get('grandparent')
        gender = request.form.get('gender')
        email = request.form.get('email')
        cell = request.form.get('cell')

        # Server-side validation
        if not name or not surname or not grandparent or not gender or not cell:
            return render_template('register.html', error='Please fill all required fields')

        attendee = Attendee(
            name=name,
            surname=surname,
            grandparent=grandparent,
            gender=gender,
            email=email,
            cell=cell
        )
        db.session.add(attendee)
        db.session.commit()
        return redirect(url_for('thanks'))
    return render_template('register.html')

@app.route('/thanks')
def thanks():
    return render_template('thanks.html')

@app.route('/members')
def members():
    attendees = Attendee.query.order_by(Attendee.created_at.desc()).all()
    return render_template('members.html', members=attendees)

@app.route('/export')
def export():
    attendees = Attendee.query.order_by(Attendee.id).all()
    si = io.StringIO()
    cw = csv.writer(si)
    cw.writerow(['ID', 'Name', 'Surname', 'Grandparent', 'Gender', 'Email', 'Cell', 'Registered At'])
    for a in attendees:
        cw.writerow([a.id, a.name, a.surname, a.grandparent, a.gender, a.email or '', a.cell, a.created_at.isoformat()])
    output = io.BytesIO()
    output.write(si.getvalue().encode('utf-8'))
    output.seek(0)
    return send_file(output, mimetype='text/csv', as_attachment=True, download_name='attendees.csv')

# Production WSGI entry
if __name__ == '__main__':
    with app.app_context():
        db.create_all()  # ensures tables exist
    app.run(debug=False)
