import os
import sqlite3
from functools import wraps

from flask import Flask, render_template, redirect, url_for, flash, session, request
from flask_wtf import FlaskForm
from flask_wtf.csrf import CSRFProtect
from wtforms import StringField, SubmitField, PasswordField
from wtforms.validators import DataRequired, Email, Length

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get(
    'SECRET_KEY', 'dev-secret-key-change-in-production'
)
csrf = CSRFProtect(app)

DATABASE = 'app.db'
ADMIN_USERNAME = 'admin'
ADMIN_PASSWORD = 'admin123'


def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    try:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS customer (
                cid TEXT PRIMARY KEY,
                cname TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                phone TEXT NOT NULL,
                address TEXT
            )
        ''')
        conn.commit()
    finally:
        conn.close()


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if 'username' not in session:
            return redirect(url_for('login'))
        return view(*args, **kwargs)
    return wrapped_view


class LoginForm(FlaskForm):
    username = StringField('帳號', validators=[DataRequired()])
    password = PasswordField('密碼', validators=[DataRequired()])
    submit = SubmitField('登入')


class CustomerForm(FlaskForm):
    cid = StringField('客戶編號', validators=[
        DataRequired('客戶編號必填'),
        Length(3, 10, message='客戶編號長度需為 3~10 字元')
    ])
    cname = StringField('客戶姓名', validators=[DataRequired('姓名必填')])
    email = StringField('電子郵件', validators=[
        DataRequired('Email 必填'),
        Email('請輸入有效的 Email 格式')
    ])
    phone = StringField('聯絡電話', validators=[
        DataRequired('電話必填'),
        Length(10, 10, message='電話必須為 10 碼')
    ])
    address = StringField('地址')
    submit = SubmitField('儲存')


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        if (form.username.data == ADMIN_USERNAME and
                form.password.data == ADMIN_PASSWORD):
            session['username'] = form.username.data
            return redirect(url_for('customer_list'))
        flash('帳號或密碼錯誤')
    return render_template('login.html', form=form)


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


@app.route('/customers')
@login_required
def customer_list():
    conn = get_db_connection()
    try:
        customers = conn.execute(
            'SELECT cid, cname, email, phone, address FROM customer ORDER BY cid'
        ).fetchall()
    finally:
        conn.close()
    return render_template('customers.html', customers=customers)


@app.route('/customer/add', methods=['GET', 'POST'])
@login_required
def customer_add():
    form = CustomerForm()
    if form.validate_on_submit():
        conn = get_db_connection()
        try:
            conn.execute(
                '''INSERT INTO customer (cid, cname, email, phone, address)
                   VALUES (?, ?, ?, ?, ?)''',
                (form.cid.data, form.cname.data, form.email.data,
                 form.phone.data, form.address.data or None)
            )
            conn.commit()
        except sqlite3.IntegrityError:
            flash('客戶編號或 Email 已存在')
            return render_template('customer_form.html', form=form, is_edit=False)
        finally:
            conn.close()
        flash('新增成功')
        return redirect(url_for('customer_list'))
    return render_template('customer_form.html', form=form, is_edit=False)


@app.route('/customer/<cid>/edit', methods=['GET', 'POST'])
@login_required
def customer_edit(cid):
    conn = get_db_connection()
    try:
        customer = conn.execute(
            'SELECT cid, cname, email, phone, address FROM customer WHERE cid = ?',
            (cid,)
        ).fetchone()
    finally:
        conn.close()

    if customer is None:
        return render_template('error.html', message='找不到該客戶'), 404

    form = CustomerForm()
    if form.validate_on_submit():
        conn = get_db_connection()
        try:
            conn.execute(
                '''UPDATE customer
                   SET cname = ?, email = ?, phone = ?, address = ?
                   WHERE cid = ?''',
                (form.cname.data, form.email.data, form.phone.data,
                 form.address.data or None, cid)
            )
            conn.commit()
        except sqlite3.IntegrityError:
            flash('客戶編號或 Email 已存在')
            return render_template(
                'customer_form.html', form=form, is_edit=True, cid=cid
            )
        finally:
            conn.close()
        flash('更新成功')
        return redirect(url_for('customer_list'))

    if request.method == 'GET':
        form.cid.data = customer['cid']
        form.cname.data = customer['cname']
        form.email.data = customer['email']
        form.phone.data = customer['phone']
        form.address.data = customer['address'] or ''

    return render_template(
        'customer_form.html', form=form, is_edit=True, cid=cid
    )


@app.route('/customer/<cid>/delete', methods=['POST'])
@login_required
def customer_delete(cid):
    conn = get_db_connection()
    try:
        conn.execute('DELETE FROM customer WHERE cid = ?', (cid,))
        conn.commit()
    finally:
        conn.close()
    flash('刪除成功')
    return redirect(url_for('customer_list'))


if __name__ == '__main__':
    init_db()
    app.run(debug=True)
