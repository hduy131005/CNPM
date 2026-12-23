from sqlalchemy import or_, update, func
from datetime import datetime, date, time, timedelta
from restaurantapp import app, db
from models import Category, User, DiningTable, TableStatus, Dish, Staff, Role, UserRole, Bill, FoodOrder, OrderDetail, Status
import hashlib

def add_admin(name, username, password):
    password = hashlib.md5(password.encode("utf-8")).hexdigest()
    user = User(name=name, username=username, password=password, user_role=UserRole.ADMIN)

    db.session.add(user)
    db.session.commit()

    return user


def add_staff(name, username, password, phone, email, role_name):
    password = hashlib.md5(password.encode("utf-8")).hexdigest()

    role = Role.query.filter_by(name=role_name.upper(),active=True).first()

    if not role:
        raise ValueError("Chức vụ không tồn tại!")

    user = User(name=name, username=username, password=password, user_role=UserRole.USER)

    db.session.add(user)
    db.session.flush()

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

def _get_date_range(start_date, end_date):
    if isinstance(start_date, datetime):
        start_date = start_date.date()
    if isinstance(end_date, datetime):
        end_date = end_date.date()
    if not start_date or not end_date:
        raise ValueError("Ngày không được để trống")
    if start_date > end_date:
        raise ValueError("Ngày bắt đầu không được lớn hơn ngày kết thúc")
    return datetime.combine(start_date, time.min), datetime.combine(end_date + timedelta(days=1), time.min)


def _get_paid_revenue(start, end):
    return float(db.session.query(func.coalesce(func.sum(Bill.total), 0)).filter(
        Bill.is_paid.is_(True), Bill.paid_at >= start, Bill.paid_at < end).scalar() or 0)


def get_today_revenue():
    today = date.today()
    start, end = _get_date_range(today, today)
    return _get_paid_revenue(start, end)


def get_yesterday_revenue():
    yesterday = date.today() - timedelta(days=1)
    start, end = _get_date_range(yesterday, yesterday)
    return _get_paid_revenue(start, end)


def get_revenue_change():
    today = get_today_revenue()
    yesterday = get_yesterday_revenue()
    if yesterday == 0:
        return None
    return round((today - yesterday) / yesterday * 100, 1)


def get_today_order_count():
    today = date.today()
    start, end = _get_date_range(today, today)
    return db.session.query(func.count(Bill.id)).filter(
        Bill.is_paid.is_(True), Bill.paid_at >= start, Bill.paid_at < end).scalar() or 0


def get_average_order():
    count = get_today_order_count()
    return round(get_today_revenue() / count, 2) if count else 0


def get_total_revenue(start_date, end_date):
    start, end = _get_date_range(start_date, end_date)
    return _get_paid_revenue(start, end)


def get_daily_revenue(start_date, end_date):
    start, end = _get_date_range(start_date, end_date)
    results = db.session.query(
        func.date(Bill.paid_at).label("revenue_date"),
        func.sum(Bill.total).label("revenue")).filter(
        Bill.is_paid.is_(True), Bill.paid_at >= start, Bill.paid_at < end
    ).group_by(func.date(Bill.paid_at)).order_by(func.date(Bill.paid_at)).all()
    revenue_map = {row.revenue_date: float(row.revenue or 0) for row in results}
    current = start_date.date() if isinstance(start_date, datetime) else start_date
    last = end_date.date() if isinstance(end_date, datetime) else end_date
    daily_data = []

    while current <= last:
        daily_data.append({
            "date": current.strftime("%d/%m"),
            "revenue": revenue_map.get(current, 0)
        })
        current += timedelta(days=1)

    return daily_data


def get_food_sales(start_date, end_date):
    start, end = _get_date_range(start_date, end_date)
    results = db.session.query(Dish.id, Dish.name, func.sum(OrderDetail.quantity).label("total_quantity")).select_from(Bill).join(
        FoodOrder, FoodOrder.bill_id == Bill.id).join(
        OrderDetail, OrderDetail.order_id == FoodOrder.id).join(
        Dish, Dish.id == OrderDetail.dish_id).filter(
        Bill.is_paid.is_(True), Bill.paid_at >= start, Bill.paid_at < end).group_by(
        Dish.id, Dish.name).order_by(func.sum(OrderDetail.quantity).desc()).all()

    return [{"id": row.id, "name": row.name, "quantity": int(row.total_quantity or 0)} for row in results]


def get_food_period_range(period="week"):
    today = date.today()
    if period == "week":
        return today - timedelta(days=today.weekday()), today
    if period == "month":
        return today.replace(day=1), today
    if period == "year":
        return today.replace(month=1, day=1), today
    return today - timedelta(days=today.weekday()), today


def get_dashboard_data(start_date=None, end_date=None, food_period="week"):
    today = date.today()
    start_date = start_date or today - timedelta(days=today.weekday())
    end_date = end_date or today

    today_revenue = get_today_revenue()
    yesterday_revenue = get_yesterday_revenue()
    daily_data = get_daily_revenue(start_date, end_date)
    food_start, food_end = get_food_period_range(food_period)
    food_data = get_food_sales(food_start, food_end)
    today_count = get_today_order_count()

    return {
        "today_revenue": today_revenue,
        "yesterday_revenue": yesterday_revenue,
        "revenue_change": get_revenue_change(),
        "today_orders": today_count,
        "average_order": round(today_revenue / today_count, 2) if today_count else 0,
        "total_revenue": sum(item["revenue"] for item in daily_data),
        "revenue_labels": [item["date"] for item in daily_data],
        "revenue_data": [item["revenue"] for item in daily_data],
        "food_names": [item["name"] for item in food_data],
        "food_values": [item["quantity"] for item in food_data],
        "start_date": start_date.strftime("%Y-%m-%d"),
        "end_date": end_date.strftime("%Y-%m-%d"),
        "food_period": food_period
    }

# if __name__== "__main__":
#     with app.app_context():
#         print(add_admin(name="Administrator",username="admin",password="123"))
#         print(add_kitchen_staff(name="Nhân viên bếp",username="bep01",password="123",phone="0900000001",email="bep01@gmail.com"))
#         print(add_waiter(name="Nhân viên phục vụ",username="pv01",password="123",phone="0900000002",email="pv01@gmail.com"))
#         print(add_waiter(name="Nhân viên phục vụ",username="pv02",password="123",phone="0900000003",email="pv02@gmail.com"))