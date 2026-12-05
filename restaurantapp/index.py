from flask import Flask, jsonify, render_template, request, redirect, url_for, session
from sqlalchemy import update, or_
from datetime import datetime, timedelta
from restaurantapp import app, login, db, socketio
import dao
import admin
from flask_login import login_user, logout_user, current_user, login_required
from decorators import role_required
from flask_socketio import join_room, leave_room

from models import *

@app.get("/")
def index():
    return redirect(url_for("login_page"))

@app.route("/table")
@role_required("WAITER")
@login_required
def table():
    tables = dao.get_tables()
    statistics = dao.get_table_statistics()

    floors = sorted(set(table.floor for table in tables))

    return render_template("index.html", tables=tables, floors=floors, **statistics)

@app.route("/menu")
@role_required("WAITER")
@login_required
def menu():
    table_id = request.args.get('table_id', type=int)
    categories = dao.get_categories()
    dishes = dao.get_dishes()

    return render_template("menu.html", table_id=table_id, categories=categories, dishes=dishes)

@app.route("/order")
def pay():
    return render_template("order.html")

@app.route("/api/orders", methods=["POST"])
@role_required("WAITER")
@login_required
def create_order():
    data = request.get_json(silent=True) or {}

    table_id = data.get("tableId")
    items = data.get("items", [])

    if not table_id or not isinstance(items, list) or not items:
        return jsonify({
            "message": "Thiếu thông tin bàn hoặc danh sách món!"
        }), 400

    try:
        table_id = int(table_id)
    except (TypeError, ValueError):
        return jsonify({
            "message": "Mã bàn không hợp lệ!"
        }), 400

    table = db.session.get(DiningTable, table_id)

    if not table or not table.active:
        return jsonify({
            "message": "Không tìm thấy bàn!"
        }), 404

    # Nếu bàn đang bị khóa bởi nhân viên khác thì không cho đặt món
    if (
        table.status == TableStatus.LOCKED
        and table.locked_by != current_user.id
    ):
        return jsonify({
            "message": "Bàn đang được nhân viên khác sử dụng!"
        }), 409

    try:
        order_items = []

        # Kiểm tra toàn bộ món trước khi tạo đơn
        for item in items:
            dish_id = item.get("id")
            quantity = item.get("quantity")
            note = item.get("note", "")

            try:
                dish_id = int(dish_id)
            except (TypeError, ValueError):
                return jsonify({
                    "message": "Mã món ăn không hợp lệ!"
                }), 400

            if (
                not isinstance(quantity, int)
                or isinstance(quantity, bool)
                or quantity <= 0
            ):
                return jsonify({
                    "message": "Số lượng món ăn không hợp lệ!"
                }), 400

            if not isinstance(note, str):
                return jsonify({
                    "message": "Ghi chú món ăn không hợp lệ!"
                }), 400

            if len(note) > 50:
                return jsonify({
                    "message": "Ghi chú không được vượt quá 50 ký tự!"
                }), 400

            dish = db.session.get(Dish, dish_id)

            if not dish or not dish.active:
                return jsonify({
                    "message": "Có món ăn không tồn tại hoặc đã ngừng bán!"
                }), 400

            order_items.append({
                "dish": dish,
                "quantity": quantity,
                "note": note.strip()
            })

        # Tạo đơn hàng
        new_order = FoodOrder(
            staff_id=current_user.id,
            diningtable_id=table.id,
            status=Status.PENDING
        )

        db.session.add(new_order)
        db.session.flush()

        # Tạo chi tiết đơn hàng
        for item in order_items:
            detail = OrderDetail(
                order_id=new_order.id,
                dish_id=item["dish"].id,
                quantity=item["quantity"],
                notes=item["note"],
                unit_price=item["dish"].price
            )

            db.session.add(detail)

        # Cập nhật trạng thái bàn
        table.status = TableStatus.OCCUPIED
        table.locked_by = None
        table.locked_at = None

        # Lưu đơn và chi tiết đơn cùng lúc
        db.session.commit()

        return jsonify({
            "message": "Xác nhận đơn hàng thành công!",
            "order_id": new_order.id,
            "table_id": table.id,
            "status": new_order.status.name
        }), 201

    except Exception:
        db.session.rollback()

        app.logger.exception("Lỗi khi tạo đơn hàng")

        return jsonify({
            "message": "Có lỗi xảy ra khi lưu đơn hàng!"
        }), 500

@app.route("/invoice")
@login_required
def invoice():

    table_id = request.args.get("table_id", type=int)
    bill_id = request.args.get("bill_id", type=int)

    if bill_id:
        bill = Bill.query.get_or_404(bill_id)

    elif table_id:
        table = DiningTable.query.get_or_404(table_id)

        bill = Bill.query.filter_by(
            diningtable_id=table_id,
            is_paid=False
        ).first()

        if not bill:
            orders = FoodOrder.query.filter(
                FoodOrder.diningtable_id == table_id,
                FoodOrder.bill_id.is_(None),
                FoodOrder.status.in_([
                    Status.READY,
                    Status.SERVED
                ])
            ).all()

            if not orders:
                return "Bàn chưa có đơn hàng hoàn thành để thanh toán", 400

            bill = Bill(
                staff_id=current_user.id,
                diningtable_id=table_id,
                total=0
            )

            db.session.add(bill)
            db.session.flush()

            total = 0

            for order in orders:
                order.bill_id = bill.id

                for detail in order.order_details:
                    total += detail.subtotal

            bill.total = total

            db.session.commit()

    else:
        return "Thiếu thông tin bàn hoặc hóa đơn", 400

    return render_template(
        "invoice.html",
        bill=bill
    )

@app.route("/api/bills/<int:bill_id>/pay", methods=["POST"])
@login_required
def pay_bill(bill_id):

    bill = Bill.query.get_or_404(bill_id)

    if bill.is_paid:
        return jsonify({
            "success": False,
            "message": "Hóa đơn đã được thanh toán"
        }), 400

    data = request.get_json() or {}
    method = data.get("method")

    methods = {
        "CASH": MethodPayment.CASH,
        "OR_CODE": MethodPayment.OR_CODE,
        "CREDIT_CARD": MethodPayment.CREDIT_CARD
    }

    if method not in methods:
        return jsonify({
            "success": False,
            "message": "Phương thức thanh toán không hợp lệ"
        }), 400

    payment = Payment(
        bill_id=bill.id,
        method=methods[method],
        paid_at=datetime.now()
    )

    bill.payment = payment
    bill.is_paid = True
    bill.paid_at = datetime.now()

    table = DiningTable.query.get(bill.diningtable_id)
    table.status = TableStatus.AVAILABLE

    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Thanh toán thành công",
        "bill_id": bill.id
    })

# @app.route("/chef")
# @login_required
# @role_required("KITCHEN")
# def order_management():
#
#     # Lấy đơn mới và đang chế biến
#     new_orders = FoodOrder.query.filter(
#         FoodOrder.active == True,
#         FoodOrder.status.in_([
#             Status.PENDING,
#             Status.COOKING
#         ])
#     ).order_by(
#         FoodOrder.order_time.desc()
#     ).all()
#
#     # Lấy đơn đã hoàn thành
#     completed_orders = FoodOrder.query.filter(
#         FoodOrder.active == True,
#         FoodOrder.status == Status.DONE
#     ).order_by(
#         FoodOrder.order_time.desc()
#     ).all()
#
#     return render_template("order_management.html", new_orders=new_orders, completed_orders=completed_orders)

@app.route("/chef")
@login_required
@role_required("KITCHEN")
def order_management():

    # Đơn mới và đang chế biến
    new_orders = FoodOrder.query.filter(
        FoodOrder.active == True,
        FoodOrder.status.in_([
            Status.PENDING,
            Status.COOKING
        ])
    ).order_by(
        FoodOrder.order_time.desc()
    ).all()

    # Đơn đã chế biến xong, chờ phục vụ
    completed_orders = FoodOrder.query.filter(
        FoodOrder.active == True,
        FoodOrder.status == Status.READY
    ).order_by(
        FoodOrder.order_time.desc()
    ).all()

    return render_template(
        "order_management.html",
        new_orders=new_orders,
        completed_orders=completed_orders
    )

@app.route("/api/orders/<int:order_id>/complete", methods=["POST"])
@login_required
@role_required("KITCHEN")
def complete_order(order_id):

    order = FoodOrder.query.filter_by(
        id=order_id,
        active=True
    ).first()

    if not order:
        return jsonify({
            "success": False,
            "message": "Không tìm thấy đơn hàng!"
        }), 404

    if order.status not in [Status.PENDING, Status.COOKING]:
        return jsonify({
            "success": False,
            "message": "Đơn hàng không thể hoàn thành!"
        }), 400

    try:
        order.status = Status.READY
        db.session.commit()

        return jsonify({
            "success": True,
            "message": "Đã hoàn thành đơn hàng!",
            "order_id": order.id,
            "table_name": order.dining_table.name,
            "status": order.status.name
        }), 200

    except Exception:
        db.session.rollback()

        app.logger.exception("Lỗi hoàn thành đơn hàng")

        return jsonify({
            "success": False,
            "message": "Không thể cập nhật đơn hàng!"
        }), 500

def redirect_by_role(user):

    # Admin
    if user.user_role == UserRole.ADMIN:
        return redirect(url_for("admin.index"))

    # Nhân viên
    if user.user_role == UserRole.USER:

        if not user.staffs:
            return None

        staff = user.staffs[0]

        if not staff.role:
            return None

        role_name = staff.role.name.upper()

        # Nhân viên bếp
        if role_name == "KITCHEN":
            return redirect(url_for("order_management"))

        # Nhân viên phục vụ
        elif role_name == "WAITER":
            return redirect(url_for("table"))

    return None

@app.route("/api/waiter/ready-orders", methods=["GET"])
@login_required
@role_required("WAITER")
def get_ready_orders():

    orders = FoodOrder.query.filter(
        FoodOrder.active == True,
        FoodOrder.status == Status.READY,
        or_(
            FoodOrder.assigned_waiter_id == None,
            FoodOrder.assigned_waiter_id == current_user.id
        )
    ).order_by(
        FoodOrder.order_time.asc()
    ).all()

    result = []

    for order in orders:
        result.append({
            "id": order.id,
            "table_name": order.dining_table.name,
            "assigned_waiter_id": order.assigned_waiter_id,
            "claimed_at": (
                order.claimed_at.strftime("%H:%M")
                if order.claimed_at else None
            ),
            "items": [
                {
                    "name": detail.dish.name,
                    "quantity": detail.quantity
                }
                for detail in order.order_details
            ]
        })

    return jsonify(result)

@app.route(
    "/api/orders/<int:order_id>/claim",
    methods=["POST"]
)
@login_required
@role_required("WAITER")
def claim_order(order_id):

    try:
        result = db.session.execute(
            update(FoodOrder)
            .where(
                FoodOrder.id == order_id,
                FoodOrder.active == True,
                FoodOrder.status == Status.READY,
                FoodOrder.assigned_waiter_id == None
            )
            .values(
                assigned_waiter_id=current_user.id,
                claimed_at=datetime.now()
            )
        )

        if result.rowcount == 0:

            db.session.rollback()

            order = db.session.get(FoodOrder, order_id)

            if not order or not order.active:
                return jsonify({
                    "success": False,
                    "message": "Không tìm thấy đơn hàng!"
                }), 404

            if order.status != Status.READY:
                return jsonify({
                    "success": False,
                    "message": "Đơn hàng chưa sẵn sàng!"
                }), 400

            return jsonify({
                "success": False,
                "message": "Đơn hàng đã được nhân viên khác nhận!"
            }), 409

        db.session.commit()

        return jsonify({
            "success": True,
            "message": "Bạn đã nhận phục vụ đơn hàng!",
            "order_id": order_id
        }), 200

    except Exception:

        db.session.rollback()

        app.logger.exception("Lỗi nhận phục vụ đơn hàng")

        return jsonify({
            "success": False,
            "message": "Không thể nhận đơn hàng!"
        }), 500

@app.route(
    "/api/orders/<int:order_id>/served",
    methods=["POST"]
)
@login_required
@role_required("WAITER")
def served_order(order_id):

    order = FoodOrder.query.filter_by(
        id=order_id,
        active=True
    ).first()

    if not order:
        return jsonify({
            "success": False,
            "message": "Không tìm thấy đơn hàng!"
        }), 404

    if order.status != Status.READY:
        return jsonify({
            "success": False,
            "message": "Đơn hàng chưa sẵn sàng!"
        }), 400

    if order.assigned_waiter_id != current_user.id:
        return jsonify({
            "success": False,
            "message": "Bạn không được phân công phục vụ đơn này!"
        }), 403

    try:
        order.status = Status.SERVED

        db.session.commit()

        return jsonify({
            "success": True,
            "message": "Đã xác nhận phục vụ thành công!"
        }), 200

    except Exception:

        db.session.rollback()

        app.logger.exception("Lỗi xác nhận phục vụ")

        return jsonify({
            "success": False,
            "message": "Không thể cập nhật trạng thái!"
        }), 500

# @app.route("/login", methods=['GET', 'POST'])
# def login_page():
#     err_msg = None
#     if request.method.__eq__('POST'):
#         username = request.form.get('username')
#         password = request.form.get('password')
#
#         user = dao.auth(username, password)
#         if user:
#             login_user(user=user)
#             if user.user_role.name == "ADMIN":
#                 return redirect(url_for("admin.index"))
#             return redirect(url_for("table"))
#         else:
#             err_msg = "Tài khoản hoặc mật khẩu không đúng!"
#
#     return render_template("login.html", err_msg=err_msg)

@app.route("/login", methods=["GET", "POST"])
def login_page():

    if current_user.is_authenticated:
        response = redirect_by_role(current_user)

        if response:
            return response

        logout_user()

    err_msg = None

    if request.method == "POST":

        username = request.form.get("username", "")
        password = request.form.get("password", "")

        user = dao.auth(username, password)

        if user:
            response = redirect_by_role(user)

            if response:
                login_user(user)
                return response

            err_msg = "Tài khoản chưa được phân quyền!"

        else:
            err_msg = "Tài khoản hoặc mật khẩu không đúng!"

    return render_template(
        "login.html",
        err_msg=err_msg
    )

# @login_manager.user_loader
# def load_user(user_id):
#     return User.query.get(user_id)

@login.user_loader
def load_user(user_id):
    return dao.get_user_by_id(user_id)

@app.route('/profile')
def profile():
    return f"Xin chào {current_user.username}"

@app.route("/logout")
def logout_my_user():
    logout_user()
    return redirect("/login")

if __name__ == "__main__":
    app.run(debug=True)

