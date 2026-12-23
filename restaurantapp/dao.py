from sqlalchemy import or_, update
from restaurantapp import app, db
from models import Category, User, DiningTable, TableStatus, Dish, Staff, Role, UserRole, Bill, FoodOrder, Status
import hashlib

def add_admin(name, username, password):
    password = hashlib.md5(password.encode("utf-8")).hexdigest()
    user = User(name=name, username=username, password=password, user_role=UserRole.ADMIN)

    db.session.add(user)
    db.session.commit()

    return user


def add_staff(name, username, password, phone, email, role_name):
    password = hashlib.md5(password.encode("utf-8")).hexdigest()

    # Kiểm tra chức vụ
    role = Role.query.filter_by(name=role_name.upper(),active=True).first()

    if not role:
        raise ValueError("Chức vụ không tồn tại!")

    # Tạo tài khoản
    user = User(name=name, username=username, password=password, user_role=UserRole.USER)

    db.session.add(user)
    db.session.flush()

    # Tạo thông tin nhân viên
    staff = Staff(user_id=user.id, phone=phone, email=email, role_id=role.id)

    db.session.add(staff)
    db.session.commit()

    return user


def add_kitchen_staff(name, username, password, phone, email):
    return add_staff( name, username, password, phone, email, "KITCHEN")


def add_waiter(name, username, password, phone, email):
    return add_staff( name, username, password, phone, email, "WAITER")

def auth(username, password):
    password = hashlib.md5(password.strip().encode('utf-8')).hexdigest()
    return User.query.filter(User.username.__eq__(username.strip()), User.password.__eq__(password)).first()

def get_user_by_id(user_id):
    return User.query.get(user_id)

def get_tables():
    return DiningTable.query.filter_by(active=True).order_by(DiningTable.floor.asc(),DiningTable.id.asc()).all()

def get_table_statistics():
    active_tables = DiningTable.query.filter_by(active=True)
    total_tables = active_tables.count()

    available_count = active_tables.filter(DiningTable.status == TableStatus.AVAILABLE).count()

    occupied_count = active_tables.filter(DiningTable.status == TableStatus.OCCUPIED).count()

    return {
        "total_tables": total_tables,
        "available_count": available_count,
        "occupied_count": occupied_count,
    }

def get_categories():
    return Category.query.filter_by(active=True).all()

def get_dishes():
    return Dish.query.filter_by(active=True).all()

def get_dishes_by_category(category_id):
    return Dish.query.filter_by(category_id=category_id, active=True).all()

def get_active_table_by_id(table_id):
    return DiningTable.query.filter_by(id=table_id, active=True).first()

def get_active_dish_by_id(dish_id):
    return Dish.query.filter_by(id=dish_id, active=True).first()

def get_bill_by_id(bill_id):
    return db.session.get(Bill, bill_id)

def get_unpaid_bill_by_table(table_id):
    return Bill.query.filter_by(diningtable_id=table_id, is_paid=False).first()

def get_unbilled_orders_by_table(table_id):
    return FoodOrder.query.filter(
        FoodOrder.diningtable_id == table_id,
        FoodOrder.bill_id.is_(None),
        FoodOrder.active == True,
        FoodOrder.status.in_([
            Status.READY,
            Status.SERVED
        ])
    ).all()

def get_kitchen_new_orders():
    return FoodOrder.query.filter(
        FoodOrder.active == True,
        FoodOrder.status.in_([
            Status.PENDING,
            Status.COOKING
        ])
    ).order_by(
        FoodOrder.order_time.desc()
    ).all()


def get_kitchen_completed_orders():
    return FoodOrder.query.filter(
        FoodOrder.active == True,
        FoodOrder.status == Status.READY
    ).order_by(
        FoodOrder.order_time.desc()
    ).all()

def get_ready_orders_for_waiter(waiter_id):
    return FoodOrder.query.filter(
        FoodOrder.active == True,
        FoodOrder.status == Status.READY,
        or_(
            FoodOrder.assigned_waiter_id == None,
            FoodOrder.assigned_waiter_id == waiter_id
        )
    ).order_by(
        FoodOrder.order_time.asc()
    ).all()

def get_active_order_by_id(order_id):
    return FoodOrder.query.filter_by(id=order_id, active=True).first()

def claim_order(order_id, waiter_id, claimed_at):
    result = db.session.execute(
        update(FoodOrder)
        .where(
            FoodOrder.id == order_id,
            FoodOrder.active == True,
            FoodOrder.status == Status.READY,
            FoodOrder.assigned_waiter_id == None
        )
        .values(
            assigned_waiter_id=waiter_id,
            claimed_at=claimed_at
        )
    )

    return result.rowcount

# if __name__== "__main__":
#     with app.app_context():
#         print(add_admin(name="Administrator",username="admin",password="123"))
#         print(add_kitchen_staff(name="Nhân viên bếp",username="bep01",password="123",phone="0900000001",email="bep01@gmail.com"))
#         print(add_waiter(name="Nhân viên phục vụ",username="pv01",password="123",phone="0900000002",email="pv01@gmail.com"))
#         print(add_waiter(name="Nhân viên phục vụ",username="pv02",password="123",phone="0900000003",email="pv02@gmail.com"))