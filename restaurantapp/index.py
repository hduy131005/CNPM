from flask import jsonify, render_template, request, redirect, url_for, session
from restaurantapp import login, socketio
import dao
import admin
from flask_login import login_user, logout_user, current_user, login_required
from decorators import role_required
from flask_socketio import join_room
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

    return render_template("table_list.html", tables=tables, floors=floors, **statistics)

@app.route("/menu")
@role_required("WAITER")
@login_required
def menu():
    table_id = request.args.get('table_id', type=int)
    categories = dao.get_categories()
    dishes = dao.get_dishes()

    return render_template("menu.html", table_id=table_id, categories=categories, dishes=dishes)

@app.route('/order')
@role_required("WAITER")
@login_required
def order():
    cart = session.get("cart", [])
    table_id = session.get("table_id")

    if not cart:
        return render_template(
            "order.html",
            cart=[],
            total_price=0,
            table_id=table_id
        )

    # Lấy thông tin món ăn từ database
    cart_items = []
    total_price = 0

    for item in cart:

        dish = dao.get_active_dish_by_id(item["id"])

        if not dish:
            continue

        quantity = int(item["quantity"])

        subtotal = dish.price * quantity
        total_price += subtotal

        cart_items.append({
            "dish": dish,
            "quantity": quantity,
            "note": item.get("note", ""),
            "subtotal": subtotal
        })

    return render_template("order.html", cart=cart_items, total_price=total_price, table_id=table_id)

@app.route("/api/carts", methods=["POST"])
@login_required
@role_required("WAITER")
def save_cart():
    data = request.get_json(silent=True) or {}

    table_id = data.get("tableId")
    items = data.get("items")

    if not table_id or not isinstance(items, list) or not items:
        return jsonify({
            "success": False,
            "message": "Giỏ hàng không hợp lệ!"
        }), 400

    try:
        table_id = int(table_id)
    except (TypeError, ValueError):
        return jsonify({
            "success": False,
            "message": "Mã bàn không hợp lệ!"
        }), 400

    table = dao.get_active_table_by_id(table_id)

    if not table:
        return jsonify({
            "success": False,
            "message": "Không tìm thấy bàn!"
        }), 404

    cart = []

    for item in items:
        if not isinstance(item, dict):
            return jsonify({
                "success": False,
                "message": "Thông tin món ăn không hợp lệ!"
            }), 400

        dish_id = item.get("id")
        quantity = item.get("quantity")
        note = item.get("note", "")

        if (
            not isinstance(dish_id, int)
            or isinstance(dish_id, bool)
            or not isinstance(quantity, int)
            or isinstance(quantity, bool)
            or quantity <= 0
        ):
            return jsonify({
                "success": False,
                "message": "Mã món hoặc số lượng không hợp lệ!"
            }), 400

        if not isinstance(note, str) or len(note) > 50:
            return jsonify({
                "success": False,
                "message": "Ghi chú không hợp lệ!"
            }), 400

        dish = dao.get_active_dish_by_id(dish_id)

        if not dish:
            return jsonify({
                "success": False,
                "message": "Món ăn không tồn tại hoặc đã ngừng bán!"
            }), 400

        cart.append({
            "id": dish_id,
            "quantity": quantity,
            "note": note.strip()
        })

    session["cart"] = cart
    session["table_id"] = table.id
    session.modified = True

    return jsonify({
        "success": True,
        "message": "Đã cập nhật giỏ hàng!"
    }), 200

@app.route("/api/orders", methods=["POST"])
@role_required("WAITER")
@login_required
def create_order():
    table_id = session.get("table_id")
    items = session.get("cart", [])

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

    table = dao.get_active_table_by_id(table_id)

    if not table:
        return jsonify({
            "message": "Không tìm thấy bàn!"
        }), 404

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

            dish = dao.get_active_dish_by_id(dish_id)

            if not dish:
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

        # Cập nhật trạng thái bàn sau khi tạo đơn thành công
        table.status = TableStatus.OCCUPIED
        db.session.commit()
        session.pop("cart", None)
        session.pop("table_id", None)

        # Cập nhật trạng thái bàn cho tất cả nhân viên phục vụ
        socketio.emit(
            "table_updated",
            {
                "table_id": table.id,
                "table_name": table.name,
                "status": "OCCUPIED"
            },
            to="waiters"
        )

        socketio.emit(
            "new_order",
            {
                "id": new_order.id,
                "table_id": table.id,
                "table_name": table.name,
                "staff_name": current_user.username,
                "status": new_order.status.name,
                "order_time": new_order.order_time.strftime("%H:%M"),
                "items": [
                    {
                        "name": item["dish"].name,
                        "quantity": item["quantity"],
                        "note": item["note"]
                    }
                    for item in order_items
                ]
            },
            to="kitchen"
        )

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

@socketio.on("connect")
def handle_user_connect(auth=None):

    if not current_user.is_authenticated:
        return False

    staff_roles = [
        staff.role.name.upper()
        for staff in current_user.staffs
        if staff.role
    ]

    if "KITCHEN" in staff_roles:
        join_room("kitchen")

    elif "WAITER" in staff_roles:
        join_room("waiters")

    else:
        return False

def calculate_bill_amount(bill):
    subtotal = sum(
        float(detail.subtotal or 0)
        for order in bill.food_orders
        for detail in order.order_details
    )

    vat = round(subtotal * 0.10)

    discount = 0
    if subtotal > 500000:
        discount = round(subtotal * 0.05)

    grand_total = subtotal + vat - discount

    return {
        "subtotal": subtotal,
        "vat": vat,
        "discount": discount,
        "grand_total": grand_total
    }

@app.route("/invoice")
@login_required
def invoice():
    table_id = request.args.get("table_id", type=int)
    bill_id = request.args.get("bill_id", type=int)

    if bill_id:
        bill = dao.get_bill_by_id(bill_id)

        if not bill:
            return "Không tìm thấy hóa đơn!", 404

    elif table_id:
        table = DiningTable.query.get_or_404(table_id)

        bill = dao.get_unpaid_bill_by_table(table_id)

        try:
            orders = dao.get_unbilled_orders_by_table(table_id)

            if not bill:
                if not orders:
                    return "Bàn chưa có đơn hàng hoàn thành để thanh toán", 400

                bill = Bill(
                    staff_id=current_user.id,
                    diningtable_id=table_id,
                    total=0,
                    is_paid=False
                )

                db.session.add(bill)
                db.session.flush()

            for order in orders:
                order.bill_id = bill.id

            db.session.flush()

            amounts = calculate_bill_amount(bill)

            # Bill.total lưu tổng tiền món ăn trước VAT và giảm giá
            bill.total = amounts["subtotal"]

            db.session.commit()

        except Exception:
            db.session.rollback()
            app.logger.exception("Lỗi cập nhật hóa đơn")

            return "Không thể cập nhật hóa đơn!", 500

    else:
        return "Thiếu thông tin bàn hoặc hóa đơn", 400

    amounts = calculate_bill_amount(bill)

    return render_template(
        "invoice.html",
        bill=bill,
        subtotal=amounts["subtotal"],
        vat=amounts["vat"],
        discount=amounts["discount"],
        grand_total=amounts["grand_total"]
    )

@app.route("/api/bills/<int:bill_id>/pay", methods=["POST"])
@login_required
def pay_bill(bill_id):

    bill = dao.get_bill_by_id(bill_id)

    if not bill:
        return jsonify({
            "success": False,
            "message": "Không tìm thấy hóa đơn!"
        }), 404

    if bill.is_paid:
        return jsonify({
            "success": False,
            "message": "Hóa đơn đã được thanh toán!"
        }), 400

    data = request.get_json(silent=True) or {}
    method = data.get("method")

    methods = {
        "CASH": MethodPayment.CASH,
        "OR_CODE": MethodPayment.OR_CODE,
        "CREDIT_CARD": MethodPayment.CREDIT_CARD
    }

    if method not in methods:
        return jsonify({
            "success": False,
            "message": "Phương thức thanh toán không hợp lệ!"
        }), 400

    try:
        # Tính lại số tiền từ chi tiết hóa đơn
        amounts = calculate_bill_amount(bill)

        bill.total = amounts["subtotal"]

        payment = Payment(
            bill_id=bill.id,
            method=methods[method],
            paid_at=datetime.now()
        )

        bill.payment = payment
        bill.is_paid = True
        bill.paid_at = datetime.now()

        table = db.session.get(
            DiningTable,
            bill.diningtable_id
        )

        if table:
            table.status = TableStatus.AVAILABLE

        db.session.commit()

        if table:
            socketio.emit(
                "table_updated",
                {
                    "table_id": table.id,
                    "table_name": table.name,
                    "status": "AVAILABLE"
                },
                to="waiters"
            )

        return jsonify({
            "success": True,
            "message": "Thanh toán thành công!",
            "bill_id": bill.id,
            "subtotal": amounts["subtotal"],
            "vat": amounts["vat"],
            "discount": amounts["discount"],
            "grand_total": amounts["grand_total"]
        }), 200

    except Exception:
        db.session.rollback()

        app.logger.exception("Lỗi thanh toán hóa đơn")

        return jsonify({
            "success": False,
            "message": "Không thể thanh toán hóa đơn!"
        }), 500

@app.route("/chef")
@login_required
@role_required("KITCHEN")
def order_management():

    # Đơn mới và đang chế biến
    new_orders = dao.get_kitchen_new_orders()

    # Đơn đã chế biến xong, chờ phục vụ
    completed_orders = dao.get_kitchen_completed_orders()

    return render_template("kitchen_orders.html", new_orders=new_orders, completed_orders=completed_orders)

@app.route("/api/orders/<int:order_id>/complete", methods=["POST"])
@login_required
@role_required("KITCHEN")
def complete_order(order_id):

    order = dao.get_active_order_by_id(order_id)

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

        socketio.emit(
            "order_ready",
            {
                "order_id": order.id,
                "table_name": order.dining_table.name,
                "status": order.status.name,
                "items": [
                    {
                        "name": detail.dish.name,
                        "quantity": detail.quantity
                    }
                    for detail in order.order_details
                ]
            },
            to="waiters"
        )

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

    orders = dao.get_ready_orders_for_waiter(current_user.id)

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

@app.route("/api/orders/<int:order_id>/claim", methods=["POST"])
@login_required
@role_required("WAITER")
def claim_order(order_id):

    try:
        result = dao.claim_order(
            order_id,
            current_user.id,
            datetime.now()
        )

        if result == 0:

            db.session.rollback()

            order = dao.get_active_order_by_id(order_id)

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

            return jsonify({
                "success": False,
                "message": "Đơn hàng đã được nhân viên khác nhận!"
            }), 409

        db.session.commit()

        socketio.emit(
            "order_claimed",
            {
                "order_id": order_id,
                "waiter_id": current_user.id
            },
            to="waiters"
        )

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


@app.route("/api/orders/<int:order_id>/served", methods=["POST"])
@login_required
@role_required("WAITER")
def served_order(order_id):

    order = dao.get_active_order_by_id(order_id)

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

        event_data = {
            "order_id": order.id,
            "waiter_id": current_user.id
        }

        # Thông báo cho trang quản lý bếp
        socketio.emit(
            "order_served",
            event_data,
            to="kitchen"
        )

        # Thông báo cho các nhân viên phục vụ
        socketio.emit(
            "order_served",
            event_data,
            to="waiters"
        )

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

    return render_template("login.html", err_msg=err_msg)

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
    socketio.run(
        app,
        debug=True,
        allow_unsafe_werkzeug=True
    )

