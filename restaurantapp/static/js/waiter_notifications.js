document.addEventListener("DOMContentLoaded", function () {

    const container = document.createElement("div");

    container.id = "waiterNotifications";

    container.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        z-index: 99999;
        width: 350px;
        max-width: calc(100vw - 40px);
    `;

    document.body.appendChild(container);

    // Lưu ID các thông báo đang hiển thị trong lần mở trang này
    const visibleOrders = new Set();

    // =====================================
    // HIỂN THỊ THÔNG BÁO
    // =====================================

    function showNotification(order) {

        const notification = document.createElement("div");

        notification.dataset.orderId = order.id;

        notification.style.cssText = `
            background: white;
            border-left: 5px solid #16a34a;
            padding: 16px;
            margin-bottom: 12px;
            border-radius: 8px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.15);
            color: #333;
        `;

        const title = document.createElement("strong");
        title.textContent = "Đơn hàng đã chế biến xong!";

        const table = document.createElement("p");
        table.textContent = order.table_name;

        const foods = document.createElement("p");

        foods.textContent = order.items.map(item =>
            `${item.name} x ${item.quantity}`
        ).join(", ");

        notification.append(title, table, foods);

        if (!order.assigned_waiter_id) {

            const claimButton = document.createElement("button");

            claimButton.textContent = "Nhận phục vụ";

            claimButton.style.cssText = `
                background: #2563eb;
                color: white;
                border: none;
                padding: 9px 14px;
                border-radius: 5px;
                cursor: pointer;
            `;

            claimButton.addEventListener("click", async function () {

                claimButton.disabled = true;
                claimButton.textContent = "Đang nhận...";

                try {

                    const response = await fetch(
                        `/api/orders/${order.id}/claim`,
                        { method: "POST" }
                    );

                    const data = await response.json();

                    if (!response.ok) {
                        throw new Error(data.message);
                    }

                    alert("Bạn đã nhận phục vụ đơn hàng!");

                    await checkReadyOrders();

                } catch (error) {

                    alert(error.message || "Không thể nhận đơn!");

                    await checkReadyOrders();

                }

            });

            notification.appendChild(claimButton);

        } else {

            const assignedLabel = document.createElement("p");

            assignedLabel.textContent =
                "Bạn đã nhận phục vụ";

            assignedLabel.style.color = "#16a34a";

            const servedButton = document.createElement("button");

            servedButton.textContent = "Đã phục vụ";

            servedButton.style.cssText = `
                background: #16a34a;
                color: white;
                border: none;
                padding: 9px 14px;
                border-radius: 5px;
                cursor: pointer;
            `;

            servedButton.addEventListener("click", async function () {

                servedButton.disabled = true;
                servedButton.textContent = "Đang cập nhật...";

                try {

                    const response = await fetch(
                        `/api/orders/${order.id}/served`,
                        { method: "POST" }
                    );

                    const data = await response.json();

                    if (!response.ok) {
                        throw new Error(data.message);
                    }

                    notification.remove();
                    visibleOrders.delete(order.id);

                } catch (error) {

                    alert(error.message || "Không thể cập nhật!");

                    servedButton.disabled = false;
                    servedButton.textContent = "Đã phục vụ";

                }

            });

            notification.append(assignedLabel, servedButton);

        }

        container.appendChild(notification);

        visibleOrders.add(order.id);
    }

    // =====================================
    // KIỂM TRA ĐƠN HÀNG
    // =====================================

    async function checkReadyOrders() {

        try {

            const response = await fetch(
                "/api/waiter/ready-orders",
                {
                    cache: "no-store"
                }
            );

            if (!response.ok) return;

            const orders = await response.json();

            const currentIds = new Set(
                orders.map(order => order.id)
            );

            // Xóa thông báo của đơn không còn trong danh sách
            visibleOrders.forEach(function (id) {

                if (!currentIds.has(id)) {

                    const notification =
                        container.querySelector(
                            `[data-order-id="${id}"]`
                        );

                    if (notification) {
                        notification.remove();
                    }

                    visibleOrders.delete(id);
                }

            });

            // Hiển thị thông báo mới hoặc cập nhật thông tin
            orders.forEach(function (order) {

                const oldNotification =
                    container.querySelector(
                        `[data-order-id="${order.id}"]`
                    );

                if (oldNotification) {
                    oldNotification.remove();
                    visibleOrders.delete(order.id);
                }

                showNotification(order);

            });

        } catch (error) {

            console.error("Lỗi kiểm tra đơn:", error);

        }

    }

    // Kết nối WebSocket
    const socket = io();

    // Khi kết nối thành công, tải các đơn đang chờ
    socket.on("connect", function () {
        console.log("Đã kết nối SocketIO - Nhân viên phục vụ");
        checkReadyOrders();
    });

    // Bếp hoàn thành đơn
    socket.on("order_ready", function (order) {
        console.log("Nhận được đơn mới từ bếp:", order);

        checkReadyOrders();
    });

    // Nhân viên khác đã nhận đơn
    socket.on("order_claimed", function (data) {
        console.log("Đơn hàng đã được nhận:", data.order_id);

        checkReadyOrders();
    });

    // Đơn hàng đã được phục vụ
    socket.on("order_served", function (data) {
        console.log("Đơn đã phục vụ:", data.order_id);

        checkReadyOrders();
    });

    // Mất kết nối
    socket.on("disconnect", function () {
        console.log("Mất kết nối SocketIO");
    });

});
