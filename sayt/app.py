from flask import Flask, render_template, send_from_directory, request, flash, redirect, url_for, get_flashed_messages
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

app = Flask(__name__)
app.secret_key = os.urandom(24)  # Для flash сообщений

@app.route('/')
def index():
    """Главная страница сайта"""
    messages = get_flashed_messages(with_categories=True)
    return render_template('index.html', messages=messages)

@app.route('/robots.txt')
def robots():
    """Отдача robots.txt"""
    return send_from_directory(app.static_folder, 'robots.txt')

@app.route('/sitemap.xml')
def sitemap():
    """Генерация sitemap"""
    sitemap_xml = '''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
    <url>
        <loc>https://ваш-сайт.ru/</loc>
        <lastmod>2024-01-01</lastmod>
        <changefreq>weekly</changefreq>
        <priority>1.0</priority>
    </url>
</urlset>'''
    return sitemap_xml, 200, {'Content-Type': 'application/xml'}

@app.route('/yandex_ваш-код-верификации.html')
def yandex_verification():
    """Страница верификации Яндекс.Вебмастер"""
    return "yandex_ваш-код-верификации"

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    """Обработка формы обратной связи"""
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        phone = request.form.get('phone', '').strip()
        email = request.form.get('email', '').strip()
        product = request.form.get('product', '').strip()
        message = request.form.get('message', '').strip()
        
        if not name or not phone or not message:
            flash('Пожалуйста, заполните все обязательные поля', 'error')
            return redirect(url_for('index') + '#contact-form')
        
        # Формируем текст письма
        email_body = f"""
Новое сообщение с сайта Плитка Premium

Имя: {name}
Телефон: {phone}
Email: {email or 'Не указан'}
Товар: {product or 'Не указан'}

Сообщение:
{message}
        """
        
        try:
            # Отправляем email через smtplib
            # Настройки для mail.ru
            smtp_server = 'smtp.mail.ru'
            smtp_port = 587
            sender_email = 'Hartar@mail.ru'
            sender_password = os.environ.get('EMAIL_PASSWORD', '')  # Пароль из переменной окружения
            recipient_email = 'Hartar@mail.ru'
            
            if sender_password:
                msg = MIMEMultipart()
                msg['From'] = sender_email
                msg['To'] = recipient_email
                msg['Subject'] = f'Запрос цены от {name}'
                msg.attach(MIMEText(email_body, 'plain', 'utf-8'))
                
                server = smtplib.SMTP(smtp_server, smtp_port)
                server.starttls()
                server.login(sender_email, sender_password)
                server.send_message(msg)
                server.quit()
                
                flash('Спасибо! Ваше сообщение отправлено. Мы свяжемся с вами в ближайшее время.', 'success')
            else:
                # Если пароль не настроен, просто выводим данные в консоль
                print("=" * 50)
                print("НОВОЕ СООБЩЕНИЕ С САЙТА")
                print(email_body)
                print("=" * 50)
                flash('Спасибо! Ваше сообщение получено. Мы свяжемся с вами в ближайшее время.', 'success')
                
        except Exception as e:
            print(f"Ошибка отправки email: {e}")
            # В любом случае показываем успешное сообщение пользователю
            print("=" * 50)
            print("НОВОЕ СООБЩЕНИЕ С САЙТА")
            print(email_body)
            print("=" * 50)
            flash('Спасибо! Ваше сообщение получено. Мы свяжемся с вами в ближайшее время.', 'success')
        
        return redirect(url_for('index') + '#contact-form')
    
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
