import importlib
modules = ['streamlit','pandas','numpy','sklearn','joblib']
status = {}
for m in modules:
    try:
        importlib.import_module(m)
        status[m] = True
    except Exception:
        status[m] = False
print(status)
