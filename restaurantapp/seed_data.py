
from restaurantapp import app, db
from restaurantapp.models import (
    DiningTable,
    TableStatus,
    Category,
    Dish,
    Role
)


def create_tables():
    """Khởi tạo dữ liệu bàn ăn."""

    tables = [
        {"name": "Table 01", "floor": 1, "status": TableStatus.AVAILABLE},
        {"name": "Table 02", "floor": 1, "status": TableStatus.OCCUPIED},
        {"name": "Table 03", "floor": 1, "status": TableStatus.AVAILABLE},
        {"name": "Table 04", "floor": 1, "status": TableStatus.AVAILABLE},
        {"name": "Table 05", "floor": 1, "status": TableStatus.OCCUPIED},
        {"name": "Table 06", "floor": 1, "status": TableStatus.AVAILABLE},

        {"name": "Table 07", "floor": 2, "status": TableStatus.OCCUPIED},
        {"name": "Table 08", "floor": 2, "status": TableStatus.AVAILABLE},
        {"name": "Table 09", "floor": 2, "status": TableStatus.AVAILABLE},
        {"name": "Table 10", "floor": 2, "status": TableStatus.OCCUPIED},
        {"name": "Table 11", "floor": 2, "status": TableStatus.AVAILABLE},
        {"name": "Table 12", "floor": 2, "status": TableStatus.OCCUPIED},
    ]

    added = 0

    for item in tables:
        existing_table = DiningTable.query.filter_by(
            name=item["name"]
        ).first()

        if existing_table is None:
            table = DiningTable(
                name=item["name"],
                floor=item["floor"],
                status=item["status"],
                active=True
            )

            db.session.add(table)
            added += 1

    db.session.commit()

    print(f"Đã thêm {added} bàn mới.")


def create_menu():
    """Khởi tạo danh mục và món ăn."""

    categories = [
        "Khai vị",
        "Món chính",
        "Hải sản",
        "Món nướng",
        "Lẩu",
        "Tráng miệng",
        "Đồ uống",
        "Rượu"
    ]

    category_dict = {}
    added_categories = 0

    for name in categories:
        category = Category.query.filter_by(
            name=name
        ).first()

        if category is None:
            category = Category(
                name=name,
                active=True
            )

            db.session.add(category)
            db.session.flush()

            added_categories += 1

        category_dict[name] = category

    dishes = [
        {"name": "Gỏi cuốn tôm thịt", "price": 85000, "category": "Khai vị"},
        {"name": "Súp cua", "price": 65000, "category": "Khai vị"},
        {"name": "Salad cá hồi", "price": 120000, "category": "Khai vị"},

        {"name": "Bò bít tết", "price": 320000, "category": "Món chính"},
        {"name": "Cơm chiên hải sản", "price": 150000, "category": "Món chính"},
        {"name": "Mì Ý bò bằm", "price": 180000, "category": "Món chính"},

        {"name": "Tôm hùm nướng", "price": 890000, "category": "Hải sản"},
        {"name": "Cua rang me", "price": 450000, "category": "Hải sản"},

        {"name": "Mực nướng sa tế", "price": 220000, "category": "Món nướng"},
        {"name": "Sườn nướng BBQ", "price": 280000, "category": "Món nướng"},

        {"name": "Lẩu thái hải sản", "price": 450000, "category": "Lẩu"},
        {"name": "Lẩu bò", "price": 380000, "category": "Lẩu"},

        {"name": "Bánh flan", "price": 35000, "category": "Tráng miệng"},
        {"name": "Trái cây tổng hợp", "price": 80000, "category": "Tráng miệng"},

        {"name": "Nước cam ép", "price": 45000, "category": "Đồ uống"},
        {"name": "Trà đào", "price": 40000, "category": "Đồ uống"},

        {"name": "Rượu vang đỏ", "price": 650000, "category": "Rượu"}
    ]

    added_dishes = 0

    for item in dishes:
        existing_dish = Dish.query.filter_by(
            name=item["name"]
        ).first()

        if existing_dish is None:
            dish = Dish(
                name=item["name"],
                price=item["price"],
                image_url="",
                category_id=category_dict[item["category"]].id,
                active=True
            )

            db.session.add(dish)
            added_dishes += 1

    db.session.commit()

    print(f"Đã thêm {added_categories} danh mục mới.")
    print(f"Đã thêm {added_dishes} món ăn mới.")


def create_roles():
    """Khởi tạo dữ liệu chức vụ nhân viên."""

    roles = [
        "ADMIN",
        "MANAGER",
        "WAITER",
        "KITCHEN"
    ]

    added = 0

    for name in roles:
        existing_role = Role.query.filter_by(
            name=name
        ).first()

        if existing_role is None:
            role = Role(name=name)

            db.session.add(role)
            added += 1

    db.session.commit()

    print(f"Đã thêm {added} chức vụ mới.")

    print("\nDANH SÁCH CHỨC VỤ:")

    all_roles = Role.query.order_by(
        Role.id
    ).all()

    for role in all_roles:
        print(
            f"ID: {role.id} | "
            f"Chức vụ: {role.name}"
        )


def show_database():
    """Hiển thị dữ liệu hiện tại trong database."""

    print("\n========== DANH SÁCH BÀN ==========")

    all_tables = DiningTable.query.order_by(
        DiningTable.floor,
        DiningTable.id
    ).all()

    for table in all_tables:
        print(
            f"{table.name} | "
            f"Tầng {table.floor} | "
            f"{table.status.name}"
        )

    print("\n========== DANH SÁCH MENU ==========")

    all_categories = Category.query.order_by(
        Category.id
    ).all()

    for category in all_categories:
        print(f"\n[{category.name}]")

        dishes = Dish.query.filter_by(
            category_id=category.id,
            active=True
        ).all()

        for dish in dishes:
            print(
                f"{dish.name} | "
                f"{dish.price:,.0f} VNĐ"
            )

    print("\n========== DANH SÁCH CHỨC VỤ ==========")

    all_roles = Role.query.order_by(
        Role.id
    ).all()

    for role in all_roles:
        print(
            f"ID: {role.id} | "
            f"Chức vụ: {role.name}"
        )


def initialize_database():
    """Khởi tạo toàn bộ dữ liệu database."""

    with app.app_context():
        try:
            print("\n========== KHỞI TẠO DATABASE ==========")

            # Tạo các bảng nếu chưa tồn tại
            db.create_all()

            # Tạo dữ liệu bàn
            create_tables()

            # Tạo danh mục và món ăn
            create_menu()

            # Tạo dữ liệu chức vụ
            create_roles()

            # Hiển thị dữ liệu
            show_database()

            print("\n========== KHỞI TẠO HOÀN TẤT ==========")

        except Exception as e:
            db.session.rollback()

            print(f"Lỗi khởi tạo database: {e}")

            raise

        finally:
            db.session.remove()


if __name__ == "__main__":
    initialize_database()
