import streamlit as st
import json
import os

# Create a path for the persistent cart
# Use absolute path to ensure it works across different pages
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
CART_FILE = os.path.join(PROJECT_ROOT, "database", "persistent_cart.json")

def load_cart():
    """Load cart from persistent file into session_state."""
    if "cart" not in st.session_state:
        st.session_state.cart = []
        
    if os.path.exists(CART_FILE):
        try:
            with open(CART_FILE, "r") as f:
                saved_cart = json.load(f)
                if isinstance(saved_cart, list):
                    # If file is empty but session has items, it means payment cleared it
                    if not saved_cart and st.session_state.cart:
                        st.session_state.cart = []
                    # Otherwise, if session is empty but file has items, load them
                    elif not st.session_state.cart and saved_cart:
                        st.session_state.cart = saved_cart
                        # Ensure qty exists
                        for item in st.session_state.cart:
                            if "qty" not in item:
                                item["qty"] = 1
        except Exception:
            pass

def save_cart():
    """Save the current session_state.cart to the persistent file."""
    if "cart" in st.session_state:
        db_dir = os.path.dirname(CART_FILE)
        if not os.path.exists(db_dir):
            os.makedirs(db_dir, exist_ok=True)
        try:
            with open(CART_FILE, "w") as f:
                json.dump(st.session_state.cart, f, indent=4)
        except Exception:
            pass

def clear_cart():
    """Clear both session and persistent cart."""
    st.session_state.cart = []
    if os.path.exists(CART_FILE):
        try:
            with open(CART_FILE, "w") as f:
                json.dump([], f, indent=4)
        except Exception:
            pass
