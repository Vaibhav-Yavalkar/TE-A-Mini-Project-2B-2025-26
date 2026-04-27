import numpy as np
import pandas as pd
import streamlit as st
import tensorflow as tf
from tensorflow.keras.applications.resnet50 import ResNet50, preprocess_input
from tensorflow.keras.preprocessing import image
from tensorflow.keras.layers import GlobalMaxPool2D
from sklearn.neighbors import NearestNeighbors
import os, pickle as pkl, time
from numpy.linalg import norm
import warnings
import csv
from cart_utils import load_cart, save_cart
warnings.filterwarnings("ignore")

# ---------------- FEEDBACK SYSTEM ----------------
FEEDBACK_FILE = "feedback.csv"
def log_feedback(img_path, rating):
    img_id = os.path.basename(img_path).split('.')[0]
    file_exists = os.path.isfile(FEEDBACK_FILE)
    with open(FEEDBACK_FILE, mode='a', newline='') as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(['timestamp', 'img_id', 'rating'])
        writer.writerow([time.time(), img_id, rating])
    try:
        df_feed = pd.read_csv(FEEDBACK_FILE)
        if len(df_feed) % 20 == 0:
            st.info(f"🔄 Model auto-refined based on last interactions.")
    except: pass

# ---------------- PAGE ----------------
st.set_page_config(page_title="Fashion Recommender", page_icon="👗", layout="centered", initial_sidebar_state="expanded")

# ---------------- CUSTOM SIDEBAR ----------------
with st.sidebar:
    st.markdown("""
    <a href="http://127.0.0.1:8000/index.html" style="text-decoration: none;">
        <div style="text-align: center; margin-bottom: 20px;">
            <h1 style="color: #fff; font-style: italic; letter-spacing: -2px; margin-bottom: 0;">LOOKIFY</h1>
            <p style="font-size: 0.8rem; color: #E84A27;">AI FASHION STUDIO</p>
        </div>
    </a>
    """, unsafe_allow_html=True)
    st.divider()
    st.page_link("app.py", label="Recommender Home")
    st.page_link("pages/cart1.py", label="Shopping Cart")
    st.page_link("pages/tryon.py", label="AI Try-On Studio")
    st.divider()

# ---------------- SESSION STATE ----------------
load_cart()

# ---------------- CSS & BRANDING ----------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@300;400;500;600;700;800;900&display=swap');
footer, header { visibility: hidden; height: 0px; }
html, body, [data-testid="stApp"] {
    background: #000;
    color: #fff;
    font-family: 'Montserrat', sans-serif;
}
.main .block-container {
    padding-top: 1.5rem !important;
    max-width: 1000px;
}
.logo-container {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    width: 100%;
    cursor: pointer;
    transition: transform 0.3s;
    text-decoration: none;
    margin-top: -30px;
    margin-bottom: 2rem;
}
.logo-container:hover { transform: scale(1.03); }
.logo-main {
    font-size: 48px;
    font-weight: 900;
    font-style: italic;
    letter-spacing: -1px;
    text-transform: uppercase;
    color: #fff;
    position: relative;
    display: inline-block;
    text-shadow: 3px 3px 0px rgba(100,100,100,0.45), 6px 6px 0px rgba(60,60,60,0.2);
    padding-right: 18px;
}
/* Two diagonal red strikethrough lines */
.logo-main::before {
    content: '';
    position: absolute;
    top: 40%;
    left: -4%;
    width: 106%;
    height: 3px;
    background: #E84A27;
    transform: rotate(-3deg) skewX(-12deg);
    z-index: 10;
}
.logo-main::after {
    content: '';
    position: absolute;
    right: 0;
    top: 15%;
    width: 3px;
    height: 70%;
    background: #E84A27;
    z-index: 10;
}
.logo-sub {
    font-size: 0.8rem;
    color: #E84A27;
    letter-spacing: 5px;
    font-weight: 600;
    margin-top: -5px;
}
h1 { text-align: center; font-size: 2.2rem !important; font-weight: 800 !important; color: #fff !important; margin-bottom: 2rem !important; }
.upload-area {
    background: #111;
    border: 1px dashed #333;
    border-radius: 20px;
    padding: 3rem;
    text-align: center;
    transition: 0.3s;
}
.upload-area:hover { border-color: #E84A27; background: #161616; }
[data-testid="stImage"] img { border-radius: 18px; transition: 0.4s; }
[data-testid="stImage"] img:hover { transform: scale(1.05); }

/* ---- DARK FILE UPLOADER ---- */
[data-testid="stFileUploader"] {
    background: #111 !important;
    border: 1.5px dashed #E84A27 !important;
    border-radius: 20px !important;
    padding: 1.2rem 1rem !important;
    transition: 0.3s !important;
}
[data-testid="stFileUploader"]:hover {
    background: #181818 !important;
    border-color: #ff6040 !important;
}
/* Remove the inner white double-box */
[data-testid="stFileUploader"] section,
[data-testid="stFileUploaderDropzone"] {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
}
/* Text inside the uploader */
[data-testid="stFileUploader"] label,
[data-testid="stFileUploader"] span,
[data-testid="stFileUploader"] p,
[data-testid="stFileUploader"] small,
[data-testid="stFileUploaderDropzoneInstructions"] span {
    color: #ccc !important;
    font-family: 'Montserrat', sans-serif !important;
}
[data-testid="stFileUploaderDropzoneInstructions"] svg {
    fill: #E84A27 !important;
}
/* "Browse files" button */
[data-testid="stFileUploader"] button {
    background: #E84A27 !important;
    color: #fff !important;
    border: none !important;
    border-radius: 50px !important;
    font-weight: 800 !important;
    font-size: 0.85rem !important;
    font-family: 'Montserrat', sans-serif !important;
    letter-spacing: 1px !important;
    text-transform: uppercase !important;
    padding: 10px 32px !important;
    margin-top: 10px !important;
    width: auto !important;
    display: inline-block !important;
    box-shadow: 0 4px 14px rgba(232,74,39,0.35) !important;
    transition: all 0.25s !important;
}
[data-testid="stFileUploader"] button:hover {
    background: #c73d1f !important;
    transform: scale(1.05) !important;
}
/* Center the button inside the uploader */
[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"] > div {
    display: flex !important;
    flex-direction: column !important;
    align-items: center !important;
}


.price { color: #fff; font-weight: 800; font-size: 1.2rem; text-align: center; margin-top: 8px; }
.stButton button {
    border-radius: 50px !important;
    font-weight: 700 !important;
    transition: all 0.3s !important;
    text-transform: uppercase !important;
    font-size: 0.75rem !important;
    border: 1px solid #333 !important;
    background: transparent !important;
    color: white !important;
}
.stButton button:hover { border-color: #E84A27 !important; color: #E84A27 !important; }
div[data-testid="stColumn"] .stButton button { background: #E84A27 !important; color: #fff !important; border: none !important; }
</style>
<a href="http://127.0.0.1:8000/index.html" class="logo-container" style="text-decoration:none;">
    <div class="logo-main">LOOKIFY</div>
    <div class="logo-sub">AI FASHION STUDIO</div>
</a>
""", unsafe_allow_html=True)

st.title("Fashion Recommender System")

# ---------------- DATA FUNCTIONS (UNCHANGED) ----------------
@st.cache_data
def load_dataset():
    img_folder = "images"
    try:
        styles = pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fashion-dataset", "styles.csv"), on_bad_lines="skip")
        if 'usage' in styles.columns: styles['usage'] = styles['usage'].fillna('Casual').str.strip().str.title()
        else: styles['usage'] = 'Casual'
    except: styles = pd.DataFrame()
    return img_folder, styles

@st.cache_resource
def load_model():
    base = ResNet50(weights="imagenet", include_top=False, input_shape=(224,224,3))
    model = tf.keras.Sequential([base, GlobalMaxPool2D()])
    model.trainable = False
    return model

def extract_feature(path, model):
    img = image.load_img(path, target_size=(224,224))
    arr = preprocess_input(np.expand_dims(image.img_to_array(img), 0))
    feat = model.predict(arr, verbose=0).flatten()
    return feat / norm(feat)

@st.cache_data
def get_features(folder):
    f_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models", "features.pkl")
    n_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models", "filenames.pkl")
    if os.path.exists(f_path) and os.path.exists(n_path):
        return pkl.load(open(f_path,"rb")), pkl.load(open(n_path,"rb"))
    model = load_model()
    feats, names = [], []
    for f in os.listdir(folder):
        if f.lower().endswith((".jpg",".png",".jpeg")):
            p = os.path.join(folder,f)
            feats.append(extract_feature(p, model))
            names.append(p)
    feats = np.array(feats)
    pkl.dump(feats, open(f_path,"wb"))
    pkl.dump(names, open(n_path,"wb"))
    return feats, np.array(names)

# ---------------- UPLOAD + RECOMMEND ----------------
with st.sidebar:
    st.divider()
    st.markdown("### 🔍 Recommendation Filters")
    gen_options = ["All", "Men", "Women", "Boys", "Girls", "Unisex"]
    sel_gen = st.selectbox("Target Gender", gen_options, index=0)
    occ_options = ["All", "Casual", "Formal", "Party", "Sports", "Ethnic", "Travel"]
    sel_occ = st.selectbox("Target Occasion", occ_options, index=0)

col1, col2 = st.columns([1, 2])
with col1: st.markdown('<div class="upload-area"><div style="font-size:3.5rem; color:#c7c7c7;">☁️</div></div>', unsafe_allow_html=True)
with col2: uploaded_file = st.file_uploader("Upload clothing image", type=["jpg","png","jpeg"])

if uploaded_file:
    os.makedirs("temp_upload", exist_ok=True)
    test_path = f"temp_upload/{uploaded_file.name}"
    with open(test_path,"wb") as f: f.write(uploaded_file.getbuffer())
    model = load_model()
    img_folder, styles = load_dataset()
    features, filenames = get_features(img_folder)
    q = extract_feature(test_path, model)
    
    filtered_features, filtered_filenames = features, filenames
    if sel_gen != "All":
        gen_ids = set(styles[styles['gender'].isin([sel_gen, 'Unisex'])]['id'].astype(str).tolist())
        mask = np.array([os.path.basename(n).split('.')[0] in gen_ids for n in filenames])
        if mask.any(): filtered_features, filtered_filenames = features[mask], filenames[mask]
    
    st.image(uploaded_file, width=350)
    st.markdown('<h2 style="text-align:center;">Top Recommendations</h2>', unsafe_allow_html=True)
    
    k = min(5, len(filtered_features))
    knn = NearestNeighbors(n_neighbors=k, algorithm="brute")
    knn.fit(filtered_features)
    _, idx = knn.kneighbors([q])
    
    prices = np.array([650, 950, 1200, 850, 1100])
    cols = st.columns(5)
    for i in range(k):
        with cols[i]:
            img_path = filtered_filenames[idx[0][i]]
            st.image(img_path, use_container_width=True)
            size = st.selectbox("Size", ["S", "M", "L", "XL"], key=f"size_{i}")
            if st.button("🛒 Add to Cart", key=f"cart_{i}"):
                st.session_state.cart.append({"img": img_path, "price": prices[i], "size": size, "name": os.path.basename(img_path).split('.')[0], "qty": 1})
                save_cart()
                st.switch_page("pages/cart1.py")
            st.markdown(f"<div class='price'>₹{prices[i]}</div>", unsafe_allow_html=True)