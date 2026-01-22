from flask import Flask, render_template, request, redirect, url_for
import mysql.connector

app = Flask(__name__)

# --- הגדרות התחברות למסד הנתונים ---
DB_CONFIG = {
    'host': '127.0.0.1',
    'port': 3307,          # אם זה לא מתחבר, נסי לשנות ל-3306
    'user': 'root',
    'password': 'YOUR_PASSWORD_HERE',    # הסיסמה שלך
    'database': 'my_test_db'
}

# --- פונקציה להקמת הטבלה (רצה רק בהתחלה) ---
def init_db():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100),
                email VARCHAR(100)
            )
        """)
        conn.commit()
        conn.close()
        print("✅ Database connected and table checked!")
    except mysql.connector.Error as err:
        print(f"❌ Connection Error: {err}")

# --- דף הבית: מציג את הטופס ---
@app.route('/')
def home():
    # מפנה לקובץ add_user.html שיצרנו קודם
    return render_template('add_user.html')

# --- הוספת משתמש (מקבל מידע מהטופס) ---
@app.route('/add', methods=['POST'])
def add_user():
    # מקבלים את המידע מהשדות ב-HTML
    # חשוב: השמות 'name' ו-'email' חייבים להיות זהים למה שכתוב ב-input ב-HTML
    name = request.form.get('name')
    email = request.form.get('email')

    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # שאילתת ההוספה
        sql_query = "INSERT INTO users (name, email) VALUES (%s, %s)"
        cursor.execute(sql_query, (name, email))
        
        conn.commit()
        conn.close()
        
        # אחרי שהצלחנו, מעבירים את המשתמש לדף הרשימה
        return redirect(url_for('show_users'))
        
    except mysql.connector.Error as err:
        return f"<h1>Error: {err}</h1>"

# --- הצגת רשימת המשתמשים ---
@app.route('/users')
def show_users():
    # בודקים אם יש משהו בחיפוש (נקרא לזה 'q')
    search_query = request.args.get('q')

    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor(dictionary=True)
        
        if search_query:
            # אם יש חיפוש - תביא רק שמות שמכילים את מה שחיפשנו
            # הסימנים % אומרים "לא משנה מה יש לפני או אחרי"
            sql = "SELECT * FROM users WHERE name LIKE %s"
            cursor.execute(sql, (f"%{search_query}%",))
        else:
            # אם אין חיפוש - תביא הכל רגיל
            cursor.execute("SELECT * FROM users")
            
        all_users = cursor.fetchall()
        
        # חישוב הסטטיסטיקה: כמה משתמשים מצאנו?
        total_users = len(all_users)
        
        conn.close()
        
        return render_template('users.html', users=all_users, count=total_users)
        
    except mysql.connector.Error as err:
        return f"<h1>Error: {err}</h1>"


# --- דף עריכה: מביא את הפרטים הקיימים ---
@app.route('/edit/<int:id>')
def edit_form(id):
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor(dictionary=True)
        
        # שולפים רק את המשתמש הספציפי לפי ה-ID
        cursor.execute("SELECT * FROM users WHERE id = %s", (id,))
        user_to_edit = cursor.fetchone() # fetchone מביא רק תוצאה אחת
        
        conn.close()
        
        if user_to_edit:
            return render_template('edit_user.html', user=user_to_edit)
        else:
            return "User not found"
            
    except mysql.connector.Error as err:
        return f"<h1>Error: {err}</h1>"

# --- ביצוע העדכון בפועל ---
@app.route('/update/<int:id>', methods=['POST'])
def update_user(id):
    name = request.form.get('name')
    email = request.form.get('email')
    
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # פקודת העדכון של SQL
        sql = "UPDATE users SET name = %s, email = %s WHERE id = %s"
        cursor.execute(sql, (name, email, id))
        
        conn.commit()
        conn.close()
        
        return redirect(url_for('show_users'))
        
    except mysql.connector.Error as err:
        return f"<h1>Error: {err}</h1>"
    
# --- הרצת האתר ---
if __name__ == '__main__':
    init_db()
    # --- מחיקת משתמש ---
@app.route('/delete/<int:id>')
def delete_user(id):
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # פקודת ה-SQL למחיקה
        cursor.execute("DELETE FROM users WHERE id = %s", (id,))
        
        conn.commit()
        conn.close()
        
        # חוזרים לרשימה המעודכנת
        return redirect(url_for('show_users'))
        
    except mysql.connector.Error as err:
        return f"<h1>Error: {err}</h1>"
app.run(debug=True, port=8080)