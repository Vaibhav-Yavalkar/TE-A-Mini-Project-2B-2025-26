from gradio_client import Client
import io
from contextlib import redirect_stdout

try:
    # Use the token from hf_token.txt if it exists
    token = None
    import os
    if os.path.exists("hf_token.txt"):
        with open("hf_token.txt", "r") as f:
            token = f.read().strip()
    
    client = Client("yisol/IDM-VTON", token=token)
    f = io.StringIO()
    with redirect_stdout(f):
        client.view_api(all_endpoints=True)
    out = f.getvalue()
    with open("api_info.txt", "w", encoding="utf-8") as f_out:
        f_out.write(out)
    print("API info saved to api_info.txt")
except Exception as e:
    print(f"Error: {e}")
