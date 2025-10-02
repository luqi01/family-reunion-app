from flask import Flask, render_template, request, redirect, url_for, send_file
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import io, csv
import os

app = Flask(__name__)

DATABASE_URL = os.environ.get('DATABASE_URL') or 'sqlite:///family.db'
app.config['SQLALCHEMY_DATABASE_URI'] = DATABASE_URL
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class Attendee(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(100))
    last_name = db.Column(db.String(100))
    email = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        first = request.form.get('first_name')
        last = request.form.get('last_name')
        email = request.form.get('email')
        phone = request.form.get('phone')

        if not first:
            return render_template('register.html', error='First name is required')

        attendee = Attendee(first_name=first, last_name=last, email=email, phone=phone)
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
    cw.writerow(['id','first_name','last_name','email','phone','created_at'])
    for a in attendees:
        cw.writerow([a.id, a.first_name, a.last_name, a.email, a.phone, a.created_at.isoformat()])
    output = io.BytesIO()
    output.write(si.getvalue().encode('utf-8'))
    output.seek(0)
    return send_file(output, mimetype='text/csv', as_attachment=True, download_name='attendees.csv')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(host='0.0.0.0', port=5000, debug=True)

