
// =====================================
// DOM ELEMENTS
// =====================================

const itemsContainer = document.getElementById("checkoutItems");
const totalPriceElement = document.getElementById("totalPrice");

const confirmModal = document.getElementById("confirmModal");
const confirmMessage = document.getElementById("confirmMessage");

const backBtn = document.getElementById("backBtn");
const payBtn = document.getElementById("payBtn");
const cancelPayBtn = document.getElementById("cancelPayBtn");
const confirmPayBtn = document.getElementById("confirmPayBtn");


// =====================================
// LẤY DỮ LIỆU ĐƠN HÀNG
// =====================================

// Lấy dữ liệu từ sessionStorage
const checkoutData = JSON.parse(
    sessionStorage.getItem("checkoutData") || "null"
);

// Danh sách món ăn
let order = checkoutData?.items || [];


// =====================================
// FORMAT GIÁ TIỀN
// =====================================

function formatPrice(price) {
    return Number(price).toLocaleString("vi-VN") + "đ";
}


// =====================================
// TÍNH TOÁN ĐƠN HÀNG
// =====================================

// Tổng số lượng món
function getTotalQuantity() {
    return order.reduce((total, item) => {
        return total + Number(item.quantity);
    }, 0);
}

// Tổng tiền
function getTotalPrice() {
    return order.reduce((total, item) => {
        return total + Number(item.price) * Number(item.quantity);
    }, 0);
}


// =====================================
// HIỂN THỊ DANH SÁCH MÓN
// =====================================

function renderOrder() {
    itemsContainer.innerHTML = "";

    // Kiểm tra đơn hàng trống
    if (order.length === 0) {
        itemsContainer.innerHTML = `
            <p class="empty-order">
                Chưa có món ăn nào trong đơn hàng.
            </p>
        `;

        totalPriceElement.textContent = "0đ";
        payBtn.disabled = true;

        return;
    }

    payBtn.disabled = false;

    order.forEach((item, index) => {

        // Khung món ăn
        const row = document.createElement("div");
        row.className = "checkout-item";

        // Thông tin món
        const info = document.createElement("div");
        info.className = "item-info";

        // Tên món và số lượng
        const heading = document.createElement("div");
        heading.className = "item-heading";

        const quantity = document.createElement("span");
        quantity.className = "item-quantity";
        quantity.textContent = `${item.quantity} x`;

        const name = document.createElement("strong");
        name.textContent = item.name;

        heading.append(quantity, name);

        // Thành tiền
        const price = document.createElement("div");
        price.className = "item-price";
        price.textContent = formatPrice(
            item.price * item.quantity
        );

        // Ghi chú
        const note = document.createElement("p");
        note.className = "item-note";
        note.textContent = `Ghi chú: ${item.note || ""}`;

        info.append(heading, price, note);

        // Nút giảm số lượng
        const removeBtn = document.createElement("button");
        removeBtn.className = "remove-btn";
        removeBtn.type = "button";
        removeBtn.textContent = "−";

        removeBtn.setAttribute(
            "aria-label",
            `Giảm số lượng ${item.name}`
        );

        removeBtn.addEventListener("click", () => {
            decreaseQuantity(index);
        });

        row.append(info, removeBtn);

        itemsContainer.appendChild(row);
    });

    // Cập nhật tổng tiền
    totalPriceElement.textContent = formatPrice(
        getTotalPrice()
    );
}


// =====================================
// GIẢM SỐ LƯỢNG MÓN
// =====================================

function decreaseQuantity(index) {

    // Giảm một món
    order[index].quantity--;

    // Nếu số lượng bằng 0 thì xóa món
    if (order[index].quantity <= 0) {
        order.splice(index, 1);
    }

    // Lưu và cập nhật giao diện
    saveOrder();
    renderOrder();
}


// =====================================
// LƯU ĐƠN HÀNG
// =====================================

function saveOrder() {

    // Cập nhật lại dữ liệu đơn hàng
    checkoutData.items = order;

    checkoutData.total = getTotalPrice();

    checkoutData.totalQuantity = getTotalQuantity();

    // Lưu vào sessionStorage
    sessionStorage.setItem(
        "checkoutData",
        JSON.stringify(checkoutData)
    );
}


// =====================================
// QUAY LẠI TRANG MENU
// =====================================

backBtn.addEventListener("click", () => {
    window.history.back();
});


// =====================================
// MỞ HỘP THOẠI XÁC NHẬN
// =====================================

payBtn.addEventListener("click", () => {

    if (order.length === 0) {
        return;
    }

    const quantity = getTotalQuantity();
    const total = formatPrice(getTotalPrice());

    confirmMessage.textContent =
        `Xác nhận đặt ${quantity} món, tổng cộng ${total}?`;

    confirmModal.hidden = false;
});


// =====================================
// ĐÓNG HỘP THOẠI
// =====================================

cancelPayBtn.addEventListener("click", () => {
    confirmModal.hidden = true;
});



// XÁC NHẬN ĐƠN HÀNG VÀ LƯU DATABASE

confirmPayBtn.addEventListener("click", async () => {

    if (!checkoutData || order.length === 0) {
        alert("Không có dữ liệu đơn hàng!");
        return;
    }

    const tableId = checkoutData.tableId;

    if (!tableId) {
        alert("Không tìm thấy thông tin bàn!");
        return;
    }

    const finalOrder = {
        tableId: Number(tableId),

        items: order.map(item => ({
            id: Number(item.id),
            quantity: Number(item.quantity),
            note: item.note || ""
        }))
    };

    confirmPayBtn.disabled = true;
    confirmPayBtn.textContent = "Đang lưu...";

    try {
        const response = await fetch("/api/orders", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(finalOrder)
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(
                result.message || "Không thể lưu đơn hàng!"
            );
        }

        // Xóa dữ liệu tạm sau khi lưu thành công
        sessionStorage.removeItem("checkoutData");

        alert(
            `Đã xác nhận đơn hàng #${result.order_id} thành công!`
        );

        // Chuyển về trang quản lý bàn
        window.location.href = "/table";

    } catch (error) {
        alert(error.message);

        confirmPayBtn.disabled = false;
        confirmPayBtn.textContent = "Xác nhận";
    }
});

// =====================================
// ĐÓNG MODAL KHI BẤM RA NGOÀI
// =====================================

confirmModal.addEventListener("click", (event) => {

    if (event.target === confirmModal) {
        confirmModal.hidden = true;
    }

});


// =====================================
// KHỞI TẠO TRANG
// =====================================

if (!checkoutData || order.length === 0) {
    itemsContainer.innerHTML = `
        <p class="empty-order">
            Chưa có dữ liệu đơn hàng.
        </p>
    `;

    totalPriceElement.textContent = "0đ";
    payBtn.disabled = true;
} else {
    renderOrder();
}
