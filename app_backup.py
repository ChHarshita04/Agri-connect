from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"   # needed for session

# -----------------------------
# DATABASE CONNECTION
# -----------------------------
conn = sqlite3.connect('agriconnect.db', check_same_thread=False)
cursor = conn.cursor()

# -----------------------------
# CREATE TABLES (only runs once)
# -----------------------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    name TEXT,
    phone TEXT PRIMARY KEY,
    password TEXT,
    role TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS lands (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    owner_phone TEXT,
    location TEXT,
    land_type TEXT,
    acres TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS agreements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    farmer_phone TEXT,
    owner_phone TEXT,
    location TEXT,
    duration TEXT,
    price TEXT
)
""")

conn.commit()

# -----------------------------
# HOME PAGE
# -----------------------------
@app.route('/')
def home():
    return render_template('index.html')


# -----------------------------
# REGISTER
# -----------------------------
@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        name = request.form['name']
        phone = request.form['phone']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        role = request.form['role']

        if password != confirm_password:
            return "Passwords do not match"

        if not role:
            return "Please select a role"

        cursor.execute("""
        INSERT INTO users (name, phone, password, role)
        VALUES (?, ?, ?, ?)
        """, (name, phone, password, role))

        conn.commit()

        return redirect('/login')

    return render_template('register.html')
# -----------------------------
# LOGIN
# -----------------------------
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        phone = request.form['phone']
        password = request.form['password']

        cursor.execute("""
        SELECT role FROM users
        WHERE phone=? AND password=?
        """, (phone, password))

        user = cursor.fetchone()

        if user:
            session['phone'] = phone   # store logged-in user

            if user[0] == 'farmer':
                return redirect('/farmer_dashboard')
            else:
                return redirect('/owner_dashboard')

        else:
            return "Invalid Login"

    return render_template('login.html')


# -----------------------------
# FARMER DASHBOARD
# -----------------------------
@app.route('/farmer_dashboard')
def farmer_dashboard():

    if 'phone' not in session:
        return redirect('/login')

    cursor.execute("""
    SELECT users.name, lands.owner_phone, lands.location, lands.land_type, lands.acres
    FROM lands
    JOIN users ON lands.owner_phone = users.phone
    """)

    lands = cursor.fetchall()

    print("FINAL DATA:", lands)

    return render_template('farmer_dashboard.html', lands=lands)

# -----------------------------
# ADD LAND
# -----------------------------
@app.route('/addland', methods=['GET', 'POST'])
def add_land():

    if 'phone' not in session:
        return redirect('/login')

    if request.method == 'POST':

        owner_phone = session['phone']

        location = request.form['location']
        land_type = request.form['land_type']
        acres = request.form['acres']

        cursor.execute("""
        INSERT INTO lands (owner_phone, location, land_type, acres)
        VALUES (?, ?, ?, ?)
        """, (owner_phone, location, land_type, acres))

        conn.commit()

        return redirect('/owner_dashboard')

    return render_template('addland.html')
@app.route('/owner_dashboard')
def owner_dashboard():
    if 'phone' not in session:
        return redirect('/login')
    
    return render_template('owner_dashboard.html')


# -----------------------------
# VIEW MY LANDS
# -----------------------------
@app.route('/view_lands')
def view_lands():
    
    if 'phone' not in session:
        return redirect('/login')

    owner_phone = session['phone']

    cursor.execute("""
    SELECT location, land_type, acres
    FROM lands
    WHERE owner_phone=?
    """, (owner_phone,))

    my_lands = cursor.fetchall()

    return render_template('view_lands.html', my_lands=my_lands)


# -----------------------------
# VIEW FARMERS
# -----------------------------
@app.route('/view_farmers')
def view_farmers():
    if 'phone' not in session:
        return redirect('/login')

    cursor.execute("""
    SELECT name, phone
    FROM users
    WHERE role=?
    """, ("farmer",))

    farmers = cursor.fetchall()

    return render_template('view_farmers.html', farmers=farmers)


# -----------------------------
# AGREEMENT
# -----------------------------
@app.route('/agreement', methods=['GET', 'POST'])
def agreement():

    if 'phone' not in session:
        return redirect('/login')

    if request.method == 'POST':

        farmer_phone = session['phone']
        owner_phone = request.form['owner_phone']
        location = request.form['location']
        duration = request.form['duration']
        price = request.form['price']
        print("Saved:", farmer_phone, owner_phone, location, duration, price)

        cursor.execute("""
        INSERT INTO agreements
        (farmer_phone, owner_phone, location, duration, price)
        VALUES (?, ?, ?, ?, ?)
        """, (
            farmer_phone,
            owner_phone,
            location,
            duration,
            price
        ))

        conn.commit()

        return redirect('/farmer_dashboard')

    return render_template('agreement.html')
@app.route('/logout')
def logout():
    session.clear()   # removes login data
    return redirect('/login')
@app.route('/view_agreements')
def view_agreements():

    if 'phone' not in session:
        return redirect('/login')

    owner_phone = session['phone']

    cursor.execute("""
    SELECT farmer_phone, location, duration, price
    FROM agreements
    WHERE owner_phone=?
    """, (owner_phone,))

    agreements = cursor.fetchall()

    print("OWNER PHONE:", owner_phone)
    print("AGREEMENTS:", agreements)

    return render_template(
        'view_agreements.html',
        agreements=agreements
    )


# -----------------------------
# RUN APP
# -----------------------------
if __name__ == '__main__':
    app.run(debug=True)
