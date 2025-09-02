from flask import Blueprint, render_template, redirect, url_for, session, request, flash
from flask_login import login_required, current_user
from .models import Product, Order, OrderDetail, User, Rating
from . import db
from datetime import datetime
from .forms import AddToCartForm, RatingForm
from flask import Blueprint, render_template
from flask_login import login_required, current_user

main = Blueprint('main', __name__)
@main.route('/')
def index():
    return render_template('index.html')

@main.route('/profile')
@login_required
def profile():
    return render_template('profile.html', user=current_user)


@main.route('/dashboard')
@login_required
def dashboard():
    if current_user.role == 'client':
        return render_template('dashboard_client.html')
    elif current_user.role == 'courier':
        return redirect(url_for('main.courier_orders'))
    elif current_user.role == 'admin':
        return redirect(url_for('main.admin_panel'))
    return render_template('index.html')

# ===== КАТАЛОГ =====

@main.route('/catalog')
@login_required
def catalog():
    products = Product.query.all()
    return render_template('catalog.html', products=products, form=AddToCartForm())

@main.route('/add_to_cart/<int:product_id>', methods=['POST'])
@login_required
def add_to_cart(product_id):
    form = AddToCartForm()
    if form.validate_on_submit():
        quantity = form.quantity.data
        cart = session.get('cart', {})
        cart[str(product_id)] = cart.get(str(product_id), 0) + quantity
        session['cart'] = cart
        flash('Товар добавлен в корзину')
    return redirect(url_for('main.catalog'))

@main.route('/cart')
@login_required
def view_cart():
    cart = session.get('cart', {})
    items = []
    total = 0
    for product_id, quantity in cart.items():
        product = Product.query.get(int(product_id))
        items.append({'product': product, 'quantity': quantity, 'subtotal': product.price * quantity})
        total += product.price * quantity
    return render_template('cart.html', items=items, total=total)

@main.route('/checkout')
@login_required
def checkout():
    cart = session.get('cart', {})
    if not cart:
        flash('Корзина пуста')
        return redirect(url_for('main.catalog'))
    order = Order(customer_id=current_user.id, order_date=datetime.utcnow(), total_amount=0)
    db.session.add(order)
    db.session.flush()
    total = 0
    for product_id, quantity in cart.items():
        product = Product.query.get(int(product_id))
        subtotal = product.price * quantity
        total += subtotal
        db.session.add(OrderDetail(order_id=order.id, product_id=product.id, quantity=quantity))
    order.total_amount = total
    db.session.commit()
    session['cart'] = {}
    flash('Заказ оформлен успешно!')
    return redirect(url_for('main.dashboard'))

@main.route('/orders')
@login_required
def view_orders():
    orders = Order.query.filter_by(customer_id=current_user.id).all()
    return render_template('orders.html', orders=orders)

# ===== АДМИН-ПАНЕЛЬ =====

@main.route('/admin')
@login_required
def admin_panel():
    if current_user.role != 'admin':
        flash('Доступ запрещен')
        return redirect(url_for('main.dashboard'))
    products = Product.query.all()
    return render_template('admin_panel.html', products=products)

@main.route('/admin/add_product', methods=['POST'])
@login_required
def add_product():
    if current_user.role != 'admin':
        return redirect(url_for('main.dashboard'))
    name = request.form.get('name')
    price = request.form.get('price')
    category = request.form.get('category')
    if name and price and category:
        product = Product(name=name, price=float(price), category=category)
        db.session.add(product)
        db.session.commit()
        flash('Товар добавлен')
    return redirect(url_for('main.admin_panel'))

@main.route('/admin/delete_product/<int:product_id>')
@login_required
def delete_product(product_id):
    if current_user.role != 'admin':
        return redirect(url_for('main.dashboard'))
    product = Product.query.get(product_id)
    if product:
        db.session.delete(product)
        db.session.commit()
        flash('Товар удален')
    return redirect(url_for('main.admin_panel'))

@main.route('/couriers')
@login_required
def list_couriers():
    if current_user.role != 'admin':
        flash('Доступ запрещён')
        return redirect(url_for('main.dashboard'))
    couriers = User.query.filter_by(role='courier').all()
    return render_template('couriers.html', couriers=couriers)

# ===== КУРЬЕР =====

@main.route('/courier')
@login_required
def courier_orders():
    if current_user.role != 'courier':
        flash('Доступ запрещен')
        return redirect(url_for('main.dashboard'))
    orders = Order.query.filter_by(status='ожидает курьера').all()
    return render_template('courier_orders.html', orders=orders)

@main.route('/courier/take/<int:order_id>')
@login_required
def take_order(order_id):
    if current_user.role != 'courier':
        return redirect(url_for('main.dashboard'))
    order = Order.query.get(order_id)
    if order and order.status == 'ожидает курьера':
        order.courier_id = current_user.id
        order.status = 'в доставке'
        db.session.commit()
        flash('Заказ принят')
    return redirect(url_for('main.courier_orders'))

@main.route('/courier/complete/<int:order_id>')
@login_required
def complete_order(order_id):
    if current_user.role != 'courier':
        return redirect(url_for('main.dashboard'))
    order = Order.query.get(order_id)
    if order and order.courier_id == current_user.id:
        order.status = 'доставлен'
        db.session.commit()
        flash('Заказ отмечен как доставленный')
    return redirect(url_for('main.courier_orders'))

# ===== ОЦЕНКА =====

@main.route('/rate/<int:order_id>', methods=['GET', 'POST'])
@login_required
def rate_courier(order_id):
    form = RatingForm()
    order = Order.query.get(order_id)
    if not order or order.customer_id != current_user.id or order.status != 'доставлен':
        flash('Оценка недоступна')
        return redirect(url_for('main.view_orders'))
    if Rating.query.filter_by(order_id=order.id).first():
        flash('Вы уже оценили этого курьера')
        return redirect(url_for('main.view_orders'))
    if form.validate_on_submit():
        rating = Rating(order_id=order.id, courier_id=order.courier_id, score=form.score.data)
        db.session.add(rating)
        db.session.commit()
        ratings = Rating.query.filter_by(courier_id=order.courier_id).all()
        average = sum(r.score for r in ratings) / len(ratings)
        courier = User.query.get(order.courier_id)
        courier.rating = average
        db.session.commit()
        flash('Спасибо за оценку!')
        return redirect(url_for('main.view_orders'))
    return render_template('rate_courier.html', form=form, order=order)
