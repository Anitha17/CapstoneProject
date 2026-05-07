def get_recommendations(disease, prob=None):

    if prob is None:
        prob = 0

    # ---------- RISK LEVEL ----------
    if prob > 0.7:
        level = "High"
    elif prob > 0.4:
        level = "Medium"
    else:
        level = "Low"

    # ---------- INTERPRETATION ----------
    if prob > 0.7:
        message = f" High probability ({round(prob*100,2)}%). Immediate attention required."
    elif prob > 0.4:
        message = f" Moderate probability ({round(prob*100,2)}%). Lifestyle changes needed."
    else:
        message = f" Low probability ({round(prob*100,2)}%). Maintain healthy habits."

    # ---------- MASTER DATA ----------
    recommendations = {

    "Heart Disease": {
        "High": [
            "You should consult a cardiologist immediately to avoid serious complications.",
            "Try to avoid foods that are high in cholesterol, oil, and salt.",
            "It is important to monitor your blood pressure regularly.",
            "Start doing light exercise like walking every day.",
            "If you smoke, you should stop it immediately as it increases heart risk.",
            "If your weight is high, try to reduce it gradually through a healthy diet.",
            "Try to manage stress through relaxation techniques like meditation."
        ],

        "Medium": [
            "Try to reduce oily and fried foods in your diet.",
            "You should exercise regularly to keep your heart healthy.",
            "Keep your cholesterol levels under control.",
            "If you smoke, consider quitting to reduce future risk.",
            "If your weight is slightly high, maintaining it can help prevent complications.",
            "Include more fruits and vegetables in your daily meals."
        ],

        "Low": [
            "Maintain a healthy lifestyle to keep your heart in good condition.",
            "Follow a balanced diet with proper nutrients.",
            "Continue regular physical activity.",
            "If you smoke, it is better to stop to avoid future heart problems.",
            "Keep monitoring your health occasionally."
        ]
    },

    "Diabetes": {
        "High": [
            "You should consult a doctor immediately for proper treatment.",
            "Strictly control your sugar intake and avoid sweets.",
            "Follow a low-carbohydrate diet to manage blood sugar levels.",
            "Monitor your glucose levels daily.",
            "If your weight is high, reducing it can significantly improve your condition.",
            "If you are not active, start daily exercise to control sugar levels.",
            "If you smoke, you should quit as it can worsen diabetes complications."
        ],

        "Medium": [
            "Try to reduce sugar intake in your daily diet.",
            "You should exercise regularly to maintain healthy glucose levels.",
            "Monitor your blood sugar occasionally.",
            "If your weight is slightly high, try to maintain or reduce it.",
            "If you smoke, consider quitting to prevent complications.",
            "Avoid skipping meals and eat at regular intervals."
        ],

        "Low": [
            "Maintain a healthy and balanced diet.",
            "Stay physically active to keep blood sugar levels normal.",
            "Avoid consuming excess sugar.",
            "If you smoke, it is better to stop to prevent future risks.",
            "Drink enough water and follow a healthy routine."
        ]
    },

    "Liver Disease": {
        "High": [
            "You should avoid alcohol completely to prevent further liver damage.",
            "Immediate medical consultation is required for proper evaluation.",
            "Regularly monitor your liver enzyme levels.",
            "Follow a healthy and balanced diet to support liver function.",
            "If you smoke, you should stop as it can negatively affect your liver.",
            "If your weight is high, reducing it can improve liver health."
        ],

        "Medium": [
            "Try to limit alcohol consumption as much as possible.",
            "Reduce fatty and fried foods in your diet.",
            "Exercise regularly to improve overall health.",
            "If you smoke, consider quitting for better liver health.",
            "Maintain a healthy weight to avoid liver complications."
        ],

        "Low": [
            "Maintain a healthy lifestyle to keep your liver in good condition.",
            "Avoid junk and processed foods.",
            "Stay active and follow a balanced diet.",
            "If you smoke, it is better to stop to protect your liver.",
            "Drink plenty of water and stay hydrated."
        ]
    }

}


    # ---------- FETCH ----------
    tips = recommendations.get(disease, {}).get(level, ["No recommendations available"])

    # ---------- FINAL OUTPUT ----------
    return {
        "risk_level": level,
        "probability": round(prob * 100, 2),
        "message": message,
        "recommendations": tips
    }