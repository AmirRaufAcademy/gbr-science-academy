import os
import sqlite3
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify

app = Flask(__name__)
app.secret_key = 'gbr_science_academy_gujranwala_key_2026'

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gbr_academy.db')

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    # Table 1: Student registrations/inquiries
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS inquiries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_name TEXT,
            father_name TEXT,
            phone TEXT,
            class_applied TEXT,
            prev_school TEXT,
            prev_marks TEXT,
            message TEXT,
            submission_date TEXT
        )
    ''')
    # Table 2: Dynamic notice board posts
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS notices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            category TEXT,
            date TEXT,
            description TEXT
        )
    ''')
    
    # Check if we need to insert initial default notices
    cursor.execute("SELECT COUNT(*) FROM notices")
    if cursor.fetchone()[0] == 0:
        default_notices = [
            ("2nd Year Classes Starting soon!", "Announcement", "30 June 2026", "Regular 2nd Year Coaching classes (F.Sc & ICS) are officially commencing. Contact administration for registration details."),
            ("Matric Special Board Mocks Series", "Event", "15 June 2026", "A rigorous past paper mockup series for 9th and 10th science streams will begin at the main Jinnah Road campus."),
            ("F.Sc Board Chemistry Toppers!", "Achievement", "28 May 2026", "Our students achieved record-breaking scores in the chemistry board examination under Prof. Rizwan's guidance!")
        ]
        cursor.executemany('INSERT INTO notices (title, category, date, description) VALUES (?, ?, ?, ?)', default_notices)
        
    conn.commit()
    conn.close()

# Initialize Database on app load
init_db()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/notices')
def get_notices_api():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM notices ORDER BY id DESC')
    rows = cursor.fetchall()
    conn.close()
    return jsonify([dict(row) for row in rows])

@app.route('/inquire', methods=['POST'])
def inquire():
    student_name = request.form.get('student_name')
    father_name = request.form.get('father_name')
    phone = request.form.get('phone')
    class_applied = request.form.get('class_applied')
    prev_school = request.form.get('prev_school')
    prev_marks = request.form.get('prev_marks')
    message = request.form.get('message', '')
    
    submission_date = datetime.now().strftime("%d-%b-%Y %I:%M %p")
    
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO inquiries (student_name, father_name, phone, class_applied, prev_school, prev_marks, message, submission_date)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (student_name, father_name, phone, class_applied, prev_school, prev_marks, message, submission_date))
        conn.commit()
        conn.close()
        
        flash("Shukriya! Aapki inquiry saved ho chuki hai. G.B.R team jald hi aap se rabta karegi.", "success")
    except Exception as e:
        flash(f"Inquiry save karne me error: {str(e)}", "danger")
        
    return redirect(url_for('index'))

@app.route('/admin', methods=['GET', 'POST'])
def admin():
    # Simple Admin Session login
    if request.method == 'POST' and 'login_form' in request.form:
        username = request.form.get('username')
        password = request.form.get('password')
        
        if username == 'admin' and password == 'gbrscience':
            session['admin_logged'] = True
            flash("Admin Dashboard me welcome!", "success")
            return redirect(url_for('admin'))
        else:
            flash("Galat Username ya Password! Dobara koshish karein.", "danger")
            
    if not session.get('admin_logged'):
        return render_template('admin_login.html')
        
    # Fetch all database logs
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM inquiries ORDER BY id DESC')
    inquiries_list = [dict(row) for row in cursor.fetchall()]
    
    cursor.execute('SELECT * FROM notices ORDER BY id DESC')
    notices_list = [dict(row) for row in cursor.fetchall()]
    
    conn.close()
    
    return render_template('admin_dashboard.html', inquiries=inquiries_list, notices=notices_list)

@app.route('/admin/post-notice', methods=['POST'])
def post_notice():
    if not session.get('admin_logged'):
        return jsonify({"error": "Unauthorized"}), 403
        
    title = request.form.get('title')
    category = request.form.get('category')
    date_str = request.form.get('date') or datetime.now().strftime("%d %B %Y")
    description = request.form.get('description')
    
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('INSERT INTO notices (title, category, date, description) VALUES (?, ?, ?, ?)', 
                       (title, category, date_str, description))
        conn.commit()
        conn.close()
        flash("Naya announcement / notice successfully post ho chuka hai!", "success")
    except Exception as e:
        flash(f"Notice post karne me error: {str(e)}", "danger")
        
    return redirect(url_for('admin'))

@app.route('/admin/delete-notice/<int:notice_id>', methods=['POST'])
def delete_notice(notice_id):
    if not session.get('admin_logged'):
        return jsonify({"error": "Unauthorized"}), 403
        
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM notices WHERE id = ?', (notice_id,))
        conn.commit()
        conn.close()
        flash("Notice delete ho chuka hai.", "info")
    except Exception as e:
        flash(f"Notice delete karne me error: {str(e)}", "danger")
        
    return redirect(url_for('admin'))

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_logged', None)
    flash("Admin workspace se logout ho chuke hain.", "info")
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)
