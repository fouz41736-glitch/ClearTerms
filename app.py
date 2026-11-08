from flask import Flask, render_template, request
import PyPDF2
from docx import Document
import sqlite3
from database import create_database
create_database()
from flask import redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash
app = Flask(__name__)
app.secret_key = "clearterms-local-dev-key-2026"

# ==========================================
# HOME PAGE
# ==========================================

@app.route("/")
def home():
    if "user_id" not in session:
        return redirect(url_for("login"))

    return render_template("index.html")


# ==========================================
# ANALYZE PAGE
# ==========================================

@app.route("/analyze", methods=["GET", "POST"])
def analyze():

    result = None
    risk_class = None

    high_risks = []
    medium_risks = []
    good_practices = []

    high_count = 0
    medium_count = 0
    good_count = 0

    if request.method == "POST":

        # Get pasted text
        policy_text = request.form.get("policy", "")

        # Get uploaded file
        policy_file = request.files.get("policy_file")


        # ==========================================
        # READ PDF
        # ==========================================

        if policy_file and policy_file.filename.lower().endswith(".pdf"):

            try:
                pdf_reader = PyPDF2.PdfReader(policy_file)

                policy_text = ""

                for page in pdf_reader.pages:
                    policy_text += page.extract_text() or ""

            except Exception:
                result = "Could not read the PDF file."
                risk_class = "Medium"


        # ==========================================
        # READ DOCX
        # ==========================================

        elif policy_file and policy_file.filename.lower().endswith(".docx"):

            try:
                doc = Document(policy_file)

                policy_text = ""

                for paragraph in doc.paragraphs:
                    policy_text += paragraph.text + "\n"

            except Exception:
                result = "Could not read the DOCX file."
                risk_class = "Medium"


        # Convert text to lowercase
        text = policy_text.lower()


        # ==========================================
        # HIGH RISK
        # ==========================================

        # Camera / Photos
        if (
            "camera" in text
            or "photos" in text
            or "photo library" in text
            or "images" in text
        ):
            high_risks.append(
                "📷 Photo or camera access detected — تم اكتشاف الوصول إلى الصور أو الكاميرا"
            )


        # Location
        if (
            "location" in text
            or "gps" in text
            or "precise location" in text
            or "geolocation" in text
        ):
            high_risks.append(
                "📍 Location tracking detected — تم اكتشاف تتبع الموقع"
            )


        # Microphone
        if (
            "microphone" in text
            or "audio recording" in text
            or "record audio" in text
        ):
            high_risks.append(
                "🎙️ Microphone access detected — تم اكتشاف الوصول إلى الميكروفون"
            )


        # Payment Information
        if (
            "payment information" in text
            or "credit card" in text
            or "bank information" in text
            or "billing information" in text
        ):
            high_risks.append(
                "💳 Payment information detected — تم اكتشاف معلومات الدفع"
            )


        # Contacts
        if (
            "contacts" in text
            or "address book" in text
            or "contact list" in text
        ):
            high_risks.append(
                "👥 Contacts access detected — تم اكتشاف الوصول إلى جهات الاتصال"
            )


        # ==========================================
        # MEDIUM RISK
        # ==========================================

        # Third-party sharing
        if (
            "third party" in text
            or "third-party" in text
            or "service providers" in text
        ):
            medium_risks.append(
                "🤝 Third-party data sharing detected — تم اكتشاف مشاركة البيانات مع أطراف ثالثة"
            )


        # Cookies
        if (
            "cookie" in text
            or "cookies" in text
        ):
            medium_risks.append(
                "🍪 Cookies usage detected — تم اكتشاف استخدام ملفات تعريف الارتباط"
            )


        # Advertising / Tracking
        if (
            "advertising" in text
            or "advertisement" in text
            or "tracking" in text
            or "targeted ads" in text
            or "personalized ads" in text
        ):
            medium_risks.append(
                "📊 Advertising or tracking detected — تم اكتشاف الإعلانات أو تتبع نشاط المستخدم"
            )


        # Data Retention
        if (
            "data retention" in text
            or "retain your data" in text
            or "retain information" in text
            or "retain personal data" in text
        ):
            medium_risks.append(
                "🗄️ Data retention detected — تم اكتشاف الاحتفاظ ببيانات المستخدم"
            )


        # Personal Data Collection
        if (
            "collect personal" in text
            or "personal information" in text
            or "personal data" in text
        ):
            medium_risks.append(
                "📥 Personal data collection detected — تم اكتشاف جمع البيانات الشخصية"
            )


        # ==========================================
        # GOOD PRIVACY PRACTICES
        # ==========================================

        # Account Deletion
        if (
            "delete account" in text
            or "delete your account" in text
            or "account deletion" in text
            or "close your account" in text
        ):
            good_practices.append(
                "🗑️ Account deletion option available — يتوفر خيار حذف الحساب"
            )


        # Data Deletion
        if (
            "delete your data" in text
            or "request deletion" in text
            or "right to deletion" in text
            or "erase your data" in text
        ):
            good_practices.append(
                "✅ Data deletion option available — يتوفر خيار حذف البيانات"
            )


        # User Consent
        if (
            "your consent" in text
            or "with your consent" in text
            or "user consent" in text
        ):
            good_practices.append(
                "✅ User consent is mentioned — تم ذكر موافقة المستخدم"
            )


        # ==========================================
        # COUNTS
        # ==========================================

        high_count = len(high_risks)
        medium_count = len(medium_risks)
        good_count = len(good_practices)


        # ==========================================
        # OVERALL RISK LEVEL
        # ==========================================

        if high_count > 0:
            risk_class = "High"

        elif medium_count > 0:
            risk_class = "Medium"

        else:
            risk_class = "Low"


        # ==========================================
        # BUILD RESULT
        # ==========================================

        result_parts = []


        if high_risks:

            result_parts.append(
                "<strong>🔴 High Risk Findings — المخاطر العالية</strong><br>"
                + "<br>".join(high_risks)
            )


        if medium_risks:

            result_parts.append(
                "<strong>🟠 Medium Risk Findings</strong><br>"
                + "<br>".join(medium_risks)
            )


        if good_practices:

            result_parts.append(
                "<strong>🟢 Good Privacy Practices — الممارسات الجيدة لحماية الخصوصية</strong><br>"
                + "<br>".join(good_practices)
            )


        if not high_risks and not medium_risks:

            result_parts.insert(
                0,
                "<strong>✅ No major privacy risks were detected.</strong>"
            )


        # Empty document
        if not text.strip():

            result = (
                "Please paste a privacy policy or upload a PDF/DOCX file."
            )

            risk_class = "Medium"

        else:

            result = "<br><br>".join(result_parts)


    if request.method == "POST" and result and policy_text.strip() and "user_id" in session:
        connection = sqlite3.connect("clearterms.db")
        cursor = connection.cursor()

        cursor.execute(
            "INSERT INTO history (user_id, risk_level, result) VALUES (?, ?, ?)",
            (session["user_id"], risk_class, result)
        )

        connection.commit()
        connection.close()
   
    # ==========================================
    # SEND RESULTS TO ANALYZE.HTML
    # ==========================================

    return render_template(
        "analyze.html",
        result=result,
        risk_class=risk_class,
        high_count=high_count,
        medium_count=medium_count,
        good_count=good_count
    )


# ==========================================
# ABOUT PAGE
# ==========================================

@app.route("/about")
def about():
    return render_template("about.html")


# ==========================================
# RUN APPLICATION
# ==========================================
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        connection = sqlite3.connect("clearterms.db")
        connection.row_factory = sqlite3.Row
        cursor = connection.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,)
        )

        user = cursor.fetchone()
        connection.close()

        if user and check_password_hash(user["password"], password):
            session.permanent = False
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            return redirect(url_for("home"))

        return "Invalid email or password."

    return render_template("login.html")

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        password = request.form.get("password")
        confirm_password = request.form.get("confirm_password")

        if not name or not email or not password or not confirm_password:
            return "Please fill in all fields."

        if password != confirm_password:
            return "Passwords do not match."

        connection = sqlite3.connect("clearterms.db")
        cursor = connection.cursor()

        hashed_password = generate_password_hash(password)

        try:
            cursor.execute(
                "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
                (name, email, hashed_password)
            )
            connection.commit()
            return redirect(url_for("login"))

        except sqlite3.IntegrityError:
            return "This email is already registered."

        finally:
            connection.close()

    return render_template("signup.html")

@app.route("/history")
def history():
    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = sqlite3.connect("clearterms.db")
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM history WHERE user_id = ? ORDER BY created_at DESC, id DESC",
        (session["user_id"],)
    )

    analyses = cursor.fetchall()
    connection.close()

    return render_template("history.html", analyses=analyses)


if __name__ == "__main__":
    app.run(debug=True)
