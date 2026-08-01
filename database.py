import sqlite3

# Connect to SQLite database (creates aries.db if it doesn't exist)
connection = sqlite3.connect("aries.db")

# Create a cursor object
cursor = connection.cursor()

# Create the observations table
cursor.execute("""
CREATE TABLE IF NOT EXISTS observations (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    object_name TEXT NOT NULL,

    observation_date TEXT NOT NULL,

    observation_time TEXT NOT NULL,

    observer TEXT NOT NULL,

    telescope TEXT NOT NULL,

    location TEXT NOT NULL,

    description TEXT NOT NULL,

    image_filename TEXT
)
""")

# Save changes
connection.commit()

# Close the database connection
connection.close()

print("Database and observations table created successfully!")