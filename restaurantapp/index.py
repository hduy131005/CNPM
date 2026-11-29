from builtins import print

from flask import Flask, jsonify, render_template, request, redirect, url_for
from restaurantapp import app, login_manager
from models import Category
from dao import *
import admin
from flask_login import login_user, logout_user, login_required

from models import *


@app.get("/")
def index():
    return redirect(url_for("login_page"))

@app.route("/table")
def table():
    return render_template("index.html")
@app.route("/menu")
def menu():
    return render_template("menu.html")

@app.route("/order")
def pay():
    return render_template("order.html")

@app.route("/invoice")
def invoice():
    return render_template("invoice.html")

@app.route("/chef")
def chef():
    return render_template("order_management.html")

@app.route("/login", methods=['GET', 'POST'])
def login_page():
    err_msg = None
    if request.method.__eq__('POST'):
        username = request.form.get('username')
        password = request.form.get('password')

        user = auth(username=username, password=password)
        if user:
            login_user(user=user)
            if user.user_role.name == "ADMIN":
                return redirect(url_for("admin.index"))
            return redirect(url_for("table"))
        else:
            err_msg = "Tài khoản hoặc mật khẩu không đúng!!"

    return render_template("login.html", err_msg=err_msg)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(user_id)

if __name__ == "__main__":
    app.run(debug=True)

