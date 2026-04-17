from flask import Flask, render_template, request, redirect, session
from database import get_connection, init_db

app = Flask(__name__)
app.secret_key = "nutrition_secret_key"

# INIT DATABASE
init_db()


# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_connection()
        cur = conn.cursor()

        cur.execute("SELECT * FROM users WHERE username=? AND password=?",
                    (username, password))
        user = cur.fetchone()

        conn.close()

        if user:
            session["user"] = username
            return redirect("/")
        else:
            return "Invalid credentials"

    return render_template("login.html")


# ---------------- REGISTER ----------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_connection()
        cur = conn.cursor()

        try:
            cur.execute("INSERT INTO users (username, password) VALUES (?, ?)",
                        (username, password))
            conn.commit()
        except:
            return "User already exists"

        conn.close()

        return redirect("/login")

    return render_template("register.html")


# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/login")


# ---------------- DASHBOARD ----------------
@app.route("/", methods=["GET", "POST"])
def dashboard():
    if "user" not in session:
        return redirect("/login")

    user = session["user"]

    foods = [
        {"name": "Idli", "calories": 70},
        {"name": "Dosa", "calories": 120},
        {"name": "Rice", "calories": 200},
        {"name": "Banana", "calories": 100}
    ]

    conn = get_connection()
    cur = conn.cursor()

    # ---------------- ADD FOOD ----------------
    if request.method == "POST":
        if "delete_index" in request.form:
            meal_id = request.form["delete_index"]
            cur.execute("DELETE FROM meals WHERE id=? AND username=?",
                        (meal_id, user))
        else:
            food_name = request.form["food"]
            qty = int(request.form["qty"])

            food = next((f for f in foods if f["name"] == food_name), None)

            if food:
                calories = food["calories"] * qty

                cur.execute("""
                INSERT INTO meals (username, food, qty, calories, date)
                VALUES (?, ?, ?, ?, ?)
                """, (user, food_name, qty, calories, "today"))

        conn.commit()
        return redirect("/")

    # ---------------- LOAD MEALS ----------------
    cur.execute("SELECT * FROM meals WHERE username=?", (user,))
    rows = cur.fetchall()
    meals = [dict(row) for row in rows]

    # ---------------- TOTAL CALORIES ----------------
    total = sum(m["calories"] for m in meals)
    goal = 2000

    percent = (total / goal) * 100
    if percent > 100:
        percent = 100

    # ---------------- GRAPH DATA ----------------
    history = {}
    for m in meals:
        day = m.get("date", "today")
        history[day] = history.get(day, 0) + m["calories"]

    labels = list(history.keys())
    values = list(history.values())

    if not labels:
        labels = ["No Data"]
        values = [0]

    # ---------------- AI SUGGESTION ----------------
    if total < 1200:
        suggestion = "⚠ Low calories - add healthy food"
    elif total <= 2000:
        suggestion = "👍 Good balance - keep it up"
    else:
        suggestion = "🚨 High calories - reduce junk food"

    conn.close()

    return render_template(
        "dashboard.html",
        user=user,
        foods=foods,
        meals=meals,
        total=total,
        goal=goal,
        percent=percent,
        labels=labels,
        values=values,
        suggestion=suggestion
    )


if __name__ == "__main__":
    app.run(debug=True)