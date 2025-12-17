from flask import Flask, flash, redirect, render_template, get_flashed_messages, url_for, request
from datetime import datetime, timezone
import random
from flask_sqlalchemy import SQLAlchemy
from flask_admin import Admin
from flask_admin.contrib.sqla import ModelView

app = Flask(__name__)

app.secret_key ='top-secret'

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///guestlist.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

admin = Admin(app, name='frmstr')

class Profile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    hungry = db.Column(db.Boolean, nullable=False)
    order = db.Column(db.String(200))
    kind = db.Column(db.String(50), nullable=False)
    amo = db.Column(db.String(100))
    yum = db.Column(db.Boolean)
    bake = db.Column(db.String(100))
    food = db.Column(db.String(100))
    num = db.Column(db.String)
    created_at = db.Column(db.DateTime, default=datetime.now(timezone.utc))

class Feedback(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    rating = db.Column(db.Integer, nullable=False)
    comment = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.now(timezone.utc))

admin.add_view(ModelView(Profile, db.session))
admin.add_view(ModelView(Feedback, db.session))


with app.app_context():
    db.create_all()

@app.route('/JohnCostco')
def index():
    return redirect(url_for('home'))


@app.route('/')
def home():
    now = datetime.now()
    current_year = now.year
    current_day = now.day
    current_now = now
    current_month = now.strftime("%B")
    return render_template("index.html", now=current_now, year=current_year, month=current_month, day=current_day)


@app.route('/something')
# def something():
#     ranks = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']
#     suits = ['Hearts', 'Clubs', 'Diamonds', 'Spades']
#     randomRank = random.choice(ranks)
#     randomSuit = random.choice(suits)
#     return render_template("something.html", rank=randomRank, suit=randomSuit)
def something():
    images = [
        'static/puppies/pexels-photo-59523.jpeg',
        'static/puppies/pexels-photo-840326.jpeg',
        'static/puppies/pexels-photo-1108099.jpeg',               #Does not like backslash next to the lettter P
        'static/puppies/pexels-photo-1458925.jpeg',
        'static/puppies/pexels-photo-7324407.jpeg'
    ]
    return render_template("something.html",  images=images)

@app.route('/robert', methods=['GET', 'POST'])
def robert():
    if request.method == 'POST':
        hungry = request.form.get('hungry', 'no') == 'yes'
        order = request.form.get('order', '').strip()
        kind = request.form.get('kind', '').strip()
        amo = request.form.get('amo', '').strip()

        if not order or not kind or not amo:
            error = "Please fill in all required fields"
            return render_template('robert.html', error=error)
        
        try: 
            new_profile = Profile(
                hungry=hungry,
                order=order,
                kind=kind,
                amo=amo,
                yum=None,
                bake=None,
                food=None,
                num=None
            )   
            db.session.add(new_profile)
            db.session.commit()

        except Exception as e:
            db.session.rollback()
            error = "An error occured while saving your profile, Please try again."
            return render_template('robert.html', error=error)
        
        return render_template(
            'Success1.html',
            hungry=hungry,
            order=order,
            kind=kind,
            amo=amo
        )  
    return render_template('robert.html')


@app.route('/jonathan', methods=['GET', 'POST'])
def jonathan():
   if request.method == 'POST':
        yum = request.form.get('yum', 'no') == 'yes'
        bake = request.form.get('bake', '').strip()
        food = request.form.get('food', '').strip()
        num = request.form.get('num', '').strip()


        if not bake or not food or not num:
            error = "Please fill in all required fields"
            return render_template('jonathan.html', error=error)
   

        try: 
            new_profile = Profile(
                hungry=False,
                order='',
                kind='',
                amo='',
                yum=yum,
                bake=bake,
                food=food,
                num=num
            )
            db.session.add(new_profile)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            error = "An error occured while saving your profile. Please try again."
            return render_template('jonathan.html', error=error)
        
        return render_template(
            'successJ.html',
            yum=yum,
            bake=bake,
            food=food,
            num=num
        )
        
   return render_template('jonathan.html')





@app.route('/button_pressed')
def button_pressed():
    flash('Can not believe you pressed that button!')
    return redirect('/')

@app.route('/admin/profiles')
def admin_profiles():
    profiles = Profile.query.all()
    return render_template('Admin_profiles.html', profiles=profiles)

@app.route('/admin/feedback')
def admin_feedback():
    feedbacks =Feedback.query.all()
    return render_template('rAdmin_feedback.html', feedbacks=feedbacks)

@app.route('/feedbackFormr', methods=['GET', 'POST'])
def feedbackr():
    method = request.form.get('requestMethod', '')

    if request.method == 'DELETE' or method == 'DELETE':
        id = request.form.get('feedbackId')
        try:

            feedback = db.session.query(Feedback).filter(
                Feedback.id == id).first()
            db.session.delete(feedback)
            db.session.commit()

        except Exception as e:
            db.session.rollback()
            error = "An error occurred while deleting the record. Please try again."
            return redirect(url_for('admin_feedback'))
        return redirect(url_for('admin_feedback'))
    elif request.method == 'POST':
        rating = request.form.get('rating', '').strip()
        comment_text = request.form.get('feedbackr', '').strip()
        if not rating:
            error = "Please provide a rating"
            return render_template('feedbackFormr.html', error=error)

        try:
            new_feedback = Feedback(
                rating=int(rating),
                comment=comment_text
            )
            db.session.add(new_feedback)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            error = "An error occurred while saving your feedback. Please try again."
            return render_template('feedbackFormr.html', error=error)

        return render_template(
            'feedbackSuccessr.html',
            rating=rating,
            comment=comment_text
        )

    return render_template('feedbackFormr.html')

        


    

   

if __name__ == '__main__':
    app.run(debug=True)