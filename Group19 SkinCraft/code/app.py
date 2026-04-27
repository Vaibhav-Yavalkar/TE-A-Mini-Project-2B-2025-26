import os
from flask import Flask, render_template, request, redirect, url_for, session, flash, send_from_directory, jsonify
from werkzeug.utils import secure_filename
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image
import numpy as np
from PIL import Image
import json
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'
UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Load model and labels
MODEL_PATH = 'model_transfer_final.h5'
LABELS_PATH = 'labels.json'
model = None
labels = []

# Load labels from labels.json to match model training
if os.path.exists(LABELS_PATH):
    try:
        with open(LABELS_PATH, 'r', encoding='utf-8') as f:
            labels_dict = json.load(f)
            # Sort by index to ensure correct order
            labels = [labels_dict[str(i)] for i in range(len(labels_dict))]
        print(f"\n✓ Loaded labels from labels.json: {labels}")
    except Exception as e:
        print(f"✗ Error loading labels.json: {e}")
        labels = ['Acne', 'Eczema', 'DrugEruption', 'Actinic_Keratosis']

if os.path.exists(MODEL_PATH):
    try:
        model = load_model(MODEL_PATH)
        print(f"✓ Model loaded successfully. Expected {len(labels)} classes.")
        print(f"✓ Model input shape: {model.input_shape}")
        print(f"✓ Class mapping:")
        for idx, class_name in enumerate(labels):
            print(f"   Index {idx}: {class_name}")
        print(f"\n✓ Model Summary:")
        model.summary()
    except Exception as e:
        print(f"✗ Error loading model: {e}")

# Doctor data
DOCTORS = {
    'Kalyan': [
        {'name': 'Dr. Amit Sharma', 'specialty': 'Dermatologist', 'location': 'Kalyan', 'contact': '022-1234567'},
        {'name': 'Dr. Neha Patil', 'specialty': 'Dermatologist', 'location': 'Kalyan', 'contact': '022-2345678'},
        {'name': 'Dr. Raj Mehta', 'specialty': 'Dermatologist', 'location': 'Kalyan', 'contact': '022-3456789'},
        {'name': 'Dr. Pooja Desai', 'specialty': 'Dermatologist', 'location': 'Kalyan', 'contact': '022-4567890'},
    ],
    'Thane': [
        {'name': 'Dr. Rahul Verma', 'specialty': 'Dermatologist', 'location': 'Thane', 'contact': '022-5678901'},
        {'name': 'Dr. Sneha Kulkarni', 'specialty': 'Dermatologist', 'location': 'Thane', 'contact': '022-6789012'},
        {'name': 'Dr. Kiran Shah', 'specialty': 'Dermatologist', 'location': 'Thane', 'contact': '022-7890123'},
        {'name': 'Dr. Meena Joshi', 'specialty': 'Dermatologist', 'location': 'Thane', 'contact': '022-8901234'},
    ],
    'Dombivli': [
        {'name': 'Dr. Anil Gupta', 'specialty': 'Dermatologist', 'location': 'Dombivli', 'contact': '0251-1234567'},
        {'name': 'Dr. Ritu Singh', 'specialty': 'Dermatologist', 'location': 'Dombivli', 'contact': '0251-2345678'},
        {'name': 'Dr. Mahesh Iyer', 'specialty': 'Dermatologist', 'location': 'Dombivli', 'contact': '0251-3456789'},
        {'name': 'Dr. Kavita Nair', 'specialty': 'Dermatologist', 'location': 'Dombivli', 'contact': '0251-4567890'},
    ],
}

# Helper functions
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def preprocess_image(img_path):
    try:
        img = Image.open(img_path)
        print(f"Original image mode: {img.mode}, size: {img.size}")
        img = img.convert('RGB')
        img = img.resize((128, 128))
        arr = np.array(img)
        print(f"Loaded image shape: {arr.shape}")
        if arr.ndim != 3 or arr.shape[2] != 3:
            raise ValueError(f"Image at {img_path} is not RGB or is corrupted. Shape: {arr.shape}")
        arr = arr / 255.0
        arr = np.expand_dims(arr, axis=0)
        print(f"Preprocessed image shape: {arr.shape}")
        return arr
    except Exception as e:
        print(f"Error in preprocess_image: {e}")
        raise

def predict_disease(img_path):
    if not model or not labels:
        print("✗ Model or labels not loaded!")
        return 'Unknown', 0.0
    try:
        arr = preprocess_image(img_path)
        print(f"\n{'='*60}")
        print(f"PREDICTION DEBUG INFO")
        print(f"{'='*60}")
        print(f"Model input shape: {model.input_shape}")
        print(f"Array shape sent to model: {arr.shape}")
        
        # Get raw predictions
        preds = model.predict(arr)[0]
        print(f"\nRaw prediction array: {preds}")
        print(f"Prediction shape: {preds.shape}")
        
        # Get class with highest probability
        idx = int(np.argmax(preds))
        confidence = float(preds[idx])
        
        # Print all class probabilities
        print(f"\nClass Probabilities:")
        print(f"{'-'*60}")
        for i, (class_name, prob) in enumerate(zip(labels, preds)):
            marker = " <-- PREDICTED" if i == idx else ""
            print(f"  Index {i}: {class_name:25s} = {prob:.6f}{marker}")
        
        print(f"{'-'*60}")
        print(f"✓ Predicted: {labels[idx]} (Index {idx})")
        print(f"✓ Confidence: {confidence:.4f} ({confidence*100:.2f}%)")
        print(f"{'='*60}\n")
        
        if confidence < 0.3:
            return 'Unclear - Please consult a dermatologist', confidence
        
        predicted_disease = labels[idx]
        return predicted_disease, confidence
    except Exception as e:
        print(f"✗ Error in predict_disease: {e}")
        import traceback
        traceback.print_exc()
        return 'Error processing image', 0.0

# Routes
@app.route('/')
def home():
    return render_template('home.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email') or request.form.get('username')
        password = request.form.get('password')
        # Dummy check, replace with DB lookup
        if email:
            session['user'] = email
            flash('Login successful!', 'success')
            return redirect(url_for('predict'))
        else:
            flash('Invalid credentials', 'danger')
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        # Save user to DB (not implemented)
        flash('Signup successful! Please login.', 'success')
        return redirect(url_for('login'))
    return render_template('signup.html')

@app.route('/predict', methods=['GET', 'POST'])
def predict():
    if 'user' not in session:
        return redirect(url_for('login'))
    if request.method == 'POST':
        if 'image' not in request.files:
            flash('No file part', 'danger')
            return redirect(request.url)
        file = request.files['image']
        if file.filename == '':
            flash('No selected file', 'danger')
            return redirect(request.url)
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(save_path)
            try:
                disease, confidence = predict_disease(save_path)
            except Exception as e:
                flash(f'Error processing image: {e}', 'danger')
                return redirect(request.url)
            session['result'] = {
                'disease': disease,
                'confidence': confidence,
                'image': save_path.replace('static/', '')
            }
            return redirect(url_for('result'))
    return render_template('predict.html')

@app.route('/result')
def result():
    if 'result' not in session:
        return redirect(url_for('predict'))
    res = session['result']
    # Disease information database (4-class only)
    disease_info = {
        'Acne': {
            'desc': 'Acne is a common skin condition that causes pimples, blackheads, and cysts.',
            'precautions': '1. Wash face gently twice a day.\n2. Avoid picking or squeezing pimples.\n3. Use non-comedogenic skincare products.\n4. Keep hair clean and away from face.\n5. Avoid excessive sun exposure.',
            'treatment': 'Topical retinoids, benzoyl peroxide, and antibiotics as prescribed.'
        },
        'Eczema': {
            'desc': 'Eczema is an inflammatory skin condition causing itchy, red, and dry skin.',
            'precautions': '1. Moisturize skin at least twice daily.\n2. Use mild, fragrance-free cleansers.\n3. Avoid hot showers and harsh soaps.\n4. Wear soft, breathable fabrics.\n5. Identify and avoid triggers (e.g., stress, allergens).',
            'treatment': 'Topical corticosteroids, moisturizers, and antihistamines as prescribed.'
        },
        'DrugEruption': {
            'desc': 'Drug eruption (DrugEruption) is a skin reaction caused by medication, leading to rashes or lesions.',
            'precautions': '1. Discontinue the suspected drug after consulting a doctor.\n2. Avoid self-medication.\n3. Inform healthcare providers about drug allergies.\n4. Monitor for severe symptoms (e.g., swelling, difficulty breathing).',
            'treatment': 'Stop the offending drug, antihistamines, corticosteroids as prescribed.'
        },
        'Actinic_Keratosis': {
            'desc': 'Actinic keratosis (Actinic_Keratosis) is a rough, scaly patch on the skin caused by years of sun exposure.',
            'precautions': '1. Use broad-spectrum sunscreen daily.\n2. Wear protective clothing and hats outdoors.\n3. Avoid tanning beds.\n4. Regularly check skin for new or changing lesions.\n5. Visit a dermatologist for routine skin exams.',
            'treatment': 'Cryotherapy, topical medications, or minor procedures as prescribed.'
        },
        'Unclear - Please consult a dermatologist': {
            'desc': 'The image quality or skin condition clarity is insufficient for accurate detection.',
            'precautions': '1. Retake the image in good lighting.\n2. Ensure the affected area is clearly visible.\n3. Try again with a clearer photograph.',
            'treatment': 'Please consult a dermatologist for professional diagnosis.'
        }
    }
    info = disease_info.get(res['disease'], {'desc': 'Unknown disease', 'precautions': 'Please consult a dermatologist for diagnosis and treatment.', 'treatment': 'Professional medical evaluation recommended.'})
    return render_template('result.html', result=res, info=info)

@app.route('/doctor', methods=['GET'])
def doctor():
    location = request.args.get('location', 'Kalyan')
    doctors = DOCTORS.get(location, DOCTORS['Kalyan'])
    locations = list(DOCTORS.keys())
    return render_template('doctor.html', doctors=doctors, locations=locations, selected=location)

@app.route('/doctor_api')
def doctor_api():
    location = request.args.get('location', 'Kalyan')
    doctors = DOCTORS.get(location, DOCTORS['Kalyan'])
    return jsonify(doctors)

@app.route('/feedback', methods=['GET', 'POST'])
def feedback():
    if request.method == 'POST':
        feedback_msg = request.form.get('feedback')
        user = session.get('user', 'Anonymous')
        
        # Save feedback to feedback.json
        feedback_data = {'user': user, 'message': feedback_msg, 'timestamp': datetime.now().isoformat()}
        try:
            if os.path.exists('feedback.json'):
                with open('feedback.json', 'r', encoding='utf-8') as f:
                    feedbacks = json.load(f)
            else:
                feedbacks = []
            feedbacks.append(feedback_data)
            with open('feedback.json', 'w', encoding='utf-8') as f:
                json.dump(feedbacks, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f'Error saving feedback: {e}')
        
        flash('Thank you for your feedback!', 'success')
        return redirect(url_for('feedback'))
    return render_template('feedback.html')

@app.route('/admin')
def admin():
    # Simple admin access guard (login as admin specifically)
    if session.get('user') != 'admin':
        flash('Admin access required', 'danger')
        return redirect(url_for('login'))

    feedbacks = []
    if os.path.exists('feedback.json'):
        try:
            with open('feedback.json', 'r', encoding='utf-8') as f:
                feedbacks = json.load(f)
        except Exception as e:
            print(f'Error reading feedback.json: {e}')
            feedbacks = []

    return render_template('admin.html', feedbacks=feedbacks)

@app.route('/logout')
def logout():
    session.clear()
    return render_template('logout.html')

if __name__ == '__main__':
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    app.run(debug=True)
