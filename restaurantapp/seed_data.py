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
        {"name": "Table 01", "floor": 1},
        {"name": "Table 02", "floor": 1},
        {"name": "Table 03", "floor": 1},
        {"name": "Table 04", "floor": 1},
        {"name": "Table 05", "floor": 1},
        {"name": "Table 06", "floor": 1},

        {"name": "Table 07", "floor": 2},
        {"name": "Table 08", "floor": 2},
        {"name": "Table 09", "floor": 2},
        {"name": "Table 10", "floor": 2},
        {"name": "Table 11", "floor": 2},
        {"name": "Table 12", "floor": 2},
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
                status=TableStatus.AVAILABLE,
                active=True
            )

            db.session.add(table)
            added += 1

        else:
            # Đưa tất cả bàn về trạng thái trống
            existing_table.status = TableStatus.AVAILABLE

    db.session.commit()

    print(f"Đã thêm {added} bàn mới.")
    print("Tất cả bàn hiện tại đều ở trạng thái AVAILABLE.")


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
        # KHAI VỊ
        {
            "name": "Gỏi cuốn tôm thịt",
            "price": 85000,
            "category": "Khai vị",
            "image_url": "https://images.unsplash.com/photo-1547592180-85f173990554?w=800"
        },
        {
            "name": "Súp cua",
            "price": 65000,
            "category": "Khai vị",
            "image_url": "https://images.unsplash.com/photo-1547592166-23ac45744acd?w=800"
        },
        {
            "name": "Salad cá hồi",
            "price": 120000,
            "category": "Khai vị",
            "image_url": "https://images.unsplash.com/photo-1512621776951-a57141f2eefd?w=800"
        },

        # MÓN CHÍNH
        {
            "name": "Bò bít tết",
            "price": 320000,
            "category": "Món chính",
            "image_url": "https://images.unsplash.com/photo-1600891964092-4316c288032e?w=800"
        },
        {
            "name": "Cơm chiên hải sản",
            "price": 150000,
            "category": "Món chính",
            "image_url": "https://images.unsplash.com/photo-1603133872878-684f208fb84b?w=800"
        },
        {
            "name": "Mì Ý bò bằm",
            "price": 180000,
            "category": "Món chính",
            "image_url": "https://images.unsplash.com/photo-1555949258-eb67b1ef0ceb?w=800"
        },

        # HẢI SẢN
        {
            "name": "Tôm hùm nướng",
            "price": 890000,
            "category": "Hải sản",
            "image_url": "https://images.unsplash.com/photo-1559737558-2f5a35f4523b?w=800"
        },
        {
            "name": "Cua rang me",
            "price": 450000,
            "category": "Hải sản",
            "image_url": "https://images.unsplash.com/photo-1559737558-2f5a35f4523b?w=800"
        },

        # MÓN NƯỚNG
        {
            "name": "Mực nướng sa tế",
            "price": 220000,
            "category": "Món nướng",
            "image_url": "https://images.unsplash.com/photo-1544025162-d76694265947?w=800"
        },
        {
            "name": "Sườn nướng BBQ",
            "price": 280000,
            "category": "Món nướng",
            "image_url": "https://images.unsplash.com/photo-1544025162-d76694265947?w=800"
        },

        # LẨU
        {
            "name": "Lẩu thái hải sản",
            "price": 450000,
            "category": "Lẩu",
            "image_url": "https://images.unsplash.com/photo-1569718212165-3a8278d5f624?w=800"
        },
        {
            "name": "Lẩu bò",
            "price": 380000,
            "category": "Lẩu",
            "image_url": "https://images.unsplash.com/photo-1547592180-85f173990554?w=800"
        },

        # TRÁNG MIỆNG
        {
            "name": "Bánh flan",
            "price": 35000,
            "category": "Tráng miệng",
            "image_url": "https://images.unsplash.com/photo-1488477181946-6428a0291777?w=800"
        },
        {
            "name": "Trái cây tổng hợp",
            "price": 80000,
            "category": "Tráng miệng",
            "image_url": "https://images.unsplash.com/photo-1490474418585-ba9bad8fd0ea?w=800"
        },

        # ĐỒ UỐNG
        {
            "name": "Nước cam ép",
            "price": 45000,
            "category": "Đồ uống",
            "image_url": "https://images.unsplash.com/photo-1613478223719-2ab802602423?w=800"
        },
        {
            "name": "Trà đào",
            "price": 40000,
            "category": "Đồ uống",
            "image_url": "https://images.unsplash.com/photo-1556679343-c7306c1976bc?w=800"
        },

        # RƯỢU
        {
            "name": "Rượu vang đỏ",
            "price": 650000,
            "category": "Rượu",
            "image_url": "https://images.unsplash.com/photo-1510812431401-41d2bd2722f3?w=800"
        }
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
                image_url=item["image_url"],
                category_id=category_dict[item["category"]].id,
                active=True
            )

            db.session.add(dish)
            added_dishes += 1

        else:
            # Cập nhật hình ảnh cho món đã tồn tại
            existing_dish.image_url = item["image_url"]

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
                f"{dish.price:,.0f} VNĐ | "
                f"{dish.image_url}"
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

            db.create_all()

            create_tables()
            create_menu()
            create_roles()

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
