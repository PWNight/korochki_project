from flask import Flask, render_template, request, redirect, url_for, session, flash
import pymysql
import re
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'super_secret_key_for_exam'

# Настройки подключения к БД
db_config = {
    'host': 'localhost',
    'user': 'rodion', 
    'password': 'rodion',
    'database': 'korochki_project',
    'cursorclass': pymysql.cursors.DictCursor
}

def get_db_connection():
    return pymysql.connect(**db_config)

# МАРШРУТЫ АВТОРИЗАЦИИ И РЕГИСТРАЦИИ

@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        fio = request.form.get('fio', '').strip()
        phone = request.form.get('phone', '').strip()
        email = request.form.get('email', '').strip()
        
        errors = []
        
        # Валидация (Модуль 1 & 2)
        if not re.match(r'^[a-zA-Z0-9]{6,}$', username):
            errors.append("Логин должен быть на латинице/цифрах и не менее 6 символов.")
        if len(password) < 8:
            errors.append("Пароль должен быть не менее 8 символов.")
        if not re.match(r'^[а-яА-ЯёЁ\s]+$', fio):
            errors.append("ФИО должно содержать только кириллицу и пробелы.")
        if not re.match(r'^8\(\d{3}\)\d{3}-\d{2}-\d{2}$', phone):
            errors.append("Телефон должен быть в формате 8(XXX)XXX-XX-XX.")
        if not re.match(r'^[^@]+@[^@]+\.[^@]+$', email):
            errors.append("Некорректный формат email.")
            
        if not errors:
            conn = get_db_connection()
            try:
                with conn.cursor() as cursor:
                    # Проверка уникальности логина
                    cursor.execute("SELECT id FROM users WHERE username = %s", (username,))
                    if cursor.fetchone():
                        flash("Пользователь с таким логином уже существует!", "danger")
                        return render_template('register.html')
                    
                    # Сохранение (В рамках демоэкзамена хэширование пароля можно опустить, если не прописано в критериях)
                    cursor.execute(
                        "INSERT INTO users (username, password, fio, phone, email) VALUES (%s, %s, %s, %s, %s)",
                        (username, password, fio, phone, email)
                    )
                    conn.commit()
                flash("Регистрация успешна!", "success")
                return redirect(url_for('login'))
            finally:
                conn.close()
        else:
            for error in errors:
                flash(error, "danger")
                
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        
        conn = get_db_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT * FROM users WHERE username = %s AND password = %s", (username, password))
                user = cursor.fetchone()
                if user:
                    session['user_id'] = user['id']
                    session['username'] = user['username']
                    session['role'] = user['role']
                    
                    if user['role'] == 'admin':
                        return redirect(url_for('admin_panel'))
                    return redirect(url_for('applications'))
                else:
                    flash("Неверный логин или пароль!", "danger")
        finally:
            conn.close()
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# МАРШРУТЫ ПОЛЬЗОВАТЕЛЯ

@app.route('/applications', methods=['GET', 'POST'])
def applications():
    if 'user_id' not in session or session.get('role') == 'admin':
        return redirect(url_for('login'))
        
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            # Обработка отправки отзыва (Модуль 2)
            if request.method == 'POST':
                app_id = request.form.get('app_id')
                review_text = request.form.get('review', '').strip()
                # Проверяем, что курс завершен
                cursor.execute("SELECT status FROM applications WHERE id = %s AND user_id = %s", (app_id, session['user_id']))
                appl = cursor.fetchone()
                if appl and appl['status'] == 'Обучение завершено':
                    cursor.execute("UPDATE applications SET review = %s WHERE id = %s", (review_text, app_id))
                    conn.commit()
                    flash("Отзыв успешно добавлен!", "success")
                else:
                    flash("Отзыв можно оставить только после завершения курса!", "danger")

            cursor.execute("SELECT * FROM applications WHERE user_id = %s", (session['user_id'],))
            user_apps = cursor.fetchall()
    finally:
        conn.close()
        
    return render_template('applications.html', apps=user_apps)

@app.route('/create_application', methods=['GET', 'POST'])
def create_application():
    if 'user_id' not in session or session.get('role') == 'admin':
        return redirect(url_for('login'))
        
    if request.method == 'POST':
        course_name = request.form.get('course_name')
        start_date_str = request.form.get('start_date')
        payment_method = request.form.get('payment_method')
        
        try:
            # Конвертируем дату из формата ДД.ММ.ГГГГ для сохранения в MySQL (YYYY-MM-DD)
            start_date = datetime.strptime(start_date_str, '%d.%m.%Y').date()
            
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO applications (user_id, course_name, start_date, payment_method) VALUES (%s, %s, %s, %s)",
                    (session['user_id'], course_name, start_date, payment_method)
                )
                conn.commit()
            conn.close()
            flash("Заявка успешно отправлена!", "success")
            return redirect(url_for('applications'))
        except ValueError:
            flash("Неверный формат даты! Используйте ДД.ММ.ГГГГ", "danger")
            
    return render_template('create.html')

# ПАНЕЛЬ АДМИНИСТРАТОРА

@app.route('/admin', methods=['GET', 'POST'])
def admin_panel():
    if 'user_id' not in session or session.get('role') != 'admin':
        return redirect(url_for('login'))
        
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            # Изменение статуса заявки (Модуль 1)
            if request.method == 'POST' and 'update_status' in request.form:
                app_id = request.form.get('app_id')
                new_status = request.form.get('status')
                cursor.execute("UPDATE applications SET status = %s WHERE id = %s", (new_status, app_id))
                conn.commit()
                flash("Статус заявки обновлен!", "success")
            
            # Фильтрация (Модуль 2)
            status_filter = request.args.get('status_filter', '')
            
            query = """
                SELECT a.*, u.fio, u.phone 
                FROM applications a 
                JOIN users u ON a.user_id = u.id
            """
            params = []
            if status_filter:
                query += " WHERE a.status = %s"
                params.append(status_filter)
                
            query += " ORDER BY a.id DESC"
            
            cursor.execute(query, params)
            all_apps = cursor.fetchall()
    finally:
        conn.close()
        
    return render_template('admin.html', apps=all_apps, current_filter=status_filter)

if __name__ == '__main__':
    app.run(debug=True)