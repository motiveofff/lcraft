import os
os.makedirs("instance", exist_ok=True)

from app import create_app, db
from app.models import User, Product
from werkzeug.security import generate_password_hash

app = create_app()

def create_test_data():
    if not User.query.first():
        u1 = User(username='client', email='client@example.com', password=generate_password_hash('123456'), role='client')
        u2 = User(username='courier', email='courier@example.com', password=generate_password_hash('123456'), role='courier')
        u3 = User(username='admin', email='admin@example.com', password=generate_password_hash('adminpass'), role='admin')
        db.session.add_all([u1, u2, u3])
        db.session.add_all([
            Product(name='Молоко', price=80.0, category='Продукты'),
            Product(name='Хлеб', price=40.0, category='Выпечка'),
            Product(name='Яблоки', price=100.0, category='Фрукты')
        ])
        db.session.commit()

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        create_test_data()
    app.run(host="0.0.0.0", port=5000, debug=True)
