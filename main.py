
from flask import Flask, render_template, request, redirect, url_for, session
import dbconnection

app = Flask(__name__)
app.secret_key = "contact_manager_secret_key"


# Home page
@app.route("/")
def home():
    return redirect(url_for("login"))


# User Registration
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]

        db = dbconnection.get_connection()

        if db is None:
            return "Database connection failed"

        cursor = db.cursor()

        try:
            query = """
            INSERT INTO users (username, email, password)
            VALUES (%s, %s, %s)
            """

            cursor.execute(query, (username, email, password))
            db.commit()

        except Exception as error:
            db.rollback()
            return "Registration failed: " + str(error)

        finally:
            cursor.close()
            db.close()

        return redirect(url_for("login"))

    return render_template("register.html")


# User Login
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        db = dbconnection.get_connection()

        if db is None:
            return "Database connection failed"

        cursor = db.cursor(dictionary=True)

        query = """
        SELECT * FROM users
        WHERE email = %s AND password = %s
        """

        cursor.execute(query, (email, password))
        user = cursor.fetchone()

        cursor.close()
        db.close()

        if user:
            session["user_id"] = user["user_id"]
            session["username"] = user["username"]

            return redirect(url_for("dashboard"))

        return "Invalid email or password"

    return render_template("login.html")


# Dashboard
@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect(url_for("login"))

    return render_template(
        "dashboard.html",
        username=session["username"]
    )


# Add Contact
@app.route("/add_contact", methods=["GET", "POST"])
def add_contact():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":

        name = request.form["name"]
        phone = request.form["phone"]
        email = request.form["email"]
        college = request.form["college"]

        db = dbconnection.get_connection()

        if db is None:
            return "Database connection failed"

        cursor = db.cursor()

        query = """
        INSERT INTO contacts (user_id, name, phone, email, college)
        VALUES (%s, %s, %s, %s, %s)
        """

        cursor.execute(
            query,
            (session["user_id"], name, phone, email, college)
        )

        db.commit()
        cursor.close()
        db.close()

        return redirect(url_for("contacts"))

    return render_template("add_contact.html")


# View Contacts
@app.route("/contacts")
def contacts():

    if "user_id" not in session:
        return redirect(url_for("login"))

    db = dbconnection.get_connection()

    if db is None:
        return "Database connection failed"

    cursor = db.cursor(dictionary=True)

    query = """
    SELECT * FROM contacts
    WHERE user_id = %s
    """

    cursor.execute(query, (session["user_id"],))
    all_contacts = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template(
        "contacts.html",
        contacts=all_contacts
    )


# Edit Contact
@app.route("/edit_contact/<int:contact_id>", methods=["GET", "POST"])
def edit_contact(contact_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    db = dbconnection.get_connection()

    if db is None:
        return "Database connection failed"

    cursor = db.cursor(dictionary=True)

    if request.method == "POST":

        name = request.form["name"]
        phone = request.form["phone"]
        email = request.form["email"]
        college = request.form["college"]

        query = """
        UPDATE contacts
        SET name = %s, phone = %s, email = %s, college = %s
        WHERE contact_id = %s AND user_id = %s
        """

        cursor.execute(
            query,
            (
                name, phone, email, college,
                contact_id, session["user_id"]
            )
        )

        db.commit()
        cursor.close()
        db.close()

        return redirect(url_for("contacts"))

    query = """
    SELECT * FROM contacts
    WHERE contact_id = %s AND user_id = %s
    """

    cursor.execute(query, (contact_id, session["user_id"]))
    contact = cursor.fetchone()

    cursor.close()
    db.close()

    if contact is None:
        return "Contact not found"

    return render_template("edit_contact.html", contact=contact)


# Delete Contact
@app.route("/delete_contact/<int:contact_id>")
def delete_contact(contact_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    db = dbconnection.get_connection()

    if db is None:
        return "Database connection failed"

    cursor = db.cursor()

    query = """
    DELETE FROM contacts
    WHERE contact_id = %s AND user_id = %s
    """

    cursor.execute(query, (contact_id, session["user_id"]))

    db.commit()
    cursor.close()
    db.close()

    return redirect(url_for("contacts"))


# Logout
@app.route("/logout")
def logout():

    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)
