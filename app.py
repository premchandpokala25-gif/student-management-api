import os
import sys
import datetime

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_mail import Mail
from dotenv import load_dotenv


# =========================================================
# LOAD ENVIRONMENT VARIABLES
# =========================================================

base_dir = os.path.abspath(os.path.dirname(__file__))

load_dotenv(
    os.path.join(base_dir, ".env")
)


# =========================================================
# ADD BASE DIRECTORY TO SYSTEM PATH
# =========================================================

if base_dir not in sys.path:
    sys.path.insert(0, base_dir)


# =========================================================
# AVOID CIRCULAR IMPORTS
# =========================================================

sys.modules["app"] = sys.modules[__name__]


# =========================================================
# DATABASE CONFIGURATION
# =========================================================

database_path = os.getenv(
    "DATABASE_FILE",
    "students.db"
)

if not os.path.isabs(database_path):
    database_path = os.path.join(
        base_dir,
        database_path
    )


# =========================================================
# FLASK APP INITIALIZATION
# =========================================================

app = Flask(
    __name__,
    static_folder="static",
    template_folder="templates"
)


# =========================================================
# SECRET KEY
# =========================================================

app.config["SECRET_KEY"] = os.getenv(
    "SECRET_KEY",
    "dev-key-for-student-management-123"
)


# =========================================================
# DATABASE CONFIGURATION
# =========================================================

app.config["SQLALCHEMY_DATABASE_URI"] = (
    f"sqlite:///{database_path}"
)

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False


# =========================================================
# SMTP / GMAIL CONFIGURATION
# =========================================================

app.config["MAIL_SERVER"] = os.getenv(
    "SMTP_SERVER",
    "smtp.gmail.com"
).strip()

app.config["MAIL_PORT"] = int(
    os.getenv(
        "SMTP_PORT",
        "587"
    )
)

app.config["MAIL_USE_TLS"] = True
app.config["MAIL_USE_SSL"] = False

app.config["MAIL_USERNAME"] = os.getenv(
    "SMTP_USERNAME",
    ""
).strip()

app.config["MAIL_PASSWORD"] = os.getenv(
    "SMTP_PASSWORD",
    ""
).strip().replace(" ", "")

app.config["MAIL_DEFAULT_SENDER"] = (
    app.config["MAIL_USERNAME"]
)


# =========================================================
# INITIALIZE EXTENSIONS
# =========================================================

db = SQLAlchemy(app)

mail = Mail(app)


# =========================================================
# FLASK LOGIN CONFIGURATION
# =========================================================

login_manager = LoginManager()

login_manager.login_view = "login"

login_manager.init_app(app)


# =========================================================
# IMPORT MODELS
# =========================================================

from models import (
    User,
    Student,
    Mark,
    Attendance,
    Feedback
)


# =========================================================
# USER LOADER
# =========================================================

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# =========================================================
# IMPORT ROUTES
# =========================================================

from routes import *


# =========================================================
# DATABASE AUTO-SEEDING
# =========================================================

with app.app_context():

    db.create_all()


    # =====================================================
    # SEED DEFAULT ADMINISTRATOR
    # =====================================================

    if not User.query.first():

        print(
            "Seeding default admin user account..."
        )

        admin = User(
            username="admin",
            email="admin@studenthub.com",
            is_verified=True,
            leetcode_id="admin_coder",
            hackerearth_id="admin_coder",
            other_id="admin_github"
        )

        admin.set_password("admin123")

        db.session.add(admin)

        db.session.commit()


    # =====================================================
    # SEED DEFAULT STUDENTS
    # =====================================================

    if not Student.query.first():

        print(
            "Seeding default student performance rosters..."
        )

        default_students = [

            {
                "name": "John Doe",
                "email": "john.doe@studenthub.com",
                "course": "Computer Science",
                "leetcode": "john_doe",
                "hackerearth": "john_doe",

                "marks": [
                    ("Advanced Python", 96),
                    ("Database Management", 90),
                    ("Software Architecture", 92)
                ],

                "attendance": [
                    "Present",
                    "Present",
                    "Present",
                    "Late",
                    "Present",
                    "Present",
                    "Absent",
                    "Present",
                    "Present",
                    "Present"
                ]
            },

            {
                "name": "Jane Smith",
                "email": "jane.smith@studenthub.com",
                "course": "Information Technology",
                "leetcode": "jane_smith",
                "hackerearth": "jane_smith",

                "marks": [
                    ("Advanced Python", 85),
                    ("Database Management", 94),
                    ("Software Architecture", 88)
                ],

                "attendance": [
                    "Present",
                    "Present",
                    "Present",
                    "Present",
                    "Present",
                    "Present",
                    "Late",
                    "Present",
                    "Present",
                    "Present"
                ]
            },

            {
                "name": "Alex Johnson",
                "email": "alex.johnson@studenthub.com",
                "course": "Software Engineering",
                "leetcode": "alex_j",
                "hackerearth": "alex_j",

                "marks": [
                    ("Advanced Python", 72),
                    ("Database Management", 80),
                    ("Software Architecture", 74)
                ],

                "attendance": [
                    "Present",
                    "Late",
                    "Present",
                    "Present",
                    "Absent",
                    "Present",
                    "Present",
                    "Present",
                    "Present",
                    "Present"
                ]
            },

            {
                "name": "Sam Wilson",
                "email": "sam.wilson@studenthub.com",
                "course": "Cybersecurity",
                "leetcode": "sam_w",
                "hackerearth": "sam_w",

                "marks": [
                    ("Advanced Python", 45),
                    ("Database Management", 40),
                    ("Software Architecture", 50)
                ],

                "attendance": [
                    "Absent",
                    "Absent",
                    "Present",
                    "Present",
                    "Present",
                    "Present",
                    "Present",
                    "Present",
                    "Late",
                    "Present"
                ]
            }
        ]


        # =================================================
        # CREATE STUDENTS
        # =================================================

        today = datetime.date.today()

        for s_data in default_students:

            student = Student(
                name=s_data["name"],
                email=s_data["email"],
                course=s_data["course"],
                leetcode_id=s_data["leetcode"],
                hackerearth_id=s_data["hackerearth"]
            )

            db.session.add(student)

            # Commit to generate student ID
            db.session.commit()


            # =============================================
            # ADD MARKS
            # =============================================

            for subject, score in s_data["marks"]:

                mark = Mark(
                    student_id=student.id,
                    subject=subject,
                    score=score
                )

                db.session.add(mark)


            # =============================================
            # ADD ATTENDANCE
            # =============================================

            for idx, status in enumerate(
                s_data["attendance"]
            ):

                date_str = (
                    today -
                    datetime.timedelta(days=idx)
                ).strftime("%Y-%m-%d")


                attendance = Attendance(
                    student_id=student.id,
                    date=date_str,
                    status=status
                )

                db.session.add(attendance)


        # Commit all marks and attendance
        db.session.commit()

        print(
            "Database seeding completed successfully."
        )


# =========================================================
# RUN APPLICATION
# =========================================================

if __name__ == "__main__":

    app.run(
        debug=True,
        host="0.0.0.0",
        port=int(
            os.getenv(
                "PORT",
                5000
            )
        )
    )
