import streamlit as st
import webbrowser
import urllib.parse
import json
import requests
import sys
import os

# Add parent directory to sys.path to import cart_utils
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cart_utils import load_cart, save_cart

# ---------------- PAGE ----------------
st.set_page_config(
    page_title="Lookify – Your Cart",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ---------------- SESSION STATE ----------------
load_cart()

# --- RESTORE CART FROM TOKEN (If session is empty) ---
try:
    params = st.query_params
    token = params.get("token")
    
    if token and not st.session_state.cart:
        res = requests.get(f"http://127.0.0.1:8000/api/get_cart/{token}")
        if res.status_code == 200:
            restored_data = res.json()
            raw_items = []
            if isinstance(restored_data, list):
                raw_items = restored_data
            elif isinstance(restored_data, dict):
                 raw_items = restored_data.get("cart", [])

            for item in raw_items:
                img_path = item.get("image") or item.get("img")
                if img_path and img_path.startswith("/"):
                    img_path = f"http://127.0.0.1:8000{img_path}"

                session_item = {
                    "name": item.get("name"),
                    "price": float(item.get("price", 0)),
                    "image": img_path,
                    "img": img_path,
                    "size": item.get("size", "M"),
                    "qty": 1,
                    "category": ""
                }
                
                exists = False
                for existing in st.session_state.cart:
                     if existing["name"] == session_item["name"] and existing["size"] == session_item["size"]:
                          existing["qty"] += 1
                          exists = True
                          break
                if not exists:
                    st.session_state.cart.append(session_item)
            
            if raw_items:
                save_cart()
                st.toast("🛒 Cart Restored!")

except Exception as e:
    pass


# --- QUERY PARAMS HANDLER ---
try:
    params = st.query_params
    if "add_items" in params:
        try:
            items_json = params.get("add_items")
            new_items = json.loads(items_json)
            for raw_item in new_items:
                item_to_add = {
                    "name": raw_item.get("name", "Unknown Item"),
                    "price": float(raw_item.get("price", 0)),
                    "image": raw_item.get("image", ""),
                    "img": raw_item.get("image", ""),
                    "size": raw_item.get("size", "M"),
                    "qty": 1,
                    "category": raw_item.get("category", "")
                }
                if item_to_add["image"].startswith("/"):
                    full_url = f"http://127.0.0.1:8000{item_to_add['image']}"
                    item_to_add["image"] = full_url
                    item_to_add["img"] = full_url
                exists = False
                for existing in st.session_state.cart:
                    if existing["name"] == item_to_add["name"] and existing["size"] == item_to_add["size"]:
                        existing["qty"] += 1
                        exists = True
                        break
                if not exists:
                    st.session_state.cart.append(item_to_add)
            save_cart()
            st.toast(f"✅ Added {len(new_items)} items!")
            st.query_params.clear()
            st.rerun()
        except: pass
    elif "add_item" in params:
        new_item = {
            "name": params.get("name", "Unknown Item"),
            "price": float(params.get("price", 0)),
            "image": params.get("image", ""),
            "img": params.get("image", ""),
            "size": params.get("size", "M"),
            "qty": 1,
            "category": params.get("category", "")
        }
        if new_item["image"].startswith("/"):
             full_url = f"http://127.0.0.1:8000{new_item['image']}"
             new_item["image"] = full_url
             new_item["img"] = full_url
        exists = False
        for item in st.session_state.cart:
            if item["name"] == new_item["name"] and item["size"] == new_item["size"]:
                item["qty"] += 1
                exists = True
                break
        if not exists:
            st.session_state.cart.append(new_item)
        save_cart()
        st.toast(f"✅ Added {new_item['name']}!")
        st.query_params.clear()
        st.rerun()
except:
    pass


if "tryon_item" not in st.session_state:
    st.session_state.tryon_item = None

for item in st.session_state.cart:
    if "qty" not in item:
        item["qty"] = 1

# ---------------- SIDEBAR ----------------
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
    st.info("Your shopping cart details and checkout options.")

# ---------------- CSS & BRANDING ----------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@300;400;500;600;700;800;900&display=swap');
#MainMenu, footer, header { visibility: hidden; height: 0px; }

html, body, [data-testid="stApp"] {
    background: #000;
    color: #fff;
    font-family: 'Montserrat', sans-serif;
}
.main .block-container { padding-top: 1rem !important; max-width: 1200px; }

/* LOGO */
.logo-container { display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; width:100%; cursor:pointer; transition:transform 0.3s; text-decoration:none; margin-top:-30px; margin-bottom:2rem; }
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
.logo-sub { font-size:0.75rem; color:#E84A27; letter-spacing:5px; font-weight:600; margin-top:5px; }

/* CART CARDS */
.cart-card { background:#111; border:1px solid #222; padding:20px; border-radius:24px; text-align:center; margin-bottom:25px; transition:all 0.4s; }
.cart-card:hover { border-color:#E84A27; background:#161616; transform:translateY(-5px); }
.cart-card h3 { font-size:1rem !important; font-weight:700 !important; margin:8px 0 !important; }

/* QUANTITY ROW */
.qty-row { display:flex; align-items:center; justify-content:center; gap:10px; margin:12px 0; }
.qty-box { background:#1a1a1a; border:1px solid #444; border-radius:50px; padding:6px 18px; font-weight:900; font-size:1.1rem; color:#fff; min-width:44px; text-align:center; }

/* PRICE */
.price-tag { font-size:1.25rem; font-weight:800; margin:12px 0; }

/* ======= UNIFIED BUTTON STYLES ======= */

/* Base: ALL streamlit buttons — dark with bright white text */
.stButton > button {
    border-radius: 50px !important;
    font-weight: 700 !important;
    font-family: 'Montserrat', sans-serif !important;
    transition: all 0.25s !important;
    text-transform: uppercase !important;
    letter-spacing: 0.5px !important;
    font-size: 0.75rem !important;
    padding: 10px 16px !important;
    border: 1.5px solid #777 !important;
    background: #222 !important;
    color: #ffffff !important;
    width: 100% !important;
}
.stButton > button:hover {
    border-color: #E84A27 !important;
    color: #ffffff !important;
    background: rgba(232,74,39,0.15) !important;
    box-shadow: 0 0 10px rgba(232,74,39,0.2) !important;
}

/* Qty +/- larger font for symbol clarity */
.stButton > button[data-testid="baseButton-secondary"] {
    font-size: 1rem !important;
    font-weight: 900 !important;
    color: #ffffff !important;
}

/* Streamlit wraps button text in a <p> — force white on ALL button text */
.stButton > button p,
.stButton > button span,
.stButton > button div {
    color: #ffffff !important;
    font-weight: inherit !important;
}

</style>
<a href="http://127.0.0.1:8000/index.html" class="logo-container" style="text-decoration:none;">
    <div class="logo-main">LOOKIFY</div>
    <div class="logo-sub">AI FASHION STUDIO</div>
</a>
""", unsafe_allow_html=True)

# Helper to trigger qty changes via session state flags
if "qty_action" in st.session_state:
    action = st.session_state.pop("qty_action")
    idx = st.session_state.pop("qty_idx", None)
    if idx is not None and idx < len(st.session_state.cart):
        if action == "inc":
            st.session_state.cart[idx]["qty"] += 1
        elif action == "dec" and st.session_state.cart[idx]["qty"] > 1:
            st.session_state.cart[idx]["qty"] -= 1
        save_cart()

# ---------------- CART CONTENT ----------------
st.markdown("<h1 style='text-align:center; margin-bottom:1.5rem;'>🛒 Your Shopping Cart</h1>", unsafe_allow_html=True)

if not st.session_state.cart:
    st.markdown("<p style='opacity:0.6;text-align:center;'>Your cart is empty 😕</p>", unsafe_allow_html=True)
    if st.button("← Go Back to Shop"):
        st.switch_page("app.py")
else:
    cols = st.columns(4)
    grand_total = 0
    for i, item in enumerate(st.session_state.cart):
        with cols[i % 4]:
            st.markdown("<div class='cart-card'>", unsafe_allow_html=True)

            img_src = item.get("img") or item.get("image")
            st.image(img_src, use_container_width=True)
            st.markdown(f"<h3>{item['name']}</h3>", unsafe_allow_html=True)
            st.markdown(f"<p style='color:#666;font-size:0.8rem;'>Size: {item['size']}</p>", unsafe_allow_html=True)

            # ---- QUANTITY ROW: 3 equal cols ----
            qc1, qc2, qc3 = st.columns([1, 1, 1])
            with qc1:
                if st.button("−", key=f"dec_{i}", use_container_width=True):
                    if item["qty"] > 1:
                        item["qty"] -= 1
                        save_cart()
                        st.rerun()
            with qc2:
                st.markdown(f"<div class='qty-box'>{item['qty']}</div>", unsafe_allow_html=True)
            with qc3:
                if st.button("+", key=f"inc_{i}", use_container_width=True):
                    item["qty"] += 1
                    save_cart()
                    st.rerun()

            total_price = item["price"] * item["qty"]
            grand_total += total_price
            st.markdown(f"<div class='price-tag'>₹{total_price}</div>", unsafe_allow_html=True)

            if st.button("👗 Try On", key=f"tryon_{i}", use_container_width=True):
                st.session_state.tryon_item = item
                st.switch_page("pages/tryon.py")
            if st.button("🗑️ Remove", key=f"del_{i}", use_container_width=True):
                st.session_state.cart.pop(i)
                save_cart()
                st.rerun()

            st.markdown("</div>", unsafe_allow_html=True)


    st.markdown(f"<h2 style='text-align:center; font-weight:800;'>Order Total: <span style='color:#E84A27;'>₹{grand_total}</span></h2>", unsafe_allow_html=True)

    cart_for_checkout = []
    for item in st.session_state.cart:
        for _ in range(item['qty']):
            cart_for_checkout.append({
                "name": item['name'],
                "id": item['name'],
                "price": int(item['price']),
                "size": item['size'],
                "image": item.get('img') or item.get('image')
            })

    checkoutUrl, suggestionUrl, token = "#", "#", None
    try:
        res = requests.post("http://127.0.0.1:8000/api/init_checkout", json={"cart": cart_for_checkout})
        if res.status_code == 200:
            token = res.json().get("token")
            checkoutUrl = f"http://127.0.0.1:8000/payment.html?token={token}"
    except: pass
    
    first_item_name = st.session_state.cart[0]['name'] if st.session_state.cart else ""
    encoded_seed = urllib.parse.quote(first_item_name)
    suggestionUrl = f"http://127.0.0.1:8000/suggestions.html?seed={encoded_seed}"
    if token: suggestionUrl += f"&token={token}"

    btn_html = """
        <div style="text-align: center; margin-top: 30px; margin-bottom: 50px;">
            <a href="URL1" target="_self" style="text-decoration:none;">
                <div style="display:inline-block; padding: 18px 60px; border-radius: 50px; background: #E84A27; color: white; font-weight: 800; font-size: 1.2rem; cursor: pointer; transition: 0.3s; box-shadow: 0 10px 20px rgba(232,74,39,0.2);">
                    🛍️ PROCEED TO BUY
                </div>
            </a>
            <div style="height:25px;"></div>
            <a href="URL2" target="_blank" style="text-decoration:none;">
                <div style="display:inline-block; padding: 12px 40px; border-radius: 50px; border: 2px solid #E84A27; color: #E84A27; font-weight: 700; font-size: 0.95rem; cursor: pointer; transition: 0.3s;">
                    ✨ COMPLETE YOUR LOOK
                </div>
            </a>
        </div>
    """.replace("URL1", checkoutUrl).replace("URL2", suggestionUrl)
    st.markdown(btn_html, unsafe_allow_html=True)