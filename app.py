from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    send_from_directory
)

import sqlite3
import os
import re

app = Flask(__name__)

# -------------------------------
# Configuration
# -------------------------------

UPLOAD_FOLDER = "uploads"

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Create uploads folder if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# -------------------------------
# Database Connection
# -------------------------------

def get_connection():

    connection = sqlite3.connect("aries.db")

    connection.row_factory = sqlite3.Row

    return connection


# -------------------------------
# Home Page
# -------------------------------

@app.route("/")
def home():

    return render_template("index.html")


# -------------------------------
# Upload Observation
# -------------------------------

@app.route("/upload", methods=["GET", "POST"])
def upload():

    if request.method == "POST":

        object_name = request.form["object"].strip()

        observation_date = request.form["date"]

        observation_time = request.form["time"]

        observer = request.form["observer"].strip()

        # Validate Observer Name (Only alphabets and spaces)
        if not re.fullmatch(r"[A-Za-z ]+", observer):
            return (
                "<h3>Invalid Observer Name!</h3>"
                "<p>Observer name should contain only alphabets and spaces.</p>"
                "<a href='/upload'>Go Back</a>"
            )

        telescope = request.form["telescope"].strip()

        location = request.form["location"].strip()

        description = request.form["description"].strip()

        image = request.files["image"]

        filename = ""

        if image and image.filename != "":

            filename = image.filename

            image.save(
                os.path.join(
                    app.config["UPLOAD_FOLDER"],
                    filename
                )
            )

        connection = get_connection()

        cursor = connection.cursor()

        cursor.execute(
    """
    INSERT INTO observations
    (
        object_name,
        observation_date,
        observation_time,
        observer,
        telescope,
        location,
        description,
        image_filename
    )

    VALUES
    (?, ?, ?, ?, ?, ?, ?, ?)
    """,
    (
        object_name,
        observation_date,
        observation_time,
        observer,
        telescope,
        location,
        description,
        filename
    )
)

        connection.commit()

        connection.close()

        return redirect(url_for("archive"))

    return render_template("upload.html")


# -------------------------------
# Archive Page
# -------------------------------

@app.route("/archive")
def archive():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM observations
        ORDER BY id DESC
    """)

    observations = cursor.fetchall()

    connection.close()

    return render_template(
        "archive.html",
        observations=observations
    )


# -------------------------------
# Observation Details
# -------------------------------

@app.route("/observation/<int:id>")
def observation(id):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT *
        FROM observations
        WHERE id = ?
        """,
        (id,)
    )

    observation = cursor.fetchone()

    connection.close()

    if observation is None:

        return "Observation not found."

    return render_template(
        "observation.html",
        observation=observation
    )
# -------------------------------
# Display Uploaded Images
# -------------------------------

@app.route("/uploads/<filename>")
def uploaded_file(filename):

    return send_from_directory(
        app.config["UPLOAD_FOLDER"],
        filename
    )


# -------------------------------
# Search Observation
# -------------------------------

@app.route("/search", methods=["GET", "POST"])
def search():

    connection = get_connection()

    cursor = connection.cursor()

    observations = []

    if request.method == "POST":

        keyword = request.form["search"]

        cursor.execute(
            """
            SELECT *
            FROM observations
            WHERE object_name LIKE ?
            OR telescope LIKE ?
            ORDER BY id DESC
            """,
            (
                "%" + keyword + "%",
                "%" + keyword + "%"
            )
        )

        observations = cursor.fetchall()

    connection.close()

    return render_template(
        "search.html",
        observations=observations
    )


# -------------------------------
# About Page
# -------------------------------

@app.route("/about")
def about():

    return render_template("about.html")


# -------------------------------
# Delete Observation
# -------------------------------

@app.route("/delete/<int:id>")
def delete_observation(id):

    connection = get_connection()

    cursor = connection.cursor()

    # Get image filename before deleting
    cursor.execute(
        """
        SELECT image_filename
        FROM observations
        WHERE id = ?
        """,
        (id,)
    )

    observation = cursor.fetchone()

    if observation:

        filename = observation["image_filename"]

        if filename:

            image_path = os.path.join(
                app.config["UPLOAD_FOLDER"],
                filename
            )

            if os.path.exists(image_path):

                os.remove(image_path)

    cursor.execute(
        """
        DELETE FROM observations
        WHERE id = ?
        """,
        (id,)
    )

    connection.commit()

    connection.close()

    return redirect(url_for("archive"))


# -------------------------------
# 404 Error Page
# -------------------------------

@app.errorhandler(404)
def page_not_found(error):

    return (
        "<h1>404 - Page Not Found</h1>"
        "<p>The page you requested does not exist.</p>",
        404
    )


# -------------------------------
# 500 Error Page
# -------------------------------

@app.errorhandler(500)
def internal_server_error(error):

    return (
        "<h1>500 - Internal Server Error</h1>"
        "<p>Something went wrong on the server.</p>",
        500
    )
# -------------------------------
# Helper Function
# -------------------------------

def get_observation_by_id(observation_id):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT *
        FROM observations
        WHERE id = ?
        """,
        (observation_id,)
    )

    observation = cursor.fetchone()

    connection.close()

    return observation


# -------------------------------
# Health Check Route
# -------------------------------

@app.route("/health")
def health():

    return {
        "status": "OK",
        "application": "ARIES",
        "database": "SQLite"
    }


# -------------------------------
# Project Information
# -------------------------------

@app.route("/info")
def info():

    return {
        "project": "Astronomical Archival System",
        "framework": "Flask",
        "database": "SQLite",
        "language": "Python"
    }


# -------------------------------
# Run Flask Application
# -------------------------------

if __name__ == "__main__":

    print("=" * 60)
    print("🌌 ARIES - Astronomical Archival System")
    print("=" * 60)
    print("Server Started Successfully!")
    print("Open your browser and visit:")
    print("http://127.0.0.1:5000")
    print("=" * 60)

    app.run(
        debug=True,
        host="127.0.0.1",
        port=5000
    )