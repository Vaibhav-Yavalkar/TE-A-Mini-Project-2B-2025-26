import streamlit as st
from gradio_client import Client, handle_file
import tempfile, os

# ================= PAGE CONFIG =================
st.set_page_config(
    page_title="Lookify AI Studio | Try-On",
    page_icon="🖤",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ================= ITEM SELECTION (FIXED) =================
selected_item = st.session_state.get("tryon_item")

# fallback if user refreshed or direct open
if selected_item is None:
    if "cart" in st.session_state and len(st.session_state.cart) > 0:
        selected_item = st.session_state.cart[-1]
        st.session_state.tryon_item = selected_item
    else:
        st.warning("🛒 Your cart is empty. Add items first.")
        st.stop()

selected_garment_path = selected_item.get("img") or selected_item.get("image")

# ================= CSS & BRANDING =================
st.markdown("""
<style>
/* Base Theme & Font */
@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@300;400;500;600;700;800;900&display=swap');

#MainMenu, footer { visibility: hidden; }
header { visibility: hidden; height: 0px; }

html, body, [data-testid="stApp"] {
    background: radial-gradient(circle at top, #0b0b0b, #000000);
    color: white;
    font-family: 'Montserrat', sans-serif;
}

.main .block-container {
    padding-top: 1rem !important;
    max-width: 1200px;
}

/* BRANDING */
.logo-container {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    width: 100%;
    cursor: pointer;
    transition: transform 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275);
    text-decoration: none;
    margin-top: -30px;
    margin-bottom: 2rem;
}
.logo-container:hover { transform: scale(1.03); }
.logo-main {
    font-size: 44px;
    font-weight: 900;
    font-style: italic;
    letter-spacing: -1px;
    text-transform: uppercase;
    color: #fff;
    position: relative;
    display: inline-block;
    margin-bottom: 0;
    line-height: 1;
    text-shadow: 3px 3px 0px rgba(100,100,100,0.45), 6px 6px 0px rgba(60,60,60,0.2);
    padding-right: 18px;
}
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
    font-size: 0.75rem;
    color: #E84A27;
    letter-spacing: 5px;
    font-weight: 600;
    margin-top: 5px;
    text-transform: uppercase;
}

/* BUTTONS */
.stButton button {
    border-radius: 50px !important;
    font-weight: 700 !important;
    transition: all 0.3s !important;
    text-transform: uppercase !important;
    letter-spacing: 1px !important;
    font-size: 0.8rem !important;
    border: 1px solid #333 !important;
    background: transparent !important;
    color: white !important;
}
.stButton button:hover {
    border-color: #E84A27 !important;
    color: #E84A27 !important;
    background: rgba(232, 74, 39, 0.05) !important;
}

/* TRY-ON BUTTON OVERRIDE */
div[data-testid="stColumn"] .stButton button {
    background: #E84A27 !important;
    color: white !important;
    border: none !important;
    padding: 15px !important;
    font-size: 1rem !important;
}

[data-testid="stImage"] img {
    border-radius: 20px;
}
</style>
<a href="http://127.0.0.1:8000/index.html" class="logo-container" style="text-decoration:none;">
    <div class="logo-main">LOOKIFY</div>
    <div class="logo-sub">AI FASHION STUDIO</div>
</a>
""", unsafe_allow_html=True)

# ================= AI CLIENT =================
def load_hf_token():
    try:
        token_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "hf_token.txt")
        if os.path.exists(token_path):
            with open(token_path, "r") as f:
                return f.read().strip()
    except:
        pass
    return None

DEFAULT_HF_TOKEN = load_hf_token()

@st.cache_resource
def get_client(space_name, hf_token=None):
    # Use provided token, or fallback to default file token
    tk = hf_token if hf_token else DEFAULT_HF_TOKEN
    try:
        return Client(space_name, token=tk)
    except Exception as e:
        st.error(f"Failed to connect to {space_name}: {e}")
        return None

# ================= HELPERS =================
def resolve_local_path(path):
    """
    If the path is a localhost URL, resolve it to the absolute file path on disk.
    The remote AI server cannot reach back to http://127.0.0.1:8000.
    """
    if isinstance(path, str) and path.startswith("http://127.0.0.1:8000/fashion-dataset/"):
        # Rel: images/53759.jpg
        rel_part = path.replace("http://127.0.0.1:8000/fashion-dataset/", "").replace("/", os.sep)
        # Root is D:\Lookify (2 levels up from pages/tryon.py)
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        local_path = os.path.join(project_root, "fashion-dataset", rel_part)
        
        if os.path.exists(local_path):
            return local_path
    return path

def save_to_disk(file):
    if isinstance(file, str):
        return file
    with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as tmp:
        tmp.write(file.getvalue())
        return tmp.name

# ================= SIDEBAR =================
with st.sidebar:
    st.header("⚙️ Configuration")

    space_option = st.selectbox(
        "AI Engine / Space",
        options=["yisol/IDM-VTON", "Nymbo/Virtual-Try-On"],
        index=0,
        help="Switch if one engine is out of quota"
    )

    hf_token = st.text_input(
        "Hugging Face Token",
        value=DEFAULT_HF_TOKEN if DEFAULT_HF_TOKEN else "",
        type="password",
        help="Use a HF Pro token to increase ZeroGPU quota"
    )

    if st.button("🔄 Refresh Connection"):
        st.cache_resource.clear()
        st.rerun()

    client = get_client(space_option, hf_token if hf_token else None)

    if client:
        st.success(f"✅ Connected to {space_option.split('/')[-1]}")
    else:
        st.error("❌ Connection failed")

    st.divider()
    st.header("🧺 Selected Garment")
    st.image(selected_garment_path, use_container_width=True)
    st.caption(f"{selected_item['name']} | Size: {selected_item['size']}")
    st.markdown(f"**₹{selected_item['price']}**")

    st.divider()
    person_img = st.file_uploader(
        "Upload Person Image",
        type=["jpg", "jpeg", "png"]
    )

# ================= MAIN UI =================
left, right = st.columns(2, gap="large")

with left:
    st.subheader("Source Canvas")
    st.markdown("<div class='upload-box'>", unsafe_allow_html=True)

    if person_img:
        st.image(person_img, caption="Person Image", use_container_width=True)

    st.image(
        selected_garment_path,
        caption="Garment (From Cart)",
        use_container_width=True
    )

    st.markdown("</div>", unsafe_allow_html=True)

with right:
    st.subheader("AI Transformation")
    st.markdown("<div class='card'>", unsafe_allow_html=True)

    if st.button("🪄 Try-On", use_container_width=True):
        if not person_img:
            st.warning("Upload a person image first")
        elif client is None:
            st.error("AI Engine is not connected. Check your token or try switching the 'AI Engine / Space' in the sidebar.")
        else:
            with st.spinner("AI is stitching your look…"):
                p_path = save_to_disk(person_img)
                g_path = resolve_local_path(selected_garment_path)

                try:
                    result = client.predict(
                        dict={
                            "background": handle_file(p_path),
                            "layers": [],
                            "composite": None
                        },
                        garm_img=handle_file(g_path),
                        garment_des="a fashion garment",
                        is_checked=True,
                        is_checked_crop=False,
                        denoise_steps=30,
                        seed=42,
                        api_name="/tryon"
                    )

                    if result:
                        st.image(
                            result[0],
                            caption="✨ Lookify Result",
                            use_container_width=True
                        )
                        st.success("Transformation Complete")
                        st.balloons()
                    else:
                        st.error("AI returned empty output")

                except Exception as e:
                    st.error(f"Server Error: {e}")

                finally:
                    try:
                        os.remove(p_path)
                    except:
                        pass

    st.markdown("</div>", unsafe_allow_html=True)

# ================= FOOTER =================
st.divider()
st.caption("© 2026 LOOKIFY • AI Fashion Studio")

if st.button("⬅️ Back to Recommendations"):
    st.switch_page("app.py")