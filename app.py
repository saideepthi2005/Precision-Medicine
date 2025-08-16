from flask import Flask, request, jsonify, render_template
from flask_cors import CORS

app = Flask(__name__, template_folder="templates")
CORS(app)

# Updated treatment database with categories (type: pill, test, plan, consult)
TREATMENT_DATABASE = {
    "brca1": {
        "risk": "Breast Cancer Risk",
        "reason": "Genetic mutation (BRCA1)",
        "treatments": [
            {"pill": "PARP Inhibitor", "desc": "Targets BRCA1 mutation", "dosage": "50mg once daily", "frequency": "1 tablet per day", "times": ["morning"], "type": "pill"},
            {"pill": "Mammogram", "desc": "Early detection", "dosage": "Once annually", "type": "test"},
            {"pill": "Genetic Counseling", "desc": "Risk assessment", "dosage": "One-time session", "type": "consult"}
        ],
        "suitable_for": ["female", "male"]
    },
    "her2": {
        "risk": "HER2-positive Breast Cancer",
        "reason": "HER2 overexpression",
        "treatments": [
            {"pill": "Trastuzumab", "desc": "HER2 targeted", "dosage": "Once weekly injection", "frequency": "1 injection/week", "times": ["morning"], "type": "pill"},
            {"pill": "Oncology Consult", "desc": "Treatment planning", "dosage": "One-time consultation", "type": "consult"}
        ],
        "suitable_for": ["female", "male"]
    },
    "chest pain": {
        "risk": "Cardiovascular Risk",
        "reason": "Reported chest pain",
        "treatments": [
            {"pill": "Nitroglycerin", "desc": "Relieves chest pain", "dosage": "1 tablet under tongue as needed", "frequency": "As needed (max 2/day)", "times": ["morning", "night"], "type": "pill"},
            {"pill": "ECG", "desc": "Heart test", "dosage": "Once", "type": "test"},
            {"pill": "Low Salt Diet", "desc": "Heart healthy", "dosage": "Daily dietary routine", "type": "plan"}
        ],
        "suitable_for": ["female", "male"]
    },
    "shortness of breath": {
        "risk": "Cardiovascular Risk",
        "reason": "Breathing difficulty linked to heart function",
        "treatments": [
            {"pill": "Furosemide", "desc": "Reduces fluid overload", "dosage": "40mg once daily", "frequency": "1 tablet/day", "times": ["morning"], "type": "pill"},
            {"pill": "Echocardiogram", "desc": "Assesses heart structure", "dosage": "Once", "type": "test"},
            {"pill": "Elevated Sleeping Posture", "desc": "Reduces nighttime symptoms", "dosage": "Daily practice", "type": "plan"}
        ],
        "suitable_for": ["female", "male"]
    },
    "irregular heartbeat": {
        "risk": "Arrhythmia Risk",
        "reason": "Detected or reported irregular pulse",
        "treatments": [
            {"pill": "Amiodarone", "desc": "Manages arrhythmias", "dosage": "200mg once daily", "frequency": "1 tablet/day", "times": ["night"], "type": "pill"},
            {"pill": "Holter Monitor", "desc": "24-hr ECG recording", "dosage": "Once", "type": "test"},
            {"pill": "Avoid caffeine", "desc": "Reduce palpitations", "dosage": "Ongoing", "type": "plan"}
        ],
        "suitable_for": ["female", "male"]
    },
    "chest tightness": {
        "risk": "Angina Risk",
        "reason": "Reported chest discomfort",
        "treatments": [
            {"pill": "Aspirin", "desc": "Prevents clots", "dosage": "75mg once daily", "frequency": "1 tablet/day", "times": ["morning"], "type": "pill"},
            {"pill": "Treadmill Test (TMT)", "desc": "Checks effort tolerance", "dosage": "Once", "type": "test"},
            {"pill": "Stress Reduction Plan", "desc": "Reduce angina triggers", "dosage": "Daily", "type": "plan"}
        ],
        "suitable_for": ["female", "male"]
    },
    "hypertension": {
        "risk": "Cardiovascular Risk",
        "reason": "History of high blood pressure",
        "treatments": [
            {"pill": "ACE Inhibitor", "desc": "Lowers BP", "dosage": "10mg once daily", "frequency": "1 tablet/day", "times": ["morning"], "type": "pill"},
            {"pill": "Exercise Plan", "desc": "Heart care", "dosage": "30 mins/day", "type": "plan"},
            {"pill": "Low Salt Diet", "desc": "Diet change", "dosage": "Daily", "type": "plan"}
        ],
        "suitable_for": ["female", "male"]
    },
    "diabetes": {
        "risk": "Diabetes Risk",
        "reason": "History of diabetes",
        "treatments": [
            {"pill": "Insulin", "desc": "Blood sugar control", "dosage": "As prescribed (typically 1-3 times daily)", "frequency": "1 injection morning, 1 evening", "times": ["morning", "evening"], "type": "pill"},
            {"pill": "HbA1c Test", "desc": "Monitor glucose", "dosage": "Quarterly", "type": "test"},
            {"pill": "Diet Plan", "desc": "Manage carbs", "dosage": "Daily", "type": "plan"}
        ],
        "suitable_for": ["female", "male"]
    },
    "smoker": {
        "risk": "Respiratory Risk",
        "reason": "Smoking lifestyle",
        "treatments": [
            {"pill": "Bronchodilator", "desc": "Opens airways", "dosage": "1-2 puffs per episode", "frequency": "As needed", "times": ["morning", "night"], "type": "pill"},
            {"pill": "Quit Program", "desc": "Helps stop smoking", "dosage": "Weekly support sessions", "type": "plan"}
        ],
        "suitable_for": ["female", "male"]
    },
    "senior": {
        "risk": "Senior Health Risk",
        "reason": "Age above 60",
        "treatments": [
            {"pill": "Bone Density Test", "desc": "Check bones", "dosage": "Once every 2 years", "type": "test"},
            {"pill": "Geriatric Plan", "desc": "Elder care", "dosage": "Ongoing lifestyle adjustments", "type": "plan"},
            {"pill": "Flu Vaccine", "desc": "Infection protection", "dosage": "Annually (1 shot)", "frequency": "1 shot/year", "times": ["morning"], "type": "pill"}
        ],
        "suitable_for": ["female", "male"]
    },
    "fatigue": {
        "risk": "General Fatigue Risk",
        "reason": "Reported fatigue",
        "treatments": [
            {"pill": "Multivitamin", "desc": "Boosts energy", "dosage": "1 tablet daily", "frequency": "1 tablet/day", "times": ["morning"], "type": "pill"},
            {"pill": "Sleep Hygiene", "desc": "Improves rest", "dosage": "Nightly sleep routine", "type": "plan"}
        ],
        "suitable_for": ["female", "male"]
    },
    "alcohol": {
        "risk": "Liver Risk",
        "reason": "Alcohol consumption",
        "treatments": [
            {"pill": "Liver Function Test", "desc": "Monitor liver health", "dosage": "Quarterly blood test", "type": "test"},
            {"pill": "Alcohol Counseling", "desc": "Support for moderation", "dosage": "Monthly sessions", "type": "consult"}
        ],
        "suitable_for": ["female", "male"]
    }
}

@app.route("/")
def home():
    return render_template("index.html")

@app.route('/recommend', methods=['POST'])
def recommend():
    try:
        data = request.get_json()

        age = data.get('age')
        gender = data.get('gender', 'unknown').strip().lower()
        symptoms = data.get('symptoms', '').lower().split(',')
        history = data.get('history', '').lower().split(',')
        lifestyle = data.get('lifestyle', '').lower().split(',')
        genetics = data.get('genetics', '').lower().split(',')

        all_factors = [x.strip() for x in symptoms + history + lifestyle + genetics if x.strip()]

        if age and int(age) >= 60:
            all_factors.append("senior")

        matched_risks = []
        seen_risks = set()

        for factor in all_factors:
            if factor in TREATMENT_DATABASE:
                entry = TREATMENT_DATABASE[factor]
                risk_key = entry["risk"]
                if risk_key not in seen_risks:
                    status = "Recommended" if gender in entry["suitable_for"] else "Not Recommended"

                    treatments = entry.get("treatments", [])
                    pills = []
                    tests = []
                    plans = []
                    consults = []

                    for t in treatments:
                        item = {
                            "pill": t["pill"],
                            "desc": t["desc"],
                            "dosage": t["dosage"],
                            "frequency": t.get("frequency", ""),
                            "times": t.get("times", [])
                        }
                        if t["type"] == "pill":
                            pills.append(item)
                        elif t["type"] == "test":
                            tests.append(item)
                        elif t["type"] == "plan":
                            plans.append(item)
                        elif t["type"] == "consult":
                            consults.append(item)

                    matched_risks.append({
                        "risk": entry["risk"],
                        "reason": entry.get("reason", "N/A"),
                        "status": status,
                        "pills": pills,
                        "tests": tests,
                        "plans": plans,
                        "consults": consults
                    })

                    seen_risks.add(risk_key)

        if not matched_risks:
            matched_risks.append({
                "risk": "No specific condition detected",
                "reason": "General input profile",
                "status": "Neutral",
                "pills": [],
                "tests": [{"pill": "General Checkup", "desc": "Routine screening", "dosage": "Annually"}],
                "plans": [],
                "consults": []
            })

        return jsonify({
            "total_risks_detected": len(matched_risks),
            "results": matched_risks
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
