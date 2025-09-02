from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, SelectField
from wtforms.validators import InputRequired, NumberRange, DataRequired, Email, EqualTo, Length
from wtforms import IntegerField

class LoginForm(FlaskForm):
    username = StringField('Логин', validators=[DataRequired()])
    password = PasswordField('Пароль', validators=[DataRequired()])
    submit = SubmitField('Войти')


class RegisterForm(FlaskForm):
    username = StringField('Имя пользователя', validators=[InputRequired(), Length(min=4, max=150)])
    email = StringField('Email', validators=[InputRequired(), Email()])
    password = PasswordField('Пароль', validators=[InputRequired(), Length(min=6, max=150)])
    confirm_password = PasswordField('Подтвердите пароль', validators=[InputRequired(), EqualTo('password')])
    role = SelectField('Роль', choices=[('client', 'Клиент'), ('courier', 'Курьер')])
    submit = SubmitField('Зарегистрироваться')

class AddToCartForm(FlaskForm):
    quantity = IntegerField('Количество', validators=[InputRequired(), NumberRange(min=1)])
    submit = SubmitField('Добавить в корзину')

class RatingForm(FlaskForm):
    score = IntegerField('Оценка курьера (1-10)', validators=[InputRequired(), NumberRange(min=1, max=10)])
    submit = SubmitField('Оценить')
