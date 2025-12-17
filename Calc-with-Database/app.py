from flask import Flask, redirect, render_template, get_flashed_messages, url_for, jsonify, request
from datetime import datetime, timezone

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
    equation = db.Column(db.String(400))
    eval = db.Column(db.String(400))
    timestamp = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    like = db.Column(db.Boolean, nullable=False)
    comments = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.now(timezone.utc))

admin.add_view(ModelView(Profile, db.session))
admin.add_view(ModelView(User, db.session))

with app.app_context():
    db.create_all()



@app.route('/Professor')
def index():
    return redirect(url_for('calc'))

@app.route('/', methods=['GET', 'POST'])
def calc():
    if request.method == 'POST':
        like_value = request.form.get('like', 'no') == 'yes'
        comments = request.form.get('comments').strip()

        if like_value is None:
            error = "Please fill in all fields"
            return render_template('index.html', error=error)
        like = like_value == 'yes'

        try:
            new_user = User(like=like, comments=comments)
            db.session.add(new_user)
            db.session.commit()
        
        except Exception as e:
            db.session.rollback()
            error = "An error occured while saving your review. Please try again."
            return render_template('index.html', error=error)
    
        
        return render_template('index.html', like=like, comments=comments)
    
    
    return render_template('index.html')

@app.route('/calculate', methods=['POST', 'GET'])
def calculate():
    data = request.get_json()
    equation = data.get('equation')
    eval = data.get('eval')


    new_profile = Profile(equation=equation, eval=eval)
    db.session.add(new_profile)
    db.session.commit()

    return jsonify({'success': True, 'message': 'calculation saved!'})


@app.route('/calcresult')
def resultrec():
    profiles = Profile.query.order_by(Profile.timestamp.desc()).all()
    return render_template('calcresult.html', profiles=profiles)


#defining multipe routes for Admin_profile
@app.route('/admin/profiles')
# @app.route('/admin/profiles/AppendComments')                      //thought this would solve my issue of having multiple forms from one page 
                                                                    # being directed to the Admin_profiles
# @app.route('/admin/profiles/delete_first')
def admin_profiles():
    profiles = Profile.query.order_by(Profile.timestamp.desc()).all()
    user = User.query.order_by(User.created_at.desc()).all()
    return render_template('Admin_profiles.html', profiles=profiles, user=user)

@app.route('/admin/profiles/AppendComments')
def admin_profiles_appendcomments():
    try:
        user_to_update = User.query.filter(
            (User.comments.is_(None)) | (User.comments == '')
        ).all()

        for user in user_to_update:
            user.comments = "comments accomadations form"

        db.session.commit()

        return redirect(url_for('admin_profiles'))
    
    except Exception as e:
        db.session.rollback()
        errorMsg = f"Error updating profiles: {str(e)}"
        user = User.query.all()
        return render_template('admin_profiles.html', user=user, error=errorMsg)
    
@app.route('/admin/profiles/delete_first')
def admin_profiles_deleteFirst():
    try:
        all_profiles =Profile.query.order_by(Profile.id).all()
        if len(all_profiles) < 1:
            error = "You have no profiles to delete"
            profiles = Profile.query.all()
            return render_template('admin_profiles.html', profiles=profiles, error=error)
        first_profile = all_profiles[0]

        db.session.delete(first_profile)
        db.session.commit()

        return redirect(url_for('admin_profiles'))
    
    except Exception as e:
        db.session.rollback()
        error = f"Error deleting profile: {str(e)}"
        profiles = Profile.query.all()
        return render_template('admin_profiles.html', profiles=profiles, error=error)

@app.route('/novalidateForm', methods=['POST'])
def novalidateForm():
    data = request.get_json()
    equation = data.get('equation')
    eval = data.get('eval')

    processed_message = f"Received: equation - {equation}, eval - {eval}"

    return jsonify({'message': processed_message})
    

@app.route('/admin/profiles/edit', methods=['GET', 'POST'])
def admin_profiles_edit():
    if request.method == 'POST':
        userId=request.form.get("userId",'')
        
        if not userId:
            error = f"No user id provided"
            user = User.query.all()
            return render_template('admin_profiles.html', user=user, error=error)
        try:
            userId = int(userId)
        except ValueError:
            error =f"Invalid user id: {userId}"
            user = User.query.all()
            return render_template('admin_profiles.html', user=user, error=error)
        
        userToUpdate = User.query.filter_by(id=userId).first()

        if not userToUpdate:
            error = f"No user found with id = {userId}."
            user = User.query.all()
            return render_template('admin_profiles.html', user=user, error=error)
        
        try:
            like_value = request.form.get('like')
            userToUpdate.like = (like_value == 'yes')
            userToUpdate.comments=request.form.get(
                'comments', userToUpdate.comments)
            userToUpdate.created_at = datetime.now(timezone.utc)
            
            db.session.commit()
            
            return redirect(url_for('admin_profiles'))
        
        except Exception as e:
            db.session.rollback()
            error = f"Error writing changes to database: {str(e)}"
            user=User.query.all()
            return render_template("admin_profiles.html", user=user, error=error)
    
    userId=request.args.get('userId')

    if not userId:
        error = f"No user id provided"
        user = User.query.all()
        return render_template('admin_profiles.html', user=user, error=error)

    userToEdit=User.query.filter_by(id=userId).first()

    if not userToEdit:
        error = f"No user found with id {userId}."
        user = User.query.all()
        return render_template('admin_profiles.html', user=user, error=error)

    return render_template('profileEdit.html', user=userToEdit)

if __name__ == '__main__':
    app.run(debug=True)