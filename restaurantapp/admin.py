from flask_admin import Admin, expose, AdminIndexView, BaseView
from flask_admin.contrib.sqla import ModelView
from models import *
from restaurantapp import app, db
from flask_login import logout_user, current_user, login_required
from decorators import role_required
from flask import redirect, request
from datetime import datetime
from dao import get_dashboard_data

class MyAdminIndexView(AdminIndexView):
    @expose('/')
    @login_required
    @role_required("ADMIN")
    def index(self):
        return self.render('admin/index.html')

admin = Admin(
    app,
    name="Quản Lý Nhà Hàng",
    index_view=MyAdminIndexView(
        name="Dashboard",
        endpoint="admin",
        url="/admin"
    )
)

class AdminModelView(ModelView):
    list_template = 'admin/model/mylist.html'
    column_display_actions = False

    def is_accessible(self) -> bool:
        return current_user.is_authenticated and current_user.user_role == UserRole.ADMIN

class ReadOnlyModelaView(AdminModelView):
    can_create = False
    can_delete = False
    can_edit = False

class UserView(AdminModelView):
    column_list = ['name', 'username', 'password', 'user_role', 'active']
    column_labels = {'user_role': 'User Role'}

class StaffView(AdminModelView):
    column_list = ['user', 'phone', 'email', 'role']

class RoleView(AdminModelView):
    column_list = ['name']

class CategoryView(AdminModelView):
    column_list = ['name']

class DiningTableView(AdminModelView):
    column_list = ['name', 'is_available']

class DishView(AdminModelView):
    column_list = ['name', 'price', 'image_url', 'category_id']

class FoodOrderView(ReadOnlyModelaView):
    column_list = ['staff_id', 'diningtable_id', 'status', 'order_time']

class OrderDetailView(ReadOnlyModelaView):
    column_list = ['order_id', 'dish_id', 'quantity', 'note']

class BillView(ReadOnlyModelaView):
    column_list = ['staff_id', 'total', 'is_paid']

class PaymentView(ReadOnlyModelaView):
    column_list = ['bill_id', 'method']

class MyLogoutView(BaseView):
    @expose("/")
    def index(self):
        logout_user()
        return redirect("/admin")
    def is_accessible(self) -> bool:
        return current_user.is_authenticated

class MyStatView(BaseView):
    @expose("/")
    @login_required
    @role_required("ADMIN")
    def index(self):
        try:
            start_date = datetime.strptime(request.args.get("start_date"), "%Y-%m-%d").date() if request.args.get("start_date") else None
            end_date = datetime.strptime(request.args.get("end_date"), "%Y-%m-%d").date() if request.args.get("end_date") else None
        except ValueError:
            start_date = None
            end_date = None

        food_period = request.args.get("food_period", "week")
        data = get_dashboard_data(start_date, end_date, food_period)

        def format_vnd(value):
            return f"{value:,.0f}".replace(",", ".") + "vnd"

        data.update({
            "today_revenue": format_vnd(data["today_revenue"]),
            "yesterday_revenue": format_vnd(data["yesterday_revenue"]),
            "total_revenue": format_vnd(data["total_revenue"]),
            "average_order": format_vnd(data["average_order"]),
            "revenue_change": f"{abs(data['revenue_change']):.1f}%" if data["revenue_change"] is not None else "Chưa có dữ liệu",
            "revenue_change_negative": data["revenue_change"] is not None and data["revenue_change"] < 0
        })

        return self.render("admin/stats.html", **data)

    def is_accessible(self):
        return current_user.is_authenticated and current_user.user_role == UserRole.ADMIN

admin.add_view(CategoryView(Category, db.session))
admin.add_view(UserView(User, db.session))
admin.add_view(StaffView(Staff, db.session))
admin.add_view(RoleView(Role, db.session))
admin.add_view(DiningTableView(DiningTable, db.session))
admin.add_view(DishView(Dish, db.session))
admin.add_view(FoodOrderView(FoodOrder, db.session))
admin.add_view(OrderDetailView(OrderDetail, db.session))
admin.add_view(BillView(Bill, db.session))
admin.add_view(PaymentView(Payment, db.session))
admin.add_view(MyStatView(name="Thống kê - Báo cáo"))
admin.add_view(MyLogoutView(name="Đăng xuất"))