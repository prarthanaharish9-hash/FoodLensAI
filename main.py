from datetime import date, datetime, timedelta
import json
import os
import sqlite3
import uuid

from flask import Flask, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename

from ai_predictor import predictor
from food_data import (
    FOOD_DATABASE,
    PORTION_MULTIPLIERS,
    calculate_nutrition,
    get_sorted_foods,
)

app = Flask(__name__)
app.secret_key = os.environ.get(
    "FOODLENS_SECRET_KEY", "foodlens-ai-dev-secret-key"
)

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
MEAL_TYPES = ["Breakfast", "Lunch", "Dinner", "Snacks"]


# Database Connection
def get_db():
    conn = sqlite3.connect("foodlens.db")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# Create / Upgrade Database Tables Safely
def create_table():
    conn = get_db()

    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
        """
    )

    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS nutrition_goals (
            user_id INTEGER PRIMARY KEY,
            daily_calories INTEGER NOT NULL DEFAULT 2000,
            protein_goal REAL NOT NULL DEFAULT 60.0,
            carbs_goal REAL NOT NULL DEFAULT 250.0,
            fat_goal REAL NOT NULL DEFAULT 65.0,
            weight_goal TEXT DEFAULT '',
            updated_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """
    )

    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS meal_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            meal_type TEXT NOT NULL,
            food_key TEXT NOT NULL,
            food_name TEXT NOT NULL,
            portion TEXT NOT NULL,
            serving_grams REAL NOT NULL,
            calories INTEGER NOT NULL,
            protein REAL NOT NULL,
            carbs REAL NOT NULL,
            fat REAL NOT NULL,
            fiber REAL NOT NULL DEFAULT 0,
            sugar REAL NOT NULL DEFAULT 0,
            ai_confidence REAL,
            image_filename TEXT DEFAULT '',
            log_date TEXT NOT NULL,
            log_time TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """
    )

    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS water_goals (
            user_id INTEGER PRIMARY KEY,
            daily_goal_ml INTEGER NOT NULL DEFAULT 2500,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """
    )

    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS water_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            amount_ml INTEGER NOT NULL,
            log_date TEXT NOT NULL,
            log_time TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """
    )

    conn.commit()
    conn.close()


def _get_user_water_goal(conn, user_id):
    row = conn.execute(
        "SELECT daily_goal_ml FROM water_goals WHERE user_id = ?", (user_id,)
    ).fetchone()
    return int(row["daily_goal_ml"]) if row else 2500


def _build_water_stats(conn, user_id):
    today_str = date.today().isoformat()
    daily_goal_ml = _get_user_water_goal(conn, user_id)

    today_rows = conn.execute(
        """
        SELECT * FROM water_logs
        WHERE user_id = ? AND log_date = ?
        ORDER BY id DESC
        """,
        (user_id, today_str),
    ).fetchall()

    today_total_ml = sum(int(r["amount_ml"]) for r in today_rows)
    remaining_ml = max(daily_goal_ml - today_total_ml, 0)
    progress_pct = min(round((today_total_ml / max(daily_goal_ml, 1)) * 100, 1), 100.0)
    goal_reached = today_total_ml >= daily_goal_ml

    start_day = date.today() - timedelta(days=6)
    week_rows = conn.execute(
        """
        SELECT log_date, SUM(amount_ml) AS total_ml
        FROM water_logs
        WHERE user_id = ? AND log_date >= ?
        GROUP BY log_date
        """,
        (user_id, start_day.isoformat()),
    ).fetchall()
    day_map = {r["log_date"]: int(r["total_ml"] or 0) for r in week_rows}

    weekly_labels = []
    weekly_ml = []
    for offset in range(7):
        d = start_day + timedelta(days=offset)
        d_str = d.isoformat()
        weekly_labels.append(d.strftime("%a %d"))
        weekly_ml.append(day_map.get(d_str, 0))

    history_rows = conn.execute(
        """
        SELECT log_date, SUM(amount_ml) AS total_ml, COUNT(*) AS entries_count
        FROM water_logs
        WHERE user_id = ?
        GROUP BY log_date
        ORDER BY log_date DESC
        LIMIT 30
        """,
        (user_id,),
    ).fetchall()

    return {
        "daily_goal_ml": daily_goal_ml,
        "today_total_ml": today_total_ml,
        "remaining_ml": remaining_ml,
        "progress_pct": progress_pct,
        "goal_reached": goal_reached,
        "today_entries": [dict(r) for r in today_rows],
        "daily_history": [dict(r) for r in history_rows],
        "weekly_labels": weekly_labels,
        "weekly_ml": weekly_ml,
    }


def _get_user_goals(conn, user_id):
    row = conn.execute(
        "SELECT * FROM nutrition_goals WHERE user_id = ?", (user_id,)
    ).fetchone()
    if row:
        return dict(row)
    return {
        "user_id": user_id,
        "daily_calories": 2000,
        "protein_goal": 60.0,
        "carbs_goal": 250.0,
        "fat_goal": 65.0,
        "weight_goal": "",
    }


def _build_dashboard_stats(conn, user_id):
    today_str = date.today().isoformat()
    goals = _get_user_goals(conn, user_id)

    today_rows = conn.execute(
        """
        SELECT * FROM meal_logs
        WHERE user_id = ? AND log_date = ?
        ORDER BY id DESC
        """,
        (user_id, today_str),
    ).fetchall()

    totals = {
        "calories": sum(r["calories"] for r in today_rows),
        "protein": round(sum(r["protein"] for r in today_rows), 1),
        "carbs": round(sum(r["carbs"] for r in today_rows), 1),
        "fat": round(sum(r["fat"] for r in today_rows), 1),
        "fiber": round(sum(r["fiber"] for r in today_rows), 1),
        "sugar": round(sum(r["sugar"] for r in today_rows), 1),
    }

    meal_breakdown = {m: 0 for m in MEAL_TYPES}
    for r in today_rows:
        if r["meal_type"] in meal_breakdown:
            meal_breakdown[r["meal_type"]] += r["calories"]

    cal_goal = max(int(goals["daily_calories"]), 1)
    cal_pct = min(round((totals["calories"] / cal_goal) * 100, 1), 100.0)
    remaining_cal = goals["daily_calories"] - totals["calories"]

    pro_pct = min(round((totals["protein"] / max(goals["protein_goal"], 1)) * 100, 1), 100.0)
    carb_pct = min(round((totals["carbs"] / max(goals["carbs_goal"], 1)) * 100, 1), 100.0)
    fat_pct = min(round((totals["fat"] / max(goals["fat_goal"], 1)) * 100, 1), 100.0)

    # Last 7 days calorie trend
    weekly_labels = []
    weekly_calories = []
    start_day = date.today() - timedelta(days=6)
    day_rows = conn.execute(
        """
        SELECT log_date, SUM(calories) AS total_cal
        FROM meal_logs
        WHERE user_id = ? AND log_date >= ?
        GROUP BY log_date
        """,
        (user_id, start_day.isoformat()),
    ).fetchall()
    day_map = {r["log_date"]: r["total_cal"] for r in day_rows}

    for offset in range(7):
        d = start_day + timedelta(days=offset)
        d_str = d.isoformat()
        weekly_labels.append(d.strftime("%a %d"))
        weekly_calories.append(int(day_map.get(d_str, 0) or 0))

    return {
        "goals": goals,
        "totals": totals,
        "meal_breakdown": meal_breakdown,
        "cal_pct": cal_pct,
        "over_goal": totals["calories"] > goals["daily_calories"],
        "remaining_cal": remaining_cal,
        "pro_pct": pro_pct,
        "carb_pct": carb_pct,
        "fat_pct": fat_pct,
        "recent_meals": [dict(r) for r in today_rows[:6]],
        "weekly_labels": weekly_labels,
        "weekly_calories": weekly_calories,
    }


# Login Page
@app.route("/")
def login():
    if session.get("user_id"):
        return redirect(url_for("dashboard"))
    return render_template("login.html")


# Login Function
@app.route("/login", methods=["POST"])
def login_user():
    email = (request.form.get("email") or "").strip().lower()
    password = request.form.get("password") or ""

    if not email or not password:
        return render_template(
            "login.html", error="Please enter both email and password."
        )

    conn = get_db()
    user = conn.execute(
        "SELECT * FROM users WHERE LOWER(email) = ?", (email,)
    ).fetchone()
    conn.close()

    if user and check_password_hash(user["password"], password):
        session["user_id"] = user["id"]
        session["user_name"] = user["name"]
        return redirect(url_for("dashboard"))

    return render_template(
        "login.html",
        error="Invalid email or password. Please check your details or sign up.",
    )


# Signup Page
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""

        if not name or not email or not password:
            return render_template(
                "signup.html", error="All fields are required."
            )

        hashed_password = generate_password_hash(password)

        conn = get_db()
        try:
            conn.execute(
                """
                INSERT INTO users (name, email, password)
                VALUES (?, ?, ?)
                """,
                (name, email, hashed_password),
            )
            conn.commit()
            return render_template(
                "login.html",
                success="Account created successfully! Please login.",
            )
        except sqlite3.IntegrityError:
            return render_template(
                "signup.html",
                error="This email is already registered. Please login.",
            )
        finally:
            conn.close()

    return render_template("signup.html")


@app.route("/dashboard")
def dashboard():
    user_id = session.get("user_id")
    user_name = session.get("user_name")
    msg = request.args.get("msg", "")

    if user_id:
        conn = get_db()
        stats = _build_dashboard_stats(conn, user_id)
        water_stats = _build_water_stats(conn, user_id)
        conn.close()
    else:
        stats = {
            "goals": {
                "daily_calories": 2000,
                "protein_goal": 60.0,
                "carbs_goal": 250.0,
                "fat_goal": 65.0,
                "weight_goal": "",
            },
            "totals": {
                "calories": 0,
                "protein": 0.0,
                "carbs": 0.0,
                "fat": 0.0,
                "fiber": 0.0,
                "sugar": 0.0,
            },
            "meal_breakdown": {m: 0 for m in MEAL_TYPES},
            "cal_pct": 0.0,
            "over_goal": False,
            "remaining_cal": 2000,
            "pro_pct": 0.0,
            "carb_pct": 0.0,
            "fat_pct": 0.0,
            "recent_meals": [],
            "weekly_labels": [
                (date.today() - timedelta(days=i)).strftime("%a %d")
                for i in range(6, -1, -1)
            ],
            "weekly_calories": [0, 0, 0, 0, 0, 0, 0],
        }
        water_stats = {
            "daily_goal_ml": 2500,
            "today_total_ml": 0,
            "remaining_ml": 2500,
            "progress_pct": 0.0,
            "goal_reached": False,
        }

    return render_template(
        "dashboard.html",
        user_name=user_name,
        is_logged_in=bool(user_id),
        stats=stats,
        water_stats=water_stats,
        meal_types=MEAL_TYPES,
        success_msg=msg,
    )


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


def _parse_custom_grams(raw_value: str):
    """Parse optional custom gram weight; returns (float_or_None, error_str_or_None)."""
    raw_value = (raw_value or "").strip()
    if not raw_value:
        return None, None
    try:
        grams = float(raw_value)
    except ValueError:
        return None, "Custom weight must be a valid number in grams."
    if grams <= 0 or grams > 5000:
        return None, "Please enter a realistic weight between 1g and 5000g."
    return grams, None


# Scan Food Page and Image Upload
@app.route("/scan", methods=["GET", "POST"])
def scan():
    foods_list = get_sorted_foods()
    mode = (request.args.get("mode") or "").strip().lower()
    context = {
        "foods": foods_list,
        "portions": PORTION_MULTIPLIERS,
        "meal_types": MEAL_TYPES,
        "selected_portion": "medium",
        "custom_grams": "",
        "image_uploaded": False,
        "result_ready": False,
        "multi_mode": False,
        "check_freshness": mode == "freshness",
        "freshness_result": None,
        "freshness_result_json": "",
        "multi_nutrition": [],
        "is_logged_in": bool(session.get("user_id")),
    }

    if request.method == "GET":
        return render_template("scan.html", **context)

    image = request.files.get("food_image")
    selected_food = (request.form.get("selected_food") or "").strip()
    portion = (request.form.get("portion") or "medium").strip().lower()
    raw_custom_grams = request.form.get("custom_grams", "")
    multi_mode = request.form.get("multi_mode") == "on"
    check_freshness = request.form.get("check_freshness") == "on"
    existing_filename = secure_filename(
        os.path.basename(request.form.get("image_filename") or "")
    )
    raw_top_predictions = request.form.get("top_predictions_json", "")
    raw_freshness = request.form.get("freshness_result_json", "")
    ai_food_name = request.form.get("ai_food_name", "")
    ai_confidence = request.form.get("ai_confidence", "")
    model_used = request.form.get("model_used", "")
    is_uncertain = request.form.get("is_uncertain") == "true"

    custom_grams, grams_error = _parse_custom_grams(raw_custom_grams)
    if grams_error:
        context["error"] = grams_error
        return render_template("scan.html", **context)

    top_predictions = []
    if raw_top_predictions:
        try:
            top_predictions = json.loads(raw_top_predictions)
        except json.JSONDecodeError:
            top_predictions = []

    freshness_result = None
    if raw_freshness:
        try:
            freshness_result = json.loads(raw_freshness)
        except json.JSONDecodeError:
            freshness_result = None

    multi_nutrition = []

    # --------------------------------
    # STEP 1: New Image Upload + AI Prediction
    # --------------------------------
    if image and image.filename:
        orig_name = secure_filename(image.filename)
        _, ext = os.path.splitext(orig_name.lower())
        if not orig_name or ext not in ALLOWED_EXTENSIONS:
            context["error"] = (
                "Please upload a valid image file (JPG, JPEG, PNG, WEBP, or BMP)."
            )
            return render_template("scan.html", **context)

        upload_folder = os.path.join(app.static_folder, "uploads")
        os.makedirs(upload_folder, exist_ok=True)

        unique_filename = f"{uuid.uuid4().hex[:10]}_{orig_name}"
        image_path = os.path.join(upload_folder, unique_filename)
        image.save(image_path)

        try:
            if multi_mode:
                pred_result = predictor.predict_multi_food(image_path)
            else:
                pred_result = predictor.predict(image_path, top_k=3)
        except Exception:
            if os.path.exists(image_path):
                os.remove(image_path)
            context["error"] = (
                "Could not read the uploaded image. Please try another food photo."
            )
            return render_template("scan.html", **context)

        top_predictions = pred_result["top_predictions"]
        best_food_key = pred_result["best_food_key"]
        ai_food_name = pred_result["best_name"]
        ai_confidence = pred_result["best_confidence"]
        model_used = pred_result["model_used"]
        is_uncertain = pred_result["is_uncertain"]
        existing_filename = unique_filename
        selected_food = "" if is_uncertain else best_food_key

        if multi_mode and not is_uncertain:
            for item in pred_result.get("multi_items", []):
                fk = item.get("food_key")
                if fk and fk in FOOD_DATABASE and item.get("confidence", 0.0) >= 35.0:
                    item_nutri = calculate_nutrition(fk, portion=portion)
                    item_nutri["confidence"] = item["confidence"]
                    multi_nutrition.append(item_nutri)

        if check_freshness:
            freshness_result = predictor.predict_freshness(image_path)

    # --------------------------------
    # STEP 2: Manual Selection / Portion Update
    # --------------------------------
    elif not selected_food and not existing_filename:
        context["error"] = "Please upload a food image or select a food item."
        return render_template("scan.html", **context)

    if selected_food and selected_food in FOOD_DATABASE:
        nutrition = calculate_nutrition(
            selected_food, portion=portion, custom_grams=custom_grams
        )
        # User explicitly confirmed or selected a valid food
        if not (image and image.filename):
            is_uncertain = False
    elif ai_food_name or existing_filename:
        nutrition = calculate_nutrition("")
    else:
        context["error"] = "Please select a valid food from the list."
        return render_template("scan.html", **context)

    upload_exists = bool(
        existing_filename
        and os.path.exists(
            os.path.join(app.static_folder, "uploads", existing_filename)
        )
    )

    nutrition_available = bool(nutrition.get("food_key"))

    context.update(
        {
            "image_uploaded": upload_exists,
            "result_ready": True,
            "nutrition_available": nutrition_available,
            "image_filename": existing_filename if upload_exists else "",
            "selected_food_key": selected_food,
            "selected_portion": portion if portion in PORTION_MULTIPLIERS else "medium",
            "custom_grams": raw_custom_grams.strip(),
            "top_predictions": top_predictions,
            "top_predictions_json": json.dumps(top_predictions),
            "ai_food_name": ai_food_name,
            "ai_confidence": ai_confidence,
            "model_used": model_used,
            "is_uncertain": is_uncertain,
            "nutrition": nutrition,
            "multi_mode": multi_mode,
            "multi_nutrition": multi_nutrition,
            "check_freshness": check_freshness,
            "freshness_result": freshness_result,
            "freshness_result_json": json.dumps(freshness_result) if freshness_result else "",
            "food_name": nutrition["food_name"],
            "calories": nutrition["calories"],
            "benefits": nutrition["benefits"],
        }
    )

    return render_template("scan.html", **context)


@app.route("/save_meal", methods=["POST"])
def save_meal():
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("login"))

    meal_type = (request.form.get("meal_type") or "Lunch").strip()
    if meal_type not in MEAL_TYPES:
        meal_type = "Lunch"

    food_key = (request.form.get("food_key") or "").strip()
    portion = (request.form.get("portion") or "medium").strip().lower()
    raw_custom_grams = request.form.get("custom_grams", "")
    image_filename = secure_filename(
        os.path.basename(request.form.get("image_filename") or "")
    )
    raw_conf = request.form.get("ai_confidence", "")

    if food_key not in FOOD_DATABASE:
        return redirect(url_for("scan"))

    custom_grams, grams_err = _parse_custom_grams(raw_custom_grams)
    if grams_err:
        custom_grams = None

    nutri = calculate_nutrition(
        food_key, portion=portion, custom_grams=custom_grams
    )
    try:
        conf_val = float(raw_conf) if raw_conf != "" else None
    except ValueError:
        conf_val = None

    now = datetime.now()
    conn = get_db()
    conn.execute(
        """
        INSERT INTO meal_logs (
            user_id, meal_type, food_key, food_name, portion, serving_grams,
            calories, protein, carbs, fat, fiber, sugar,
            ai_confidence, image_filename, log_date, log_time, created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            user_id,
            meal_type,
            nutri["food_key"],
            nutri["food_name"],
            nutri["portion"],
            nutri["serving_grams"],
            nutri["calories"],
            nutri["protein"],
            nutri["carbs"],
            nutri["fat"],
            nutri["fiber"],
            nutri["sugar"],
            conf_val,
            image_filename,
            now.strftime("%Y-%m-%d"),
            now.strftime("%I:%M %p"),
            now.isoformat(timespec="seconds"),
        ),
    )
    conn.commit()
    conn.close()

    return redirect(
        url_for("dashboard", msg=f"Saved {nutri['food_name']} to {meal_type}!")
    )


@app.route("/history")
def history():
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("login"))

    period = request.args.get("period", "today").lower()
    today = date.today()
    if period == "week":
        start_date = (today - timedelta(days=6)).isoformat()
    elif period == "month":
        start_date = (today - timedelta(days=29)).isoformat()
    else:
        period = "today"
        start_date = today.isoformat()

    conn = get_db()
    rows = conn.execute(
        """
        SELECT * FROM meal_logs
        WHERE user_id = ? AND log_date >= ?
        ORDER BY log_date DESC, id DESC
        """,
        (user_id, start_date),
    ).fetchall()
    stats = _build_dashboard_stats(conn, user_id)
    conn.close()

    entries = [dict(r) for r in rows]
    summary = {
        "calories": sum(e["calories"] for e in entries),
        "protein": round(sum(e["protein"] for e in entries), 1),
        "carbs": round(sum(e["carbs"] for e in entries), 1),
        "fat": round(sum(e["fat"] for e in entries), 1),
        "fiber": round(sum(e["fiber"] for e in entries), 1),
        "sugar": round(sum(e["sugar"] for e in entries), 1),
        "count": len(entries),
    }

    return render_template(
        "history.html",
        entries=entries,
        summary=summary,
        period=period,
        stats=stats,
        user_name=session.get("user_name"),
    )


@app.route("/delete_meal/<int:meal_id>", methods=["POST"])
def delete_meal(meal_id):
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("login"))

    conn = get_db()
    conn.execute(
        "DELETE FROM meal_logs WHERE id = ? AND user_id = ?",
        (meal_id, user_id),
    )
    conn.commit()
    conn.close()
    return redirect(request.referrer or url_for("history"))


@app.route("/goals", methods=["GET", "POST"])
def goals():
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("login"))

    conn = get_db()
    error = None
    success = None

    if request.method == "POST":
        try:
            daily_cal = int(request.form.get("daily_calories", 2000))
            protein_goal = float(request.form.get("protein_goal", 60))
            carbs_goal = float(request.form.get("carbs_goal", 250))
            fat_goal = float(request.form.get("fat_goal", 65))
            weight_goal = (request.form.get("weight_goal") or "").strip()[:80]

            if daily_cal < 800 or daily_cal > 6000:
                error = "Daily calorie goal must be between 800 and 6000 kcal."
            elif protein_goal <= 0 or carbs_goal <= 0 or fat_goal <= 0:
                error = "Macro goals must be positive numbers."
            else:
                conn.execute(
                    """
                    INSERT INTO nutrition_goals (
                        user_id, daily_calories, protein_goal, carbs_goal, fat_goal, weight_goal, updated_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(user_id) DO UPDATE SET
                        daily_calories = excluded.daily_calories,
                        protein_goal = excluded.protein_goal,
                        carbs_goal = excluded.carbs_goal,
                        fat_goal = excluded.fat_goal,
                        weight_goal = excluded.weight_goal,
                        updated_at = excluded.updated_at
                    """,
                    (
                        user_id,
                        daily_cal,
                        protein_goal,
                        carbs_goal,
                        fat_goal,
                        weight_goal,
                        datetime.now().isoformat(timespec="seconds"),
                    ),
                )
                conn.commit()
                success = "Nutrition goals updated successfully!"
        except ValueError:
            error = "Please enter valid numbers for your nutrition goals."

    stats = _build_dashboard_stats(conn, user_id)
    conn.close()

    return render_template(
        "goals.html",
        goals=stats["goals"],
        stats=stats,
        error=error,
        success=success,
        user_name=session.get("user_name"),
    )


@app.route("/compare", methods=["GET", "POST"])
def compare():
    foods_list = get_sorted_foods()
    if request.method == "POST":
        food1_key = (request.form.get("food1") or "").strip()
        food2_key = (request.form.get("food2") or "").strip()
        compare_mode = (request.form.get("compare_mode") or "per_100g").strip().lower()
    else:
        food1_key = (request.args.get("food1") or "").strip()
        food2_key = (request.args.get("food2") or "").strip()
        compare_mode = (request.args.get("compare_mode") or "per_100g").strip().lower()

    if compare_mode not in {"per_100g", "small", "medium", "large"}:
        compare_mode = "per_100g"

    error = None
    nutri1 = None
    nutri2 = None
    comparison_rows = []
    highlights = []

    has_submission = request.method == "POST" or bool(food1_key or food2_key)
    if has_submission:
        if not food1_key or not food2_key:
            error = "Please select two foods to compare."
        elif food1_key not in FOOD_DATABASE or food2_key not in FOOD_DATABASE:
            error = "One or both selected foods were not found in the nutrition database."
        else:
            if compare_mode == "per_100g":
                nutri1 = calculate_nutrition(food1_key, custom_grams=100)
                nutri2 = calculate_nutrition(food2_key, custom_grams=100)
            else:
                nutri1 = calculate_nutrition(food1_key, portion=compare_mode)
                nutri2 = calculate_nutrition(food2_key, portion=compare_mode)

            metrics = [
                ("Calories", "calories", "kcal", "lower"),
                ("Protein", "protein", "g", "higher"),
                ("Carbohydrates", "carbs", "g", "neutral"),
                ("Fat", "fat", "g", "lower"),
                ("Fiber", "fiber", "g", "higher"),
                ("Sugar", "sugar", "g", "lower"),
            ]

            for label, field, unit, pref in metrics:
                v1 = nutri1[field]
                v2 = nutri2[field]
                diff = round(abs(v1 - v2), 1)
                if diff == 0:
                    note = "Equal"
                elif v1 > v2:
                    note = f"{nutri1['food_name']} has {diff} {unit} more"
                else:
                    note = f"{nutri2['food_name']} has {diff} {unit} more"

                comparison_rows.append(
                    {
                        "label": label,
                        "unit": unit,
                        "v1": v1,
                        "v2": v2,
                        "note": note,
                        "pref": pref,
                        "winner": 1 if (pref == "higher" and v1 > v2) or (pref == "lower" and v1 < v2) else (2 if (pref == "higher" and v2 > v1) or (pref == "lower" and v2 < v1) else 0),
                    }
                )

            if nutri1["calories"] != nutri2["calories"]:
                low_name = nutri1["food_name"] if nutri1["calories"] < nutri2["calories"] else nutri2["food_name"]
                highlights.append(f"Lower Calories: {low_name} ({abs(nutri1['calories'] - nutri2['calories'])} kcal less)")
            if nutri1["protein"] != nutri2["protein"]:
                high_pro = nutri1["food_name"] if nutri1["protein"] > nutri2["protein"] else nutri2["food_name"]
                highlights.append(f"Higher Protein: {high_pro} (+{round(abs(nutri1['protein'] - nutri2['protein']), 1)} g)")
            if nutri1["fiber"] != nutri2["fiber"]:
                high_fib = nutri1["food_name"] if nutri1["fiber"] > nutri2["fiber"] else nutri2["food_name"]
                highlights.append(f"Higher Fiber: {high_fib} (+{round(abs(nutri1['fiber'] - nutri2['fiber']), 1)} g)")
            if nutri1["sugar"] != nutri2["sugar"]:
                low_sug = nutri1["food_name"] if nutri1["sugar"] < nutri2["sugar"] else nutri2["food_name"]
                highlights.append(f"Lower Sugar: {low_sug} (-{round(abs(nutri1['sugar'] - nutri2['sugar']), 1)} g)")

    return render_template(
        "compare.html",
        foods=foods_list,
        portions=PORTION_MULTIPLIERS,
        food1_key=food1_key,
        food2_key=food2_key,
        compare_mode=compare_mode,
        nutri1=nutri1,
        nutri2=nutri2,
        comparison_rows=comparison_rows,
        highlights=highlights,
        error=error,
        is_logged_in=bool(session.get("user_id")),
    )


@app.route("/water", methods=["GET", "POST"])
def water():
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("login"))

    conn = get_db()
    error = None
    success = request.args.get("msg", "")

    if request.method == "POST":
        action = (request.form.get("action") or "add_water").strip()

        if action == "update_goal":
            raw_goal = (request.form.get("daily_goal_ml") or "").strip()
            try:
                goal_ml = int(raw_goal)
                if goal_ml < 500 or goal_ml > 10000:
                    error = "Daily water goal must be between 500 ml and 10000 ml."
                else:
                    conn.execute(
                        """
                        INSERT INTO water_goals (user_id, daily_goal_ml, updated_at)
                        VALUES (?, ?, ?)
                        ON CONFLICT(user_id) DO UPDATE SET
                            daily_goal_ml = excluded.daily_goal_ml,
                            updated_at = excluded.updated_at
                        """,
                        (
                            user_id,
                            goal_ml,
                            datetime.now().isoformat(timespec="seconds"),
                        ),
                    )
                    conn.commit()
                    conn.close()
                    return redirect(
                        url_for(
                            "water",
                            msg=f"Daily water goal updated to {goal_ml} ml!",
                        )
                    )
            except ValueError:
                error = "Daily water goal must be a valid whole number in ml."
        else:
            raw_amount = (request.form.get("amount_ml") or "").strip()
            try:
                amount_ml = int(raw_amount)
                if amount_ml < 10 or amount_ml > 5000:
                    error = "Water amount must be between 10 ml and 5000 ml."
                else:
                    now = datetime.now()
                    conn.execute(
                        """
                        INSERT INTO water_logs (
                            user_id, amount_ml, log_date, log_time, created_at
                        )
                        VALUES (?, ?, ?, ?, ?)
                        """,
                        (
                            user_id,
                            amount_ml,
                            now.strftime("%Y-%m-%d"),
                            now.strftime("%I:%M %p"),
                            now.isoformat(timespec="seconds"),
                        ),
                    )
                    conn.commit()
                    conn.close()
                    return redirect(
                        url_for("water", msg=f"Added {amount_ml} ml of water!")
                    )
            except ValueError:
                error = "Please enter a valid whole number in ml (10 to 5000)."

    water_stats = _build_water_stats(conn, user_id)
    conn.close()

    return render_template(
        "water.html",
        water=water_stats,
        error=error,
        success=success,
        user_name=session.get("user_name"),
    )


@app.route("/delete_water/<int:log_id>", methods=["POST"])
def delete_water(log_id):
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("login"))

    conn = get_db()
    cursor = conn.execute(
        "DELETE FROM water_logs WHERE id = ? AND user_id = ?",
        (log_id, user_id),
    )
    conn.commit()
    conn.close()

    msg = "Water entry deleted." if cursor.rowcount > 0 else ""
    return redirect(url_for("water", msg=msg) if msg else url_for("water"))


# Run Application
if __name__ == "__main__":
    create_table()
    app.run(debug=True, use_reloader=False)
