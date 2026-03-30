import sqlite3
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'dairy_farm_secret_key'

# Disable caching for development
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0

@app.after_request
def add_header(response):
    response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response

DB_NAME = 'database.db'

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    db = conn.cursor()
    
    # Users Table
    db.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    )''')
    
    # Cows Table
    db.execute('''CREATE TABLE IF NOT EXISTS cows (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        cow_id TEXT UNIQUE NOT NULL,
        breed TEXT NOT NULL,
        age INTEGER NOT NULL,
        health_status TEXT NOT NULL
    )''')
    
    # Milk Production Table
    db.execute('''CREATE TABLE IF NOT EXISTS milk (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        cow_id TEXT NOT NULL,
        date TEXT NOT NULL,
        quantity REAL NOT NULL,
        FOREIGN KEY (cow_id) REFERENCES cows (cow_id)
    )''')
    
    # Sales Table
    db.execute('''CREATE TABLE IF NOT EXISTS sales (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer TEXT NOT NULL,
        quantity REAL NOT NULL,
        price REAL NOT NULL,
        date TEXT NOT NULL
    )''')
    
    # Health Records Table
    db.execute('''CREATE TABLE IF NOT EXISTS health (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        cow_id TEXT NOT NULL,
        disease TEXT NOT NULL,
        treatment TEXT NOT NULL,
        date TEXT NOT NULL,
        FOREIGN KEY (cow_id) REFERENCES cows (cow_id)
    )''')
    
    # Employees Table
    db.execute('''CREATE TABLE IF NOT EXISTS employees (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        role TEXT NOT NULL,
        salary REAL NOT NULL,
        contact TEXT NOT NULL
    )''')
    
    conn.commit()
    conn.close()

def seed_db():
    conn = get_db_connection()
    db = conn.cursor()
    
    # Check if data already exists
    try:
        if db.execute('SELECT COUNT(*) FROM cows').fetchone()[0] == 0:
            # Genuine Cow Data (High-yielding breeds)
            cows = [
                ('CW101', 'Holstein Frisian', 5, 'Healthy'),
                ('CW102', 'Jersey', 8, 'Pregnant'),
                ('CW103', 'Gir (A2)', 4, 'Healthy'),
                ('CW104', 'Sahiwal', 6, 'Under Treatment'),
                ('CW105', 'HF Cross', 5, 'Healthy'),
                ('CW106', 'Red Sindhi', 4, 'Healthy'),
                ('CW107', 'Jersey Pure', 3, 'Healthy')
            ]
            db.executemany('INSERT INTO cows (cow_id, breed, age, health_status) VALUES (?, ?, ?, ?)', cows)
            
            # Genuine Milk Production
            import random
            from datetime import timedelta
            for i in range(14):
                date = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
                for cow_id in ['CW101', 'CW102', 'CW103', 'CW105', 'CW106', 'CW107']:
                    qty = random.uniform(8.0, 15.0) if cow_id != 'CW103' else random.uniform(18.0, 25.0)
                    db.execute('INSERT INTO milk (cow_id, date, quantity) VALUES (?, ?, ?)', (cow_id, date, round(qty, 1)))
            
            # Genuine Sales
            db.executemany('INSERT INTO sales (customer, quantity, price, date) VALUES (?, ?, ?, ?)', [
                ('Jayesh Bhamare', 150.0, 55.0, (datetime.now() - timedelta(days=2)).strftime("%Y-%m-%d")),
                ('Atul Bhamare', 200.0, 52.0, (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")),
                ('Rushikesh Bhamare', 45.0, 65.0, datetime.now().strftime("%Y-%m-%d")),
                ('Omraje Bhadane', 80.0, 60.0, datetime.now().strftime("%Y-%m-%d"))
            ])
            
            # Genuine Employees
            db.executemany('INSERT INTO employees (name, role, salary, contact) VALUES (?, ?, ?, ?)', [
                ('Jayesh Bhamare', 'Farm Manager', 32000, '9822001122'),
                ('Atul Bhamare', 'Senior Herdsman', 18000, '9977885522'),
                ('Rushikesh Bhamare', 'Milker', 14000, '9011223344'),
                ('Omraje Bhadane', 'Vet Consultant', 45000, '9822334455')
            ])
            
            # Genuine Health Records
            db.executemany('INSERT INTO health (cow_id, disease, treatment, date) VALUES (?, ?, ?, ?)', [
                ('CW104', 'Mastitis', 'Intramammary infusions & rest', (datetime.now() - timedelta(days=3)).strftime("%Y-%m-%d")),
                ('CW102', 'Routine Checkup', 'Pregnancy confirmed', (datetime.now() - timedelta(days=10)).strftime("%Y-%m-%d"))
            ])
            
            # Demo User
            db.execute('INSERT INTO users (username, password) VALUES (?, ?)', 
                      ('demo', generate_password_hash('demo123')))
            
            conn.commit()
    except sqlite3.OperationalError:
        pass # Tables don't exist yet, will be handled by init_db
    finally:
        conn.close()

# Initialize everything
init_db()
seed_db()

# --- Routes ---

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        hashed_pw = generate_password_hash(password)
        
        conn = get_db_connection()
        try:
            conn.execute('INSERT INTO users (username, password) VALUES (?, ?)', (username, hashed_pw))
            conn.commit()
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Username already exists!', 'danger')
        finally:
            conn.close()
            
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        conn.close()
        
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            flash(f'Welcome back, {username}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password.', 'danger')
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    # Get date filters
    from datetime import timedelta
    default_start = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
    default_end = datetime.now().strftime("%Y-%m-%d")
    
    start_date = request.args.get('start_date', default_start)
    end_date = request.args.get('end_date', default_end)
    
    conn = get_db_connection()
    total_cows = conn.execute('SELECT COUNT(*) FROM cows').fetchone()[0]
    total_milk = conn.execute('SELECT SUM(quantity) FROM milk WHERE date BETWEEN ? AND ?', (start_date, end_date)).fetchone()[0] or 0
    total_sales = conn.execute('SELECT SUM(quantity * price) FROM sales WHERE date BETWEEN ? AND ?', (start_date, end_date)).fetchone()[0] or 0
    
    # Recent activities (not filtered by date range, always shows latest)
    recent_milk = conn.execute('SELECT * FROM milk ORDER BY id DESC LIMIT 5').fetchall()
    recent_sales = conn.execute('SELECT * FROM sales ORDER BY id DESC LIMIT 5').fetchall()
    
    conn.close()
    
    # Check if it's an HTMX request for partial update
    is_htmx = request.headers.get('X-Requested-With') == 'XMLHttpRequest' or request.headers.get('HX-Request') == 'true'
    
    template = 'dashboard.html'
    return render_template(template, 
                           total_cows=total_cows, 
                           total_milk=round(total_milk, 1), 
                           total_sales=total_sales,
                           recent_milk=recent_milk,
                           recent_sales=recent_sales,
                           start_date=start_date,
                           end_date=end_date,
                           today=datetime.now().strftime("%Y-%m-%d"))

# Cow Management
@app.route('/cows', methods=['GET', 'POST'])
def cows():
    if 'user_id' not in session: return redirect(url_for('login'))
    
    conn = get_db_connection()
    if request.method == 'POST':
        cow_id = request.form['cow_id']
        breed = request.form['breed']
        age = request.form['age']
        health = request.form['health']
        
        try:
            conn.execute('INSERT INTO cows (cow_id, breed, age, health_status) VALUES (?, ?, ?, ?)', 
                         (cow_id, breed, age, health))
            conn.commit()
            flash('Cow added successfully!', 'success')
        except sqlite3.IntegrityError:
            flash('Cow ID already exists!', 'danger')
            
    cows_list = conn.execute('SELECT * FROM cows').fetchall()
    conn.close()
    return render_template('cows.html', cows=cows_list)

@app.route('/edit_cow/<int:id>', methods=['GET', 'POST'])
def edit_cow(id):
    if 'user_id' not in session: return redirect(url_for('login'))
    
    conn = get_db_connection()
    cow = conn.execute('SELECT * FROM cows WHERE id = ?', (id,)).fetchone()
    
    if request.method == 'POST':
        cow_id = request.form['cow_id']
        breed = request.form['breed']
        age = request.form['age']
        health = request.form['health']
        
        conn.execute('UPDATE cows SET cow_id=?, breed=?, age=?, health_status=? WHERE id=?', 
                     (cow_id, breed, age, health, id))
        conn.commit()
        conn.close()
        flash('Cow updated successfully!', 'success')
        return redirect(url_for('cows'))
        
    conn.close()
    return render_template('edit_cow.html', cow=cow)

@app.route('/delete_cow/<int:id>')
def delete_cow(id):
    if 'user_id' not in session: return redirect(url_for('login'))
    conn = get_db_connection()
    conn.execute('DELETE FROM cows WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    flash('Cow deleted successfully!', 'warning')
    return redirect(url_for('cows'))

# Milk Production
@app.route('/milk', methods=['GET', 'POST'])
def milk():
    if 'user_id' not in session: return redirect(url_for('login'))
    
    conn = get_db_connection()
    if request.method == 'POST':
        cow_id = request.form['cow_id']
        date = request.form['date']
        quantity = request.form['quantity']
        
        conn.execute('INSERT INTO milk (cow_id, date, quantity) VALUES (?, ?, ?)', (cow_id, date, quantity))
        conn.commit()
        flash('Milk entry added!', 'success')
        
    milk_list = conn.execute('SELECT * FROM milk ORDER BY date DESC').fetchall()
    cows_list = conn.execute('SELECT cow_id FROM cows').fetchall()
    conn.close()
    return render_template('milk.html', milk=milk_list, cows=cows_list, today=datetime.now().strftime("%Y-%m-%d"))

# Sales Management
@app.route('/sales', methods=['GET', 'POST'])
def sales():
    if 'user_id' not in session: return redirect(url_for('login'))
    
    conn = get_db_connection()
    if request.method == 'POST':
        customer = request.form['customer']
        quantity = request.form['quantity']
        price = request.form['price']
        date = request.form['date']
        
        conn.execute('INSERT INTO sales (customer, quantity, price, date) VALUES (?, ?, ?, ?)', 
                     (customer, quantity, price, date))
        conn.commit()
        flash('Sales record added!', 'success')
        
    sales_list = conn.execute('SELECT * FROM sales ORDER BY date DESC').fetchall()
    conn.close()
    return render_template('sales.html', sales=sales_list, today=datetime.now().strftime("%Y-%m-%d"))

# Health Records
@app.route('/health', methods=['GET', 'POST'])
def health():
    if 'user_id' not in session: return redirect(url_for('login'))
    
    conn = get_db_connection()
    if request.method == 'POST':
        cow_id = request.form['cow_id']
        disease = request.form['disease']
        treatment = request.form['treatment']
        date = request.form['date']
        
        conn.execute('INSERT INTO health (cow_id, disease, treatment, date) VALUES (?, ?, ?, ?)', 
                     (cow_id, disease, treatment, date))
        conn.commit()
        flash('Health record added!', 'success')
        
    health_list = conn.execute('SELECT * FROM health ORDER BY date DESC').fetchall()
    cows_list = conn.execute('SELECT cow_id FROM cows').fetchall()
    conn.close()
    return render_template('health.html', health=health_list, cows=cows_list, today=datetime.now().strftime("%Y-%m-%d"))

# Employee Management
@app.route('/employees', methods=['GET', 'POST'])
def employees():
    if 'user_id' not in session: return redirect(url_for('login'))
    
    conn = get_db_connection()
    if request.method == 'POST':
        name = request.form['name']
        role = request.form['role']
        salary = request.form['salary']
        contact = request.form['contact']
        
        conn.execute('INSERT INTO employees (name, role, salary, contact) VALUES (?, ?, ?, ?)', 
                     (name, role, salary, contact))
        conn.commit()
        flash('Employee added!', 'success')
        
    employees_list = conn.execute('SELECT * FROM employees').fetchall()
    conn.close()
    return render_template('employees.html', employees=employees_list)

# Reports
@app.route('/reports')
def reports():
    if 'user_id' not in session: return redirect(url_for('login'))
    
    conn = get_db_connection()
    # Data for charts
    milk_data = conn.execute('SELECT date, SUM(quantity) as total FROM milk GROUP BY date ORDER BY date').fetchall()
    sales_data = conn.execute('SELECT date, SUM(quantity * price) as total FROM sales GROUP BY date ORDER BY date').fetchall()
    
    # Summary
    summary = {
        'total_cows': conn.execute('SELECT COUNT(*) FROM cows').fetchone()[0],
        'total_milk': conn.execute('SELECT SUM(quantity) FROM milk').fetchone()[0] or 0,
        'total_sales_val': conn.execute('SELECT SUM(quantity * price) FROM sales').fetchone()[0] or 0,
        'avg_milk': conn.execute('SELECT AVG(quantity) FROM milk').fetchone()[0] or 0
    }
    
    conn.close()
    return render_template('reports.html', milk_stats=milk_data, sales_stats=sales_data, summary=summary)

if __name__ == '__main__':
    app.run(debug=True)
