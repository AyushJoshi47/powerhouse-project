from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
from pymongo import MongoClient
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os
import random
import string
from datetime import datetime
from bson.objectid import ObjectId
from flask import session, redirect, url_for
from send_email import send_welcome_email
import json
from datetime import datetime, timedelta
from flask import jsonify, session
import base64
from io import BytesIO
from PIL import Image
from fitness_plan_generator import FitnessPlanGenerator



# ------------------- Flask App Config -------------------
app = Flask(__name__)
app.secret_key = 'de69572a814bbb0905ef77169617d501466ce9e3b58716aa1670b105e4f4512e'
app.permanent_session_lifetime = timedelta(days=7)  # ADD THIS LINE
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'  # ADD THIS LINE
app.config['SESSION_COOKIE_SECURE'] = True

# ------------------- MongoDB Atlas Configuration -------------------
# IMPORTANT: Replace <db_password> with your actual database password
MONGO_URI = "mongodb+srv://ayushjoshi470_db_user:ayushjoshi470@powerhouse.fuorluq.mongodb.net/?retryWrites=true&w=majority&appName=powerhouse"

try:
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
    # Test the connection
    client.admin.command('ping')
    print("✓ MongoDB connection successful!")
except Exception as e:
    print(f"✗ MongoDB connection failed: {e}")
    print("Please check your database password and network connection")

db = client['powerhouse']
users_collection = db['users']
notes_collection = db['notes']
images_collection = db['images']
goals_collection = db['fitness_goals']
goals_collection = db['goals']
reviews_collection = db['reviews']




# ------------------- File Upload Config -------------------
UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Create upload folder if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ------------------- Helper Functions -------------------
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def generate_power_id():
    """Generate a random 7-character PowerID with letters and numbers"""
    characters = string.ascii_uppercase + string.digits
    return ''.join(random.choice(characters) for _ in range(7))

def calculate_bmi(weight, height):
    """Calculate BMI from weight (kg) and height (cm)"""
    if height <= 0 or weight <= 0:
        return 0
    height_m = height / 100
    bmi = weight / (height_m ** 2)
    return round(bmi, 1)

def get_initials(full_name):
    """Extract initials from full name"""
    names = full_name.strip().split()
    if len(names) == 1:
        return names[0][:2].upper()
    else:
        return ''.join([name[0].upper() for name in names[:2]])
    
def load_fitness_plans():
    """Load fitness plans from JSON file"""
    try:
        with open('powerhouse.json', 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading fitness plans: {e}")
        return None

# ------------------- Routes -------------------
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/settings')
def settings():
    return render_template('sign-form.html')  # or whatever HTML file you're using
# ---------- Registration ----------
@app.route('/register', methods=['POST'])
def register():
    try:
        full_name = request.form.get('full_name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        phone = request.form.get('phone', '').strip()
        height = request.form.get('height', '0')
        weight = request.form.get('weight', '0')
        
        # Validation
        if not all([full_name, email, password, phone, height, weight]):
            flash('All fields are required!', 'error')
            return redirect(url_for('home'))
        
        if password != confirm_password:
            flash('Passwords do not match!', 'error')
            return redirect(url_for('home'))
        
        if len(password) < 6:
            flash('Password must be at least 6 characters long!', 'error')
            return redirect(url_for('home'))
        
        try:
            height = float(height)
            weight = float(weight)
        except ValueError:
            flash('Invalid height or weight!', 'error')
            return redirect(url_for('home'))
        
        if users_collection.find_one({'email': email}):
            flash('Email already registered!', 'error')
            return redirect(url_for('home'))
        
        # Generate unique Power ID
        power_id = generate_power_id()
        while users_collection.find_one({'power_id': power_id}):
            power_id = generate_power_id()
        
        bmi = calculate_bmi(weight, height)

        user_data = {
            'full_name': full_name,
            'email': email,
            'password': generate_password_hash(password),
            'phone': phone,
            'height': height,
            'weight': weight,
            'bmi': bmi,
            'power_id': power_id,
            'initials': get_initials(full_name),
            'created_at': datetime.now(),
            'member_since': datetime.now().strftime('%b %Y')
        }
        
        result = users_collection.insert_one(user_data)
        
        send_welcome_email(email, full_name)


        session['user_id'] = str(result.inserted_id)
        session['logged_in'] = True
        session['user_name'] = full_name
        session['user_email'] = email
        
        flash('Registration successful! Welcome to PowerHouse!', 'success')
        return redirect(url_for('dashboard'))
    
    except Exception as e:
        print(f"Registration error: {str(e)}")
        flash(f'Registration failed. Please try again.', 'error')
        return redirect(url_for('home'))
    
    

# ---------- Login ----------
# ---------- Login ----------
@app.route('/login', methods=['POST'])
def login():
    try:
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        
        if not email or not password:
            flash('Email and password are required!', 'error')
            return redirect(url_for('home'))
        
        user = users_collection.find_one({'email': email})
        
        if user and check_password_hash(user['password'], password):
            session['user_id'] = str(user['_id'])
            session['logged_in'] = True
            session['user_name'] = user['full_name']
            session['user_email'] = user['email']  # ← ADDED THIS LINE
            flash(f'Welcome back, {user["full_name"]}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password!', 'error')
            return redirect(url_for('home'))
    
    except Exception as e:
        print(f"Login error: {str(e)}")
        flash('Login failed. Please try again.', 'error')
        return redirect(url_for('home'))

# ---------- Dashboard ----------
@app.route('/save_image', methods=['POST'])
def save_image():
    if 'logged_in' not in session:
        return jsonify({'success': False, 'message': 'Not logged in'}), 401
    
    try:
        user = users_collection.find_one({'_id': ObjectId(session['user_id'])})
        if not user:
            return jsonify({'success': False, 'message': 'User not found'}), 404
        
        if 'image' not in request.files:
            return jsonify({'success': False, 'message': 'No image uploaded'}), 400
        
        file = request.files['image']
        title = request.form.get('title', '').strip()
        
        if not title:
            return jsonify({'success': False, 'message': 'Title is required'}), 400
        
        if file.filename == '':
            return jsonify({'success': False, 'message': 'No file selected'}), 400
        
        if file and allowed_file(file.filename):
            # Read image file
            image_bytes = file.read()
            
            # Optional: Compress/resize image to save space
            img = Image.open(BytesIO(image_bytes))
            
            # Resize if too large (max 1920x1080)
            max_size = (1920, 1080)
            if img.size[0] > max_size[0] or img.size[1] > max_size[1]:
                img.thumbnail(max_size, Image.Resampling.LANCZOS)
            
            # Convert to RGB if necessary (for PNG with transparency)
            if img.mode in ('RGBA', 'LA', 'P'):
                background = Image.new('RGB', img.size, (255, 255, 255))
                if img.mode == 'P':
                    img = img.convert('RGBA')
                background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                img = background
            
            # Save compressed image to bytes
            output = BytesIO()
            img.save(output, format='JPEG', quality=85, optimize=True)
            compressed_bytes = output.getvalue()
            
            # Convert to base64 for storage
            image_base64 = base64.b64encode(compressed_bytes).decode('utf-8')
            
            # Store in database
            image_data = {
                'power_id': user['power_id'],
                'title': title,
                'image_data': image_base64,  # Base64 encoded image
                'mime_type': 'image/jpeg',
                'created_at': datetime.now(),
                'date_str': datetime.now().strftime('%Y-%m-%d %H:%M')
            }
            
            result = images_collection.insert_one(image_data)
            
            return jsonify({
                'success': True,
                'image': {
                    '_id': str(result.inserted_id),
                    'title': title,
                    'date_str': image_data['date_str']
                },
                'message': 'Image uploaded successfully!'
            })
        else:
            return jsonify({'success': False, 'message': 'Invalid file type. Only PNG, JPG, JPEG, and GIF are allowed'}), 400
    
    except Exception as e:
        print(f"Save image error: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'message': 'Failed to upload image'}), 500

# ==================== SERVE IMAGE FROM DATABASE ====================
@app.route('/get_image/<image_id>')
def get_image(image_id):
    """Serve image from database"""
    try:
        image = images_collection.find_one({'_id': ObjectId(image_id)})
        
        if not image or 'image_data' not in image:
            return "Image not found", 404
        
        # Decode base64 image
        image_bytes = base64.b64decode(image['image_data'])
        
        # Return image with proper content type
        from flask import Response
        return Response(image_bytes, mimetype=image.get('mime_type', 'image/jpeg'))
    
    except Exception as e:
        print(f"Get image error: {str(e)}")
        return "Error loading image", 500

# ==================== UPDATED DASHBOARD ROUTE ====================
@app.route('/dashboard')
def dashboard():
    if 'logged_in' not in session:
        flash('Please log in to access dashboard', 'error')
        return redirect(url_for('home'))
    
    try:
        user = users_collection.find_one({'_id': ObjectId(session['user_id'])})
        if not user:
            session.clear()
            flash('User not found. Please log in again.', 'error')
            return redirect(url_for('home'))

        # Fetch user's notes, images, and goals
        notes = list(notes_collection.find({'power_id': user['power_id']}).sort('created_at', -1))
        images = list(images_collection.find({'power_id': user['power_id']}).sort('created_at', -1))
        goals = list(goals_collection.find({'power_id': user['power_id']}).sort('created_at', -1))

        # Convert ObjectId to string
        for note in notes:
            note['_id'] = str(note['_id'])
            note['date_str'] = note.get('date_str', note.get('created_at', datetime.now()).strftime('%Y-%m-%d %H:%M'))
            
        for image in images:
            image['_id'] = str(image['_id'])
            image['date_str'] = image.get('date_str', image.get('created_at', datetime.now()).strftime('%Y-%m-%d %H:%M'))
            # Create URL for serving image from database
            image['image_url'] = f"/get_image/{image['_id']}"
            
        for goal in goals:
            goal['_id'] = str(goal['_id'])

        return render_template('dashboard.html', user=user, notes=notes, images=images, goals=goals)

    except Exception as e:
        print(f"Dashboard error: {str(e)}")
        import traceback
        traceback.print_exc()
        flash('Error loading dashboard. Please try again.', 'error')
        return redirect(url_for('home'))

# ==================== UPDATED DELETE IMAGE ====================
@app.route('/delete_image/<image_id>', methods=['DELETE'])
def delete_image(image_id):
    if 'logged_in' not in session:
        return jsonify({'success': False, 'message': 'Not logged in'}), 401
    
    try:
        user = users_collection.find_one({'_id': ObjectId(session['user_id'])})
        if not user:
            return jsonify({'success': False, 'message': 'User not found'}), 404
        
        # Delete from database only (no file system deletion needed)
        result = images_collection.delete_one({
            '_id': ObjectId(image_id), 
            'power_id': user['power_id']
        })
        
        if result.deleted_count > 0:
            return jsonify({'success': True, 'message': 'Image deleted successfully!'})
        else:
            return jsonify({'success': False, 'message': 'Image not found'}), 404
    
    except Exception as e:
        print(f"Delete image error: {str(e)}")
        return jsonify({'success': False, 'message': 'Failed to delete image'}), 500
# ---------- Logout ----------
@app.route('/logout')
def logout():
    user_name = session.get('user_name', 'User')
    session.clear()
    flash(f'Goodbye, {user_name}! See you soon!', 'success')
    return redirect(url_for('home'))

@app.route('/ouraim')
def ouraim():
    return render_template('ouraim.html')


# ---------- Save Note ----------
@app.route('/save_note', methods=['POST'])
def save_note():
    if 'logged_in' not in session:
        return jsonify({'success': False, 'message': 'Not logged in'}), 401
    
    try:
        user = users_collection.find_one({'_id': ObjectId(session['user_id'])})
        if not user:
            return jsonify({'success': False, 'message': 'User not found'}), 404
        
        title = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()
        
        if not title or not content:
            return jsonify({'success': False, 'message': 'Title and content are required'}), 400
        
        note_data = {
            'power_id': user['power_id'],
            'title': title,
            'content': content,
            'created_at': datetime.now(),
            'date_str': datetime.now().strftime('%Y-%m-%d %H:%M')
        }
        
        result = notes_collection.insert_one(note_data)
        note_data['_id'] = str(result.inserted_id)
        
        return jsonify({'success': True, 'note': note_data, 'message': 'Note saved successfully!'})
    
    except Exception as e:
        print(f"Save note error: {str(e)}")
        return jsonify({'success': False, 'message': 'Failed to save note'}), 500

#


# ---------- Delete Note ----------
@app.route('/delete_note/<note_id>', methods=['DELETE'])
def delete_note(note_id):
    if 'logged_in' not in session:
        return jsonify({'success': False, 'message': 'Not logged in'}), 401
    
    try:
        user = users_collection.find_one({'_id': ObjectId(session['user_id'])})
        if not user:
            return jsonify({'success': False, 'message': 'User not found'}), 404
        
        result = notes_collection.delete_one({
            '_id': ObjectId(note_id), 
            'power_id': user['power_id']
        })
        
        if result.deleted_count > 0:
            return jsonify({'success': True, 'message': 'Note deleted successfully!'})
        else:
            return jsonify({'success': False, 'message': 'Note not found'}), 404
    
    except Exception as e:
        print(f"Delete note error: {str(e)}")
        return jsonify({'success': False, 'message': 'Failed to delete note'}), 500


# ---------- Check Login Status ----------
@app.route('/check_login_status')
def check_login_status():
    return jsonify({
        'logged_in': 'logged_in' in session,
        'user_name': session.get('user_name', '')
    })

# ---------- Error Handlers ----------
@app.errorhandler(404)
def page_not_found(e):
    return render_template('index.html'), 404

@app.errorhandler(500)
def internal_error(e):
    print(f"Internal error: {str(e)}")
    flash('An internal error occurred. Please try again.', 'error')
    return redirect(url_for('home'))

@app.route('/bmi')
def bmi():
    return render_template('bmi.html')

@app.route('/select-goal')
def select_goal():
    """Route to select fitness goal"""
    if 'logged_in' not in session:
        flash('Please log in to set your fitness goals', 'error')
        return redirect(url_for('home'))
    
    try:
        user = users_collection.find_one({'_id': ObjectId(session['user_id'])})
        if not user:
            session.clear()
            flash('User not found. Please log in again.', 'error')
            return redirect(url_for('home'))
        
        return render_template('goal.html', user=user)
    
    except Exception as e:
        print(f"Select goal error: {str(e)}")
        flash('Error loading goal selection. Please try again.', 'error')
        return redirect(url_for('dashboard'))

@app.route('/get-fitness-plan', methods=['POST'])
def get_fitness_plan():
    """Get fitness plan using dynamic generator"""
    if 'logged_in' not in session:
        return jsonify({'success': False, 'message': 'Not logged in'}), 401
    
    try:
        user = users_collection.find_one({'_id': ObjectId(session['user_id'])})
        if not user:
            return jsonify({'success': False, 'message': 'User not found'}), 404
        
        data = request.get_json()
        weight = float(data.get('weight'))
        height = float(data.get('height'))
        goal = data.get('goal')
        intensity = data.get('intensity')
        
        if not all([weight, height, goal, intensity]):
            return jsonify({'success': False, 'message': 'All fields are required'}), 400
        
        # Validate inputs
        if weight < 30 or weight > 200:
            return jsonify({'success': False, 'message': 'Weight must be between 30-200 kg'}), 400
        
        if height < 100 or height > 250:
            return jsonify({'success': False, 'message': 'Height must be between 100-250 cm'}), 400
        
        # Initialize generator
        generator = FitnessPlanGenerator()
        
        # Generate personalized plans
        diet_plan = generator.generate_diet_plan(weight, height, goal, intensity)
        workout_plan = generator.generate_workout_plan(weight, height, goal, intensity)
        
        # Get category info
        category = generator.get_weight_category(weight, height)
        
        # Calculate BMI for category info
        bmi = round(weight / ((height/100) ** 2), 1)
        
        category_info = {
            'category': category,
            'bmi': bmi,
            'weight_range': f"{int(weight-5)}-{int(weight+5)} kg",
            'height_range': f"{int(height-5)}-{int(height+5)} cm"
        }
        
        # Combine into complete plan
        plan = {
            'diet_plan': diet_plan,
            'workout_plan': workout_plan
        }
        
        # Load general guidelines from simplified JSON
        try:
            with open('powerhouse_simplified.json', 'r') as f:
                guidelines_data = json.load(f)
                general_guidelines = guidelines_data.get('general_guidelines', {})
        except Exception as e:
            print(f"Error loading guidelines: {e}")
            general_guidelines = {}
        
        return jsonify({
            'success': True,
            'plan': plan,
            'category_info': category_info,
            'general_guidelines': general_guidelines
        })
    
    except ValueError as e:
        return jsonify({'success': False, 'message': 'Invalid weight or height values'}), 400
    except Exception as e:
        print(f"Get fitness plan error: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'message': 'Failed to generate fitness plan'}), 500



@app.route('/save-fitness-goal', methods=['POST'])
def save_fitness_goal():
    """Save user's fitness goal and plan"""
    if 'logged_in' not in session:
        return jsonify({'success': False, 'message': 'Not logged in'}), 401
    
    try:
        user = users_collection.find_one({'_id': ObjectId(session['user_id'])})
        if not user:
            return jsonify({'success': False, 'message': 'User not found'}), 404
        
        data = request.get_json()
        goal_title = data.get('goal_title', '').strip()
        duration_weeks = data.get('duration_weeks', 4)
        weight = data.get('weight')
        height = data.get('height')
        goal_type = data.get('goal_type')
        intensity = data.get('intensity')
        plan = data.get('plan')
        
        if not all([goal_title, weight, height, goal_type, intensity, plan]):
            return jsonify({'success': False, 'message': 'All fields are required'}), 400
        
        try:
            duration_weeks = int(duration_weeks)
            if duration_weeks < 1 or duration_weeks > 52:
                return jsonify({'success': False, 'message': 'Duration must be between 1 and 52 weeks'}), 400
        except ValueError:
            return jsonify({'success': False, 'message': 'Invalid duration'}), 400
        
        start_date = datetime.now()
        end_date = start_date + timedelta(weeks=duration_weeks)
        
        goal_data = {
            'power_id': user['power_id'],
            'email': user['email'],
            'full_name': user['full_name'],
            'goal_title': goal_title,
            'goal_type': goal_type,
            'intensity': intensity,
            'weight': float(weight),
            'height': float(height),
            'duration_weeks': duration_weeks,
            'start_date': start_date,
            'end_date': end_date,
            'start_date_str': start_date.strftime('%Y-%m-%d'),
            'end_date_str': end_date.strftime('%Y-%m-%d'),
            'plan': plan,
            'status': 'active',
            'created_at': datetime.now(),
            'last_updated': datetime.now()
        }
        
        result = goals_collection.insert_one(goal_data)
        goal_data['_id'] = str(result.inserted_id)
        
        return jsonify({
            'success': True,
            'goal': goal_data,
            'message': 'Fitness goal saved successfully!'
        })
    
    except Exception as e:
        print(f"Save fitness goal error: {str(e)}")
        return jsonify({'success': False, 'message': 'Failed to save fitness goal'}), 500

@app.route('/my-goals')
def my_goals():
    """View all user's fitness goals"""
    if 'logged_in' not in session:
        flash('Please log in to view your goals', 'error')
        return redirect(url_for('home'))
    
    try:
        user = users_collection.find_one({'_id': ObjectId(session['user_id'])})
        if not user:
            session.clear()
            flash('User not found. Please log in again.', 'error')
            return redirect(url_for('home'))
        
        # Fetch user's goals
        goals = list(goals_collection.find({'power_id': user['power_id']}).sort('created_at', -1))
        
        # Convert ObjectId to string
        for goal in goals:
            goal['_id'] = str(goal['_id'])
        
        return render_template('dashbaord.html', user=user, goals=goals)
    
    except Exception as e:
        print(f"My goals error: {str(e)}")
        flash('Error loading goals. Please try again.', 'error')
        return redirect(url_for('dashboard'))

@app.route('/delete-goal/<goal_id>', methods=['DELETE'])
def delete_goal(goal_id):
    """Delete a fitness goal"""
    if 'logged_in' not in session:
        return jsonify({'success': False, 'message': 'Not logged in'}), 401
    
    try:
        user = users_collection.find_one({'_id': ObjectId(session['user_id'])})
        if not user:
            return jsonify({'success': False, 'message': 'User not found'}), 404
        
        result = goals_collection.delete_one({
            '_id': ObjectId(goal_id),
            'power_id': user['power_id']
        })
        
        if result.deleted_count > 0:
            return jsonify({'success': True, 'message': 'Goal deleted successfully!'})
        else:
            return jsonify({'success': False, 'message': 'Goal not found'}), 404
    
    except Exception as e:
        print(f"Delete goal error: {str(e)}")
        return jsonify({'success': False, 'message': 'Failed to delete goal'}), 500

@app.route('/update-goal-status/<goal_id>', methods=['PUT'])
def update_goal_status(goal_id):
    """Update goal status (active/completed/paused)"""
    if 'logged_in' not in session:
        return jsonify({'success': False, 'message': 'Not logged in'}), 401
    
    try:
        user = users_collection.find_one({'_id': ObjectId(session['user_id'])})
        if not user:
            return jsonify({'success': False, 'message': 'User not found'}), 404
        
        data = request.get_json()
        new_status = data.get('status')
        
        if new_status not in ['active', 'completed', 'paused']:
            return jsonify({'success': False, 'message': 'Invalid status'}), 400
        
        result = goals_collection.update_one(
            {'_id': ObjectId(goal_id), 'power_id': user['power_id']},
            {'$set': {'status': new_status, 'last_updated': datetime.now()}}
        )
        
        if result.modified_count > 0:
            return jsonify({'success': True, 'message': 'Goal status updated!'})
        else:
            return jsonify({'success': False, 'message': 'Goal not found'}), 404
    
    except Exception as e:
        print(f"Update goal status error: {str(e)}")
        return jsonify({'success': False, 'message': 'Failed to update goal status'}), 500
    

@app.route("/get-goals")
def get_goals():
    user_email = session.get("email")  # or however you track user
    if not user_email:
        return jsonify({"success": False, "message": "User not logged in"}), 401

    # Example: MongoDB
    goals = list(goals_collection.find({"email": user_email}))
    
    for g in goals:
        g["_id"] = str(g["_id"])  # make ObjectId JSON serializable
    
    return jsonify({"success": True, "goals": goals})



from datetime import datetime

@app.route('/submit_review', methods=['POST'])
def submit_review():
    print("=== SUBMIT REVIEW DEBUG ===")
    print(f"Session: {session}")
    print(f"Form data: {request.form}")
    
    if 'logged_in' not in session:
        print("ERROR: User not logged in")
        flash('Please sign in or sign up first.', 'error')
        return redirect(url_for('home'))
    
    email = request.form.get('email', '').strip().lower()
    review_text = request.form.get('review', '').strip()
    stars = int(request.form.get('stars', 0))
    
    print(f"Email: {email}")
    print(f"Review: {review_text}")
    print(f"Stars: {stars}")
    
    # Validate star rating
    if stars == 0:
        print("ERROR: No stars selected")
        flash('Please select a star rating!', 'error')
        return redirect(url_for('home'))
    
    if not email or not review_text:
        print("ERROR: Email or review missing")
        flash('Email and review are required!', 'error')
        return redirect(url_for('home'))
    
    user = users_collection.find_one({'email': email})
    print(f"User found: {user}")
    
    if not user:
        print("ERROR: User not found in database")
        flash('User not found. Please register first.', 'error')
        return redirect(url_for('home'))
    
    # Check if logged-in user matches the email
    session_email = session.get('user_email', '').lower()
    print(f"Session email: {session_email}")
    print(f"Form email: {email}")
    
    if email != session_email:
        print("ERROR: Email mismatch")
        flash('You can only submit a review for your own account.', 'error')
        return redirect(url_for('home'))

    review_data = {
        'email': email,
        'review': review_text,
        'stars': stars,
        'created_at': datetime.now()
    }
    
    print(f"Review data to insert: {review_data}")

    try:
        result = reviews_collection.insert_one(review_data)
        print(f"Insert successful! ID: {result.inserted_id}")
        flash('Review submitted successfully!', 'success')
        return redirect(url_for('view_reviews'))
    except Exception as e:
        print(f"ERROR inserting review: {e}")
        flash('Error submitting review. Please try again.', 'error')
        return redirect(url_for('home'))


@app.route('/reviews')
def view_reviews():
    print("=== VIEW REVIEWS DEBUG ===")
    print(f"Session: {session}")
    
    if 'logged_in' not in session:
        print("ERROR: User not logged in")
        flash('Please sign in to view reviews.', 'error')
        return redirect(url_for('home'))
    
    email = session.get('user_email', '').lower()
    print(f"Email from session: {email}")
    
    user = users_collection.find_one({'email': email})
    print(f"User found: {user}")
    
    if not user:
        print("ERROR: User not found")
        flash('User not found.', 'error')
        return redirect(url_for('home'))

    reviews = list(reviews_collection.find({'email': email}).sort('created_at', -1))
    print(f"Reviews found: {len(reviews)}")
    print(f"Reviews: {reviews}")
    
    return render_template('review.html', user=user, reviews=reviews)


# Add these routes to your Flask app
@app.route('/get-goal-details/<goal_id>')
def get_goal_details(goal_id):
    """Get detailed information about a specific goal"""
    # CHANGED: Check for 'user_email' instead of 'email'
    if 'user_email' not in session:
        return jsonify({'success': False, 'message': 'Not logged in'})
    
    try:
        from bson.objectid import ObjectId
        from datetime import datetime
        
        goal = goals_collection.find_one({
            '_id': ObjectId(goal_id),
            'email': session['user_email']  # CHANGED: Use 'user_email'
        })
        
        if not goal:
            return jsonify({'success': False, 'message': 'Goal not found'})
        
        # Convert ObjectId to string
        goal['_id'] = str(goal['_id'])
        
        # Format dates
        if 'start_date' in goal:
            goal['start_date_str'] = goal['start_date'].strftime('%B %d, %Y')
        if 'end_date' in goal:
            goal['end_date_str'] = goal['end_date'].strftime('%B %d, %Y')
            
            # Check if goal should be marked as completed
            if datetime.now() > goal['end_date'] and goal.get('status') == 'active':
                goals_collection.update_one(
                    {'_id': ObjectId(goal_id)},
                    {'$set': {'status': 'completed'}}
                )
                goal['status'] = 'completed'
        
        # Make sure plan exists
        if 'plan' not in goal:
            goal['plan'] = {}
        
        return jsonify({'success': True, 'goal': goal})
        
    except Exception as e:
        print(f"Error getting goal details: {e}")
        import traceback
        traceback.print_exc()  # This will show the full error
        return jsonify({'success': False, 'message': str(e)})


@app.route('/update-goal-progress', methods=['POST'])
def update_goal_progress():
    """Update progress for a specific day in a goal"""
    # CHANGED: Check for 'user_email' instead of 'email'
    if 'user_email' not in session:
        return jsonify({'success': False, 'message': 'Not logged in'})
    
    try:
        from bson.objectid import ObjectId
        
        data = request.json
        goal_id = data.get('goal_id')
        week = data.get('week')
        day = data.get('day')
        completed = data.get('completed', False)
        
        # Update the progress in the database
        week_key = f'week_{week}'
        update_field = f'progress.{week_key}.{day}'
        
        result = goals_collection.update_one(
            {'_id': ObjectId(goal_id), 'email': session['user_email']},  # CHANGED: Use 'user_email'
            {'$set': {update_field: completed}}
        )
        
        if result.modified_count > 0:
            return jsonify({'success': True})
        else:
            return jsonify({'success': False, 'message': 'Failed to update progress'})
            
    except Exception as e:
        print(f"Error updating progress: {e}")
        return jsonify({'success': False, 'message': str(e)})
    

@app.route('/get-all-progress')
def get_all_progress():
    """Get comprehensive progress data for all goals"""
    if 'user_email' not in session:
        return jsonify({'success': False, 'message': 'Not logged in'})
    
    try:
        from datetime import datetime
        
        # Get all goals for the user
        goals = list(goals_collection.find({'email': session['user_email']}))
        
        total_goals = len(goals)
        active_goals = 0
        completed_goals = 0
        expired_goals = 0
        total_days_completed = 0
        total_days_remaining = 0
        
        goals_data = []
        weekly_progress = {'weeks': [], 'days_completed': []}
        
        goal_type_labels = {
            'weight_gain': '💪 Weight Gain',
            'lose_fat': '🔥 Lose Fat',
            'general_fitness': '⚡ General Fitness'
        }
        
        for goal in goals:
            # Calculate progress
            progress = goal.get('progress', {})
            total_days = goal['duration_weeks'] * 7
            days_completed = 0
            
            for week_key, week_data in progress.items():
                if week_data:
                    days_completed += sum(1 for v in week_data.values() if v)
            
            progress_percent = round((days_completed / total_days) * 100) if total_days > 0 else 0
            
            # Determine status
            if goal.get('status') == 'completed':
                status = 'completed'
                completed_goals += 1
            elif 'end_date' in goal and datetime.now() > goal['end_date']:
                status = 'expired'
                expired_goals += 1
            else:
                status = 'active'
                active_goals += 1
                total_days_remaining += (total_days - days_completed)
            
            total_days_completed += days_completed
            
            # Format goal data
            goals_data.append({
                '_id': str(goal['_id']),
                'goal_title': goal['goal_title'],
                'goal_type': goal['goal_type'],
                'goal_type_display': goal_type_labels.get(goal['goal_type'], goal['goal_type']),
                'duration_weeks': goal['duration_weeks'],
                'status': status,
                'days_completed': days_completed,
                'total_days': total_days,
                'progress_percent': progress_percent,
                'start_date_str': goal.get('start_date', datetime.now()).strftime('%b %d, %Y'),
                'end_date_str': goal.get('end_date', datetime.now()).strftime('%b %d, %Y')
            })
        
        # Calculate overall progress - FIXED
        if total_goals > 0:
            total_possible_days = sum(goal['duration_weeks'] * 7 for goal in goals)
            overall_progress = round((total_days_completed / total_possible_days) * 100) if total_possible_days > 0 else 0
        else:
            overall_progress = 0
        
        # Generate weekly progress data (last 12 weeks)
        for i in range(1, 13):
            weekly_progress['weeks'].append(f'Week {i}')
            # Calculate average days completed per week across all active goals
            week_days = 0
            week_count = 0
            for goal in goals:
                if goal.get('status') != 'expired':
                    progress = goal.get('progress', {})
                    week_key = f'week_{i}'
                    if week_key in progress:
                        week_data = progress[week_key]
                        if week_data:
                            week_days += sum(1 for v in week_data.values() if v)
                            week_count += 1
            
            avg_days = round(week_days / week_count) if week_count > 0 else 0
            weekly_progress['days_completed'].append(avg_days)
        
        return jsonify({
            'success': True,
            'stats': {
                'total_goals': total_goals,
                'active_goals': active_goals,
                'completed_goals': completed_goals,
                'expired_goals': expired_goals,
                'overall_progress': overall_progress,
                'total_days_completed': total_days_completed,
                'total_days_remaining': total_days_remaining
            },
            'weekly_progress': weekly_progress,
            'goals': goals_data
        })
        
    except Exception as e:
        print(f"Error getting progress data: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'message': str(e)})

# ------------------- Run Flask -------------------
if __name__ == '__main__':
    print("\n" + "="*50)
    print("🏋️  PowerHouse Gym Management System")
    print("="*50)
    print("Server starting...")
    print("Access the app at: http://127.0.0.1:5000")
    print("="*50 + "\n")
    app.run(debug=True, host='0.0.0.0', port=5000)