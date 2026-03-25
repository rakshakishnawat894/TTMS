from flask import Flask, request, render_template, redirect, url_for, flash, session
import mysql
from db_connection import get_db_connection
from flask import jsonify
from datetime import datetime
from werkzeug.security import check_password_hash, generate_password_hash



app = Flask(__name__)
app.secret_key = "your_secret_key_here"
# ---------------- Home ----------------
@app.route("/")
def home():
    return render_template("user/home.html")
@app.route("/about")
def about():
    return render_template("user/about.html")

@app.route("/manali")
def manali():
    return render_template("user/manali.html")

@app.route("/dubai")
def dubai():
    return render_template("user/dubai.html")

@app.route("/jaipur")
def jaipur():
    return render_template("user/jaipur.html")

@app.route("/banff")
def banff():
    return render_template("user/banff.html")

@app.route("/phuket")
def phuket():
    return render_template("user/phuket.html")

@app.route("/bali")
def bali():
    return render_template("user/bali.html")



@app.route("/switzerland")
def switzerland():
    return render_template("user/switzerland.html")

@app.route("/service")
def service():
    return render_template("user/service.html")

@app.route("/tours")
def tours():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM packages")
    packages = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("user/tours.html", packages=packages)

# ---------------- Booking Route ----------------

@app.route("/booking", methods=["GET", "POST"])
def booking():

    # ---------- GET ----------
    if request.method == "GET":

        if "user_id" not in session:
            return redirect(url_for("login"))

        package_name = request.args.get("package")
        package_id = request.args.get("package_id")

        if not package_name or not package_id:
            return redirect("/tours")

        return render_template(
            "user/booking.html",
            package=package_name,
            package_id=package_id
        )

    # ---------- POST ----------
    try:
        if "user_id" not in session:
            return jsonify({"success": False, "error": "Login required"}), 401

        user_id = session["user_id"]

        package_id = request.form.get("package_id")
        package_name = request.form.get("package")
        booking_date = request.form.get("booking_date")
        name = request.form.get("name")
        email = request.form.get("email")
        phone = request.form.get("phone")
        guests = request.form.get("guests")
        requests_text = request.form.get("requests")

        if not all([package_id, package_name, booking_date, name, email, phone, guests]):
            return jsonify({"success": False, "error": "All fields are required"}), 400

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
    INSERT INTO bookings
    (user_id, package_id, package_name, booking_date, name, email, phone, guests, requests)
    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
""", (
    user_id,
    package_id,
    package_name,
    booking_date,
    name,
    email,
    phone,
    guests,
    requests_text
))

        conn.commit()
        cursor.close()
        conn.close()

        return jsonify({"success": True})

    except Exception as e:
        print("Booking Error:", e)
        return jsonify({"success": False, "error": "Server error"}), 500




@app.route("/legal")
def legal():
    return render_template("user/legal.html")


# Route to render contact page
@app.route("/contact")
def contact():
    return render_template("user/contact.html")

@app.route("/submit_enquiry", methods=["POST"])
def submit_enquiry():
    name = request.form.get("name")
    email = request.form.get("email")
    phone = request.form.get("phone")
    message = request.form.get("message")

    # Validate required fields
    if not name or not email or not message:
        flash("Please fill in all required fields", "error")
        return redirect(url_for("contact"))

    # Insert into database or send email
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO enquiries (name, email, phone, message, created_at) VALUES (%s, %s, %s, %s, %s)",
        (name, email, phone, message, datetime.now())
    )
    conn.commit()
    cursor.close()
    conn.close()

    flash("Thank you! Your enquiry has been submitted.", "success")
    return redirect(url_for("contact"))
    


# login page
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True, buffered=True)

        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()

        cursor.close()
        conn.close()

        # ❌ USER NOT REGISTERED
        if not user:
            flash("You are not registered. Please register first.", "error")
            return redirect(url_for("register"))

        # ❌ PASSWORD INCORRECT
        if not check_password_hash(user["password"], password):
            flash("Incorrect password. Please try again.", "error")
            return redirect(url_for("login"))

        # ✅ LOGIN SUCCESS
        session["user_id"] = user["user_id"]
        session["user_name"] = user["name"]
        session["role"] = "user"

        flash(f"Welcome, {user['name']}!", "success")
        return redirect(url_for("home"))

    return render_template("user/login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        data = request.form
        hashed_password = generate_password_hash(data["password"])

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (name, email, password, contact, address) VALUES (%s,%s,%s,%s,%s)",
            (data["name"], data["email"], hashed_password, data["contact"], data["address"])
        )
        conn.commit()
        cursor.close()
        conn.close()

        flash("Registered successfully! Please login.", "success")
        return redirect(url_for("login"))

    return render_template("user/register.html")

@app.context_processor
def inject_booking_count():
    if "user_id" not in session:
        return dict(cart_count=0)

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT COUNT(*) FROM bookings WHERE user_id = %s",
        (session["user_id"],)
    )
    count = cursor.fetchone()[0]
    cursor.close()
    conn.close()

    return dict(cart_count=count)

@app.route("/my-bookings")
def my_bookings():

    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT 
            booking_id,
            package_name,
            booking_date,
            guests,
            created_at
        FROM bookings
        WHERE user_id = %s
        ORDER BY created_at DESC
    """, (session["user_id"],))

    bookings = cursor.fetchall()
    cursor.close()
    conn.close()

    return render_template("user/my_booking.html", bookings=bookings)

@app.route("/cancel-booking/<int:booking_id>")
def cancel_booking(booking_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM bookings
        WHERE booking_id = %s AND user_id = %s
    """, (booking_id, session["user_id"]))

    conn.commit()
    cursor.close()
    conn.close()

    flash("Booking cancelled successfully", "success")
    return redirect(url_for("my_bookings"))



# ---------------- Admin Login ----------------
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            "SELECT admin_id, username, email, password FROM admin WHERE email = %s",
            (email,)
        )
        admin = cursor.fetchone()

        cursor.close()
        conn.close()

        if admin and check_password_hash(admin['password'], password):
            session['admin_id'] = admin['admin_id']
            session['admin_name'] = admin['username']
            flash("Welcome Admin!", "success")
            return redirect(url_for('admin_dashboard'))
        else:
            flash("Invalid admin credentials", "error")
            return redirect(url_for('admin_login'))

    return render_template("admin/admin_login.html")

# ---------------- ADMIN DASHBOARD ----------------
@app.route('/admin/dashboard')
def admin_dashboard():
    if 'admin_id' not in session:
        return redirect(url_for('admin_login'))

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM users")
    users = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM bookings")
    bookings = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM packages")
    packages = cursor.fetchone()[0]

    stats = {
        "Users": users,
        "Bookings": bookings,
        "Packages": packages
    }

    cursor.close()
    conn.close()

    return render_template("admin/admin_dashboard.html", stats=stats)


# ---------------- ADD PACKAGE ----------------
@app.route('/admin/add_package', methods=["GET", "POST"])
def add_package():
    if "admin_id" not in session:
        flash("Please login first", "error")
        return redirect(url_for("admin_login"))

    if request.method == "POST":
        name = request.form.get("name")
        description = request.form.get("description")
        price = request.form.get("price")
        duration = request.form.get("duration")
        location = request.form.get("location")
        guest_type = request.form.get("guest_type")
        image = request.form.get("image")

        if not all([name, description, price, duration, location, guest_type]):
            flash("All required fields must be filled", "error")
            return redirect(url_for("add_package"))

        try:
            conn = get_db_connection()
            cursor = conn.cursor()

            cursor.execute("""
    INSERT INTO packages
    (name, description, price, duration, location, guest_type, image, admin_id)
    VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
""", (
    name,
    description,
    price,
    duration,
    location,
    guest_type,
    image,
    session["admin_id"]
))
            conn.commit()
            cursor.close()
            conn.close()

            flash("Package added successfully!", "success")
            return redirect(url_for("manage_packages"))

        except Exception as e:
            print("Add Package Error:", e)
            flash("Something went wrong. Try again.", "error")
            return redirect(url_for("add_package"))

    return render_template("admin/admin_package.html")


# ---------------- MANAGE PACKAGES ----------------
@app.route('/admin/manage_packages')
def manage_packages():
    if "admin_id" not in session:
        flash("Please login first", "error")
        return redirect(url_for("admin_login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM packages")
    packages = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("admin/manage_packages.html", packages=packages)

# ---------------- DELETE PACKAGE ----------------
@app.route('/admin/delete_package/<int:package_id>', methods=['POST'])
def delete_package(package_id):
    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        # 🔹 Step 1: delete dependent records
        cursor.execute("DELETE FROM bookings WHERE package_id = %s", (package_id,))

        # 🔹 Step 2: delete the package
        cursor.execute("DELETE FROM packages WHERE package_id = %s", (package_id,))

        conn.commit()
        flash("Package deleted successfully!", "success")

    except Exception as e:
        conn.rollback()
        print("Delete Error:", e)
        flash("Cannot delete package. It is being used.", "error")

    finally:
        cursor.close()
        conn.close()

    return redirect(url_for("manage_packages"))


# ---------------- VIEW BOOKINGS ----------------
@app.route('/admin/bookings')
def view_bookings():
    if "admin_id" not in session:
        flash("Please login first", "error")
        return redirect(url_for("admin_login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM bookings")
    bookings = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("admin/view_booking.html", bookings=bookings)


# ---------------- VIEW ENQUIRIES ----------------
@app.route('/admin/enquiries')
def view_enquiries():
    if "admin_id" not in session:
        flash("Please login first", "error")
        return redirect(url_for("admin_login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM enquiries")
    enquiries = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("admin/view_enquires.html", enquiries=enquiries)



# ---------------- ADMIN LOGOUT ----------------
@app.route("/admin/logout")
def admin_logout():
    session.pop("admin_id", None)
    flash("Logged out successfully!", "success")
    return redirect(url_for("admin_login"))



if __name__ == "__main__":
    app.run(debug=True)
