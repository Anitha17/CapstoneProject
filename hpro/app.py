from flask import Flask, render_template, request
from predict import predict_disease
from recommend import get_recommendations
from database import init_db, insert_record
from database import get_connection
from flask import Flask, render_template, request, redirect, session, url_for, jsonify


app = Flask(__name__)
app.secret_key = "mysecretkey123"   

init_db()


DISEASE_CONFIG = {
    "heart": {
        "name": "Heart Disease",
        "model": "models/ft_heart.pth",
        "scaler": "scalers/scaler_heart.pkl",
        "fields": [
            ("age",54), ("sex",1), ("cp",0), ("trestbps",130),
            ("chol",240), ("fbs",0), ("restecg",1), ("thalach",150),
            ("exang",0), ("oldpeak",1), ("slope",1), ("ca",0), ("thal",2)
        ]
    },
    "diabetes": {
        "name": "Diabetes",
        "model": "models/ft_diabetes.pth",
        "scaler": "scalers/scaler_diabetes.pkl",
        "fields": [
            ("preg",1), ("glucose",120), ("bp",70), ("skin",20),
            ("insulin",80), ("bmi",25), ("dpf",0.5), ("age",30)
        ]
    },
    "liver": {
        "name": "Liver Disease",
        "model": "models/ft_liver.pth",
        "scaler": "scalers/scaler_liver.pkl",
        "fields": [
            ("age",45), ("gender",1), ("tb",1), ("db",0.3),
            ("alkphos",200), ("sgpt",30), ("sgot",30),
            ("tp",6), ("alb",3), ("ag",1)
        ]
    }
}


def get_value(form, key, default=0):
    val = form.get(key)
    return float(val) if val and val.strip() != "" else default



def handle_disease(disease_key):

    config = DISEASE_CONFIG[disease_key]

    if request.method == "POST":

      
        data = [
            get_value(request.form, field, default)
            for field, default in config["fields"]
        ]

        
        pred, prob = predict_disease(
            config["model"],
            config["scaler"],
            data
        )

       
        rec = get_recommendations(config["name"], prob)

        risk = rec["risk_level"]

        insert_record(session["username"], config["name"], pred, prob, risk)
        return render_template(
            "result.html",
            disease=config["name"],
            prediction=pred,
            probability=round(prob * 100, 2),
            rec=rec
        )

    return render_template(f"{disease_key}.html")


# ---------- ROUTES ----------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":

        username = request.form.get("username")
        password = request.form.get("password")

        if not username:
            return "Username missing!"

        username = username.strip()

        conn = get_connection()
        cur = conn.cursor()

    
        if username == "doctor1":
            cur.execute(
                "SELECT * FROM users WHERE username=%s AND password=%s",
                (username, password)
            )
            doctor = cur.fetchone()

            if not doctor:
                return "Invalid Doctor Login"

            session["username"] = username
            session["role"] = "doctor"

            conn.close()
            return redirect("/history")

    
        cur.execute("SELECT * FROM users WHERE username=%s", (username,))
        user = cur.fetchone()

        if not user:
            cur.execute(
                "INSERT INTO users (username, password, role) VALUES (%s, %s, %s)",
                (username, password, "user")
            )
            conn.commit()

        session["username"] = username
        session["role"] = "user"

        conn.close()
        return redirect("/")

    return render_template("login.html")





@app.route("/")
def home():
    if "username" not in session:
        return redirect("/login")

    if session["role"] == "doctor":
         return redirect("/doctor")


    return render_template("index.html")


@app.route("/heart", methods=["GET", "POST"])
def heart():
    if session.get("role") != "user":
        return redirect("/login")
    return handle_disease("heart")


@app.route("/diabetes", methods=["GET", "POST"])
def diabetes():
    if session.get("role") != "user":
        return redirect("/login")
    return handle_disease("diabetes")


@app.route("/liver", methods=["GET", "POST"])
def liver():
    if session.get("role") != "user":
        return redirect("/login")
    return handle_disease("liver")


@app.route("/history")
def history():
    if session.get("role") != "doctor":
        return redirect("/login")

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM history ORDER BY created_at DESC")
    records = cur.fetchall()

    conn.close()

    return render_template("history.html", records=records)





@app.route("/send_message", methods=["POST"])
def send_message():
    if session.get("role") != "doctor":
        return redirect("/login")

    user = request.form["user"]          
    message = request.form["message"]

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    INSERT INTO messages (sender, receiver, message)
    VALUES (%s, %s, %s)""", ("doctor1", user, message))



    conn.commit()
    conn.close()

    return redirect("/history")  

@app.route("/doctor")
def doctor_dashboard():

    if session.get("role") != "doctor":
        return redirect("/login")

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT username FROM users WHERE role='user'")
    users = cur.fetchall()

    conn.close()

    return render_template("doctor_chats.html", users=users)



@app.route('/get_messages')
def get_messages():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM messages ORDER BY created_at DESC")
    messages = cur.fetchall()

    conn.close()
    return jsonify(messages)


@app.route("/messages", methods=["GET", "POST"])
def view_messages():

    if session.get("role") != "user":
        return redirect("/login")

    username = session["username"]

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT message, created_at, sender 
        FROM messages 
        WHERE sender=%s OR receiver=%s
        ORDER BY created_at ASC
    """, (username, username))

    messages = cur.fetchall()

    conn.close()

    return render_template("messages.html", messages=messages)


@app.route("/reply/<user>", methods=["POST"])
def reply(user):

    if "username" not in session:
        return redirect("/login")

    message = request.form["message"]

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO messages (sender, receiver, message)
        VALUES (%s, %s, %s)
    """, (session["username"], user, message))

    conn.commit()
    conn.close()

    if session["role"] == "doctor":
        return redirect(f"/doctor_chat/{user}")
    else:
        return redirect("/messages")


@app.route("/doctor_chat/<user>", methods=["GET", "POST"])
def doctor_chat(user):

    if session.get("role") != "doctor":
        return redirect("/login")

    conn = get_connection()
    cur = conn.cursor()

    if request.method == "POST":
        message = request.form["message"]

        cur.execute("""
            INSERT INTO messages (sender, receiver, message)
            VALUES (%s, %s, %s)
        """, ("doctor1", user, message))

        conn.commit()

    cur.execute("""
        SELECT message, created_at, sender
        FROM messages
        WHERE (sender=%s AND receiver=%s)
           OR (sender=%s AND receiver=%s)
        ORDER BY created_at ASC
    """, ("doctor1", user, user, "doctor1"))

    messages = cur.fetchall()

    conn.close()

    return render_template("doctor_chat.html", messages=messages, user=user)




@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


if __name__ == "__main__":
    app.run(debug=True)