import joblib

department_model = None
urgency_model = None

def load_models():
    global department_model
    global urgency_model

    department_model = joblib.load("ml_models/department_model.pkl")
    urgency_model    = joblib.load("ml_models/urgency_model.pkl")

    print("ML models loaded!")

def predict_issue(description: str):
    text = description.lower().strip()

    department = department_model.predict([text])[0]
    urgency    = urgency_model.predict([text])[0]

    return{
        "department": department,
        "urgency": urgency,
        "classified_by": "NLP model"
    }