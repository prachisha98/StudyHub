import os
import sqlite3
from datetime import datetime
from flask import Flask, jsonify, request, send_from_directory

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "frontend"))
DB_PATH = os.path.join(BASE_DIR, "study_hub_v3.db")

app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path="")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            subject TEXT NOT NULL,
            due_date TEXT NOT NULL,
            priority TEXT NOT NULL DEFAULT 'Medium',
            completed INTEGER NOT NULL DEFAULT 0,
            is_assignment INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            subject TEXT NOT NULL,
            content TEXT NOT NULL,
            tag TEXT NOT NULL DEFAULT 'Concept',
            updated_at TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS subjects (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            syllabus_done INTEGER NOT NULL DEFAULT 0,
            syllabus_total INTEGER NOT NULL DEFAULT 10,
            classes_attended INTEGER NOT NULL DEFAULT 0,
            classes_total INTEGER NOT NULL DEFAULT 0,
            avg_score INTEGER NOT NULL DEFAULT 75
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS timetable (
            id TEXT PRIMARY KEY,
            time_slot TEXT NOT NULL,
            title TEXT NOT NULL,
            subject TEXT NOT NULL,
            kind TEXT NOT NULL DEFAULT 'Study'
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS exams (
            id TEXT PRIMARY KEY,
            subject TEXT NOT NULL,
            title TEXT NOT NULL,
            exam_date TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS notifications (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            body TEXT NOT NULL,
            category TEXT NOT NULL DEFAULT 'Alert',
            unread INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS statuses (
            id TEXT PRIMARY KEY,
            author TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'Student',
            caption TEXT NOT NULL,
            video_url TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    defaults = [
        ("admin_pin", "1234"),
        ("streak_days", "8"),
        ("daily_goal_minutes", "180"),
        ("focus_minutes_today", "115"),
        ("total_study_hours", "42.5"),
        ("weekly_hours", "3.2,2.8,4.0,3.5,4.2,2.5,3.8"),
        ("department", "B.Sc. Information Technology • Semester IV"),
        ("email", "student@studyhub.edu"),
    ]
    for k, v in defaults:
        cur.execute("INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)", (k, v))

    now = datetime.utcnow().isoformat()

    cur.execute("SELECT COUNT(*) AS cnt FROM tasks")
    if cur.fetchone()["cnt"] == 0:
        seed_tasks = [
            ("tk-1", "JDBC & MySQL Connection Lab Assignment", "Java & DBMS", "2026-11-29", "High", 0, 1, now),
            ("tk-2", "Cloud Cost Optimization Case Study Report", "Cloud Computing", "2026-12-01", "High", 0, 1, now),
            ("tk-3", "Revise OOP Polymorphism & Interfaces", "Object-Oriented Programming", "2026-11-28", "Medium", 1, 0, now),
            ("tk-4", "Solve 15 Graph & Tree Practice Problems", "Data Structures", "2026-11-30", "Medium", 0, 0, now),
            ("tk-5", "Prepare Mini-Project Architecture Diagram", "Software Engineering", "2026-12-03", "Low", 1, 0, now),
        ]
        cur.executemany(
            "INSERT INTO tasks (id, title, subject, due_date, priority, completed, is_assignment, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            seed_tasks,
        )

    cur.execute("SELECT COUNT(*) AS cnt FROM notes")
    if cur.fetchone()["cnt"] == 0:
        seed_notes = [
            ("nt-1", "JDBC 5-Step Connection Flow", "Java & DBMS", "1. Load Driver -> 2. DriverManager.getConnection() -> 3. PreparedStatement -> 4. executeQuery()/executeUpdate() -> 5. Close resources.", "Exam Key", now),
            ("nt-2", "Multi-Cloud Storage Tiers", "Cloud Computing", "Hot tier for frequent access, Cool tier for 30+ days backup, Archive tier for long-term compliance with lowest storage cost.", "Summary", now),
            ("nt-3", "Time Complexity Cheat Sheet", "Data Structures", "Binary Search: O(log n) | Merge Sort: O(n log n) | Hash Table Lookup: O(1) avg | BFS/DFS: O(V + E).", "Formula", now),
        ]
        cur.executemany(
            "INSERT INTO notes (id, title, subject, content, tag, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
            seed_notes,
        )

    cur.execute("SELECT COUNT(*) AS cnt FROM subjects")
    if cur.fetchone()["cnt"] == 0:
        seed_subjects = [
            ("sub-1", "Object-Oriented Programming", 8, 10, 26, 30, 86),
            ("sub-2", "Java & DBMS", 7, 10, 24, 28, 79),
            ("sub-3", "Data Structures", 5, 10, 19, 28, 58),
            ("sub-4", "Cloud Computing", 6, 10, 22, 26, 74),
            ("sub-5", "Discrete Mathematics", 4, 10, 17, 25, 54),
        ]
        cur.executemany(
            "INSERT INTO subjects (id, name, syllabus_done, syllabus_total, classes_attended, classes_total, avg_score) VALUES (?, ?, ?, ?, ?, ?, ?)",
            seed_subjects,
        )

    cur.execute("SELECT COUNT(*) AS cnt FROM timetable")
    if cur.fetchone()["cnt"] == 0:
        seed_tt = [
            ("tt-1", "09:30 AM - 10:30 AM", "OOP Design Patterns Lecture", "Object-Oriented Programming", "Class"),
            ("tt-2", "11:00 AM - 12:00 PM", "DBMS & JDBC Practical Lab", "Java & DBMS", "Class"),
            ("tt-3", "04:30 PM - 05:30 PM", "Data Structures Weak-Topic Drill", "Data Structures", "Study"),
            ("tt-4", "07:30 PM - 08:30 PM", "Cloud Computing Assignment & Notes", "Cloud Computing", "Study"),
        ]
        cur.executemany(
            "INSERT INTO timetable (id, time_slot, title, subject, kind) VALUES (?, ?, ?, ?, ?)",
            seed_tt,
        )

    cur.execute("SELECT COUNT(*) AS cnt FROM exams")
    if cur.fetchone()["cnt"] == 0:
        seed_exams = [
            ("ex-1", "Data Structures", "Mid-Semester Practical & Viva", "2026-12-06"),
            ("ex-2", "Java & DBMS", "End-Semester Theory Exam", "2026-12-14"),
            ("ex-3", "Cloud Computing", "Project Evaluation & Presentation", "2026-12-20"),
        ]
        cur.executemany(
            "INSERT INTO exams (id, subject, title, exam_date) VALUES (?, ?, ?, ?)",
            seed_exams,
        )

    cur.execute("SELECT COUNT(*) AS cnt FROM notifications")
    if cur.fetchone()["cnt"] == 0:
        seed_notif = [
            ("nf-1", "Assignment Deadline Tomorrow", "JDBC & MySQL Connection Lab Assignment is due on 29 Nov.", "Deadline", 1, now),
            ("nf-2", "Attendance Alert: Discrete Mathematics", "Your attendance is 68%. Attend next 3 classes to cross 75%.", "Attendance", 1, now),
            ("nf-3", "8-Day Study Streak Unlocked!", "You hit your daily focus target 8 days in a row.", "Milestone", 0, now),
        ]
        cur.executemany(
            "INSERT INTO notifications (id, title, body, category, unread, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            seed_notif,
        )

    cur.execute("SELECT COUNT(*) AS cnt FROM statuses")
    if cur.fetchone()["cnt"] == 0:
        seed_statuses = [
            (
                "st-1",
                "Study Mentor",
                "Admin",
                "Morning Focus Sprint — Complete your #1 deadline first!",
                "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerBlazes.mp4",
                now,
            ),
            (
                "st-2",
                "Prachi",
                "Student",
                "JDBC Lab & DSA graph revision recap.",
                "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerEscapes.mp4",
                now,
            ),
        ]
        cur.executemany(
            "INSERT INTO statuses (id, author, role, caption, video_url, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            seed_statuses,
        )

    conn.commit()
    conn.close()


@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, PATCH, DELETE, OPTIONS"
    return response


@app.route("/")
def serve_index():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "Smart Study Hub API v3"})


@app.route("/api/auth/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    role = (data.get("role") or "student").strip().lower()
    name = (data.get("name") or "").strip()
    identifier = (data.get("identifier") or "").strip()

    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT value FROM settings WHERE key = 'admin_pin'")
    row = cur.fetchone()
    admin_pin = row["value"] if row else "1234"
    conn.close()

    if role == "admin":
        pin = (data.get("pin") or "").strip()
        if pin != admin_pin:
            return jsonify({"ok": False, "error": "Invalid Admin PIN."}), 401
        return jsonify({
            "ok": True,
            "user": {
                "name": name or "Faculty Admin",
                "identifier": identifier or "ADM-01",
                "role": "admin",
            },
        })

    return jsonify({
        "ok": True,
        "user": {
            "name": name or "Prachi Shah",
            "identifier": identifier or "BSC-IT-204",
            "role": "student",
        },
    })


@app.route("/api/bootstrap", methods=["GET"])
def bootstrap():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("SELECT key, value FROM settings")
    raw_settings = {r["key"]: r["value"] for r in cur.fetchall()}
    raw_settings.pop("admin_pin", None)

    weekly_list = [float(x) for x in raw_settings.get("weekly_hours", "3.2,2.8,4.0,3.5,4.2,2.5,3.8").split(",") if x.strip()]

    cur.execute("SELECT * FROM tasks ORDER BY due_date ASC, created_at DESC")
    tasks = [
        {
            "id": r["id"],
            "title": r["title"],
            "subject": r["subject"],
            "dueDate": r["due_date"],
            "priority": r["priority"],
            "completed": bool(r["completed"]),
            "isAssignment": bool(r["is_assignment"]),
        }
        for r in cur.fetchall()
    ]

    cur.execute("SELECT * FROM notes ORDER BY updated_at DESC")
    notes = [
        {
            "id": r["id"],
            "title": r["title"],
            "subject": r["subject"],
            "content": r["content"],
            "tag": r["tag"],
            "updatedAt": r["updated_at"],
        }
        for r in cur.fetchall()
    ]

    cur.execute("SELECT * FROM subjects")
    subjects = [
        {
            "id": r["id"],
            "name": r["name"],
            "syllabusDone": r["syllabus_done"],
            "syllabusTotal": r["syllabus_total"],
            "classesAttended": r["classes_attended"],
            "classesTotal": r["classes_total"],
            "avgScore": r["avg_score"],
        }
        for r in cur.fetchall()
    ]

    cur.execute("SELECT * FROM timetable")
    timetable = [
        {
            "id": r["id"],
            "timeSlot": r["time_slot"],
            "title": r["title"],
            "subject": r["subject"],
            "kind": r["kind"],
        }
        for r in cur.fetchall()
    ]

    cur.execute("SELECT * FROM exams ORDER BY exam_date ASC")
    exams = [
        {
            "id": r["id"],
            "subject": r["subject"],
            "title": r["title"],
            "examDate": r["exam_date"],
        }
        for r in cur.fetchall()
    ]

    cur.execute("SELECT * FROM notifications ORDER BY created_at DESC")
    notifications = [
        {
            "id": r["id"],
            "title": r["title"],
            "body": r["body"],
            "category": r["category"],
            "unread": bool(r["unread"]),
        }
        for r in cur.fetchall()
    ]

    cur.execute("SELECT * FROM statuses ORDER BY created_at DESC")
    statuses = [
        {
            "id": r["id"],
            "author": r["author"],
            "role": r["role"],
            "caption": r["caption"],
            "videoUrl": r["video_url"],
        }
        for r in cur.fetchall()
    ]

    conn.close()
    return jsonify({
        "settings": {
            "streakDays": int(raw_settings.get("streak_days", "8") or 8),
            "dailyGoalMinutes": int(raw_settings.get("daily_goal_minutes", "180") or 180),
            "focusMinutesToday": int(raw_settings.get("focus_minutes_today", "115") or 115),
            "totalStudyHours": float(raw_settings.get("total_study_hours", "42.5") or 42.5),
            "weeklyHours": weekly_list,
            "department": raw_settings.get("department", "B.Sc. Information Technology • Semester IV"),
            "email": raw_settings.get("email", "student@studyhub.edu"),
        },
        "tasks": tasks,
        "notes": notes,
        "subjects": subjects,
        "timetable": timetable,
        "exams": exams,
        "notifications": notifications,
        "statuses": statuses,
    })


@app.route("/api/tasks", methods=["POST"])
def create_task():
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    if not title:
        return jsonify({"error": "Task title is required."}), 400
    task_id = f"tk-{int(datetime.utcnow().timestamp() * 1000)}"
    subject = (data.get("subject") or "General").strip()
    due_date = (data.get("dueDate") or datetime.utcnow().strftime("%Y-%m-%d")).strip()
    priority = (data.get("priority") or "Medium").strip()
    is_assignment = 1 if data.get("isAssignment") else 0
    now = datetime.utcnow().isoformat()

    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO tasks (id, title, subject, due_date, priority, completed, is_assignment, created_at) VALUES (?, ?, ?, ?, ?, 0, ?, ?)",
        (task_id, title, subject, due_date, priority, is_assignment, now),
    )
    conn.commit()
    conn.close()
    return jsonify({
        "id": task_id,
        "title": title,
        "subject": subject,
        "dueDate": due_date,
        "priority": priority,
        "completed": False,
        "isAssignment": bool(is_assignment),
    }), 201


@app.route("/api/tasks/<task_id>", methods=["PATCH", "DELETE"])
def modify_task(task_id):
    conn = get_db()
    cur = conn.cursor()
    if request.method == "DELETE":
        cur.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        conn.commit()
        conn.close()
        return jsonify({"deleted": True, "id": task_id})

    data = request.get_json(silent=True) or {}
    completed = 1 if data.get("completed") else 0
    cur.execute("UPDATE tasks SET completed = ? WHERE id = ?", (completed, task_id))
    conn.commit()
    conn.close()
    return jsonify({"id": task_id, "completed": bool(completed)})


@app.route("/api/notes", methods=["POST"])
def create_note():
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    content = (data.get("content") or "").strip()
    if not title or not content:
        return jsonify({"error": "Title and note content are required."}), 400
    note_id = f"nt-{int(datetime.utcnow().timestamp() * 1000)}"
    subject = (data.get("subject") or "General").strip()
    tag = (data.get("tag") or "Concept").strip()
    now = datetime.utcnow().isoformat()

    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO notes (id, title, subject, content, tag, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
        (note_id, title, subject, content, tag, now),
    )
    conn.commit()
    conn.close()
    return jsonify({
        "id": note_id,
        "title": title,
        "subject": subject,
        "content": content,
        "tag": tag,
        "updatedAt": now,
    }), 201


@app.route("/api/notes/<note_id>", methods=["DELETE"])
def delete_note(note_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM notes WHERE id = ?", (note_id,))
    conn.commit()
    conn.close()
    return jsonify({"deleted": True, "id": note_id})


@app.route("/api/subjects/<sub_id>", methods=["PATCH"])
def update_subject(sub_id):
    data = request.get_json(silent=True) or {}
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM subjects WHERE id = ?", (sub_id,))
    row = cur.fetchone()
    if not row:
        conn.close()
        return jsonify({"error": "Subject not found."}), 404

    syllabus_done = int(data.get("syllabusDone", row["syllabus_done"]))
    syllabus_total = int(data.get("syllabusTotal", row["syllabus_total"]))
    classes_attended = int(data.get("classesAttended", row["classes_attended"]))
    classes_total = int(data.get("classesTotal", row["classes_total"]))
    avg_score = int(data.get("avgScore", row["avg_score"]))

    cur.execute(
        """
        UPDATE subjects
        SET syllabus_done = ?, syllabus_total = ?, classes_attended = ?, classes_total = ?, avg_score = ?
        WHERE id = ?
        """,
        (syllabus_done, syllabus_total, classes_attended, classes_total, avg_score, sub_id),
    )
    conn.commit()
    conn.close()
    return jsonify({
        "id": sub_id,
        "name": row["name"],
        "syllabusDone": syllabus_done,
        "syllabusTotal": syllabus_total,
        "classesAttended": classes_attended,
        "classesTotal": classes_total,
        "avgScore": avg_score,
    })


@app.route("/api/timetable", methods=["POST"])
def add_timetable():
    data = request.get_json(silent=True) or {}
    time_slot = (data.get("timeSlot") or "").strip()
    title = (data.get("title") or "").strip()
    if not time_slot or not title:
        return jsonify({"error": "Time slot and title are required."}), 400
    tt_id = f"tt-{int(datetime.utcnow().timestamp() * 1000)}"
    subject = (data.get("subject") or "General").strip()
    kind = (data.get("kind") or "Study").strip()

    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO timetable (id, time_slot, title, subject, kind) VALUES (?, ?, ?, ?, ?)",
        (tt_id, time_slot, title, subject, kind),
    )
    conn.commit()
    conn.close()
    return jsonify({"id": tt_id, "timeSlot": time_slot, "title": title, "subject": subject, "kind": kind}), 201


@app.route("/api/focus/log", methods=["POST"])
def log_focus():
    data = request.get_json(silent=True) or {}
    minutes = max(1, int(data.get("minutes") or 25))
    conn = get_db()
    cur = conn.cursor()

    cur.execute("SELECT value FROM settings WHERE key = 'focus_minutes_today'")
    today_mins = int((cur.fetchone()["value"] or 0)) + minutes
    cur.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('focus_minutes_today', ?)", (str(today_mins),))

    cur.execute("SELECT value FROM settings WHERE key = 'total_study_hours'")
    total_hrs = round(float((cur.fetchone()["value"] or 0)) + (minutes / 60.0), 1)
    cur.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('total_study_hours', ?)", (str(total_hrs),))

    conn.commit()
    conn.close()
    return jsonify({"ok": True, "focusMinutesToday": today_mins, "totalStudyHours": total_hrs})


@app.route("/api/settings/goal", methods=["PUT"])
def update_goal():
    data = request.get_json(silent=True) or {}
    goal = max(30, int(data.get("dailyGoalMinutes") or 180))
    conn = get_db()
    cur = conn.cursor()
    cur.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('daily_goal_minutes', ?)", (str(goal),))
    conn.commit()
    conn.close()
    return jsonify({"ok": True, "dailyGoalMinutes": goal})


@app.route("/api/notifications/read-all", methods=["POST"])
def read_all_notifications():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("UPDATE notifications SET unread = 0")
    conn.commit()
    conn.close()
    return jsonify({"ok": True})


@app.route("/api/statuses", methods=["POST"])
def create_status():
    data = request.get_json(silent=True) or {}
    caption = (data.get("caption") or "").strip()
    video_url = (data.get("videoUrl") or "").strip()
    if not caption or not video_url:
        return jsonify({"error": "Caption and video URL are required."}), 400
    st_id = f"st-{int(datetime.utcnow().timestamp() * 1000)}"
    author = (data.get("author") or "Student").strip()
    role = (data.get("role") or "Student").strip()
    now = datetime.utcnow().isoformat()

    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO statuses (id, author, role, caption, video_url, created_at) VALUES (?, ?, ?, ?, ?, ?)",
        (st_id, author, role, caption, video_url, now),
    )
    conn.commit()
    conn.close()
    return jsonify({"id": st_id, "author": author, "role": role, "caption": caption, "videoUrl": video_url}), 201


@app.route("/api/statuses/<status_id>", methods=["DELETE"])
def delete_status(status_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM statuses WHERE id = ?", (status_id,))
    conn.commit()
    conn.close()
    return jsonify({"deleted": True, "id": status_id})


init_db()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
