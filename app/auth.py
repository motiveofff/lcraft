# import db
from . import db
from flask import Blueprint, render_template, redirect, url_for, flash
from werkzeug.security import check_password_hash, generate_password_hash
from flask_login import login_user, login_required, logout_user
from .forms import LoginForm, RegisterForm
from .models import User

auth = Blueprint('auth', __name__)

@auth.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and check_password_hash(user.password, form.password.data):
            login_user(user)
            flash('Вы успешно вошли!', 'success')
            return redirect(url_for('main.profile'))
        else:
            flash('Неверный email или пароль.', 'danger')
    return render_template('login.html', form=form)
@auth.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        # Проверка: email уже существует?
        existing_user_email = User.query.filter_by(email=form.email.data).first()
        if existing_user_email:
            flash('Пользователь с таким email уже существует. Попробуйте другой.', 'warning')
            return render_template('register.html', form=form)

        # Проверка: username уже существует?
        existing_user_name = User.query.filter_by(username=form.username.data).first()
        if existing_user_name:
            flash('Имя пользователя уже занято. Попробуйте другое.', 'warning')
            return render_template('register.html', form=form)

        # Всё в порядке — создаём пользователя
        hashed_password = generate_password_hash(form.password.data, method='pbkdf2:sha256')
        new_user = User(
            username=form.username.data,
            email=form.email.data,
            password=hashed_password,
            role=form.role.data
        )
        db.session.add(new_user)
        db.session.commit()
        flash('Регистрация прошла успешно! Теперь вы можете войти.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('register.html', form=form)

@auth.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Вы вышли из системы.', 'info')
    return redirect(url_for('auth.login'))
