document.addEventListener("DOMContentLoaded", () => {
    const socket = io();

    const newOrders = document.getElementById("newOrders");
    const completedOrders = document.getElementById("completedOrders");

    const newCount = document.getElementById("newTabCount");
    const completedCount = document.getElementById("completedTabCount");

    const tabs = document.querySelectorAll(".order-tab");

    function escapeHTML(value) {
        return String(value ?? "").replace(/[&<>"']/g, char => ({
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#039;"
        })[char]);
    }

    function updateCounts() {
        newCount.textContent =
            newOrders.querySelectorAll(".order-card").length;

        completedCount.textContent =
            completedOrders.querySelectorAll(".order-card").length;
    }

    function removeEmptyMessage(container) {
        const empty = container.querySelector(".order-empty");

        if (empty) {
            empty.remove();
        }
    }

    function showCompletedEmptyMessage() {
        if (
            completedOrders.querySelectorAll(".order-card").length === 0
        ) {
            if (!completedOrders.querySelector(".order-empty")) {
                completedOrders.innerHTML = `
                    <div class="order-empty">
                        <h3>Chưa có đơn hàng sẵn sàng</h3>
                        <p>Các đơn hàng sẵn sàng sẽ xuất hiện tại đây.</p>
                    </div>
                `;
            }
        }
    }

    function removeServedOrder(orderId) {
        const card = completedOrders.querySelector(
            `.order-card[data-order-id="${orderId}"]`
        );

        if (!card) return;

        card.remove();

        showCompletedEmptyMessage();

        updateCounts();

        console.log("Đơn hàng đã phục vụ:", orderId);
    }

    function createOrderCard(order) {
        const card = document.createElement("article");

        card.className = "order-card";
        card.dataset.orderId = order.id;

        const foods = order.items.map(item => `
            <div class="food-row">
                <span>${escapeHTML(item.name)}</span>
                <span class="mobile-qty">${item.quantity}</span>
            </div>
        `).join("");

        const quantities = order.items.map(item => `
            <span>${item.quantity}</span>
        `).join("");

        const notes = order.items.map(item => `
            <span>${escapeHTML(item.note || "Không ghi chú")}</span>
        `).join("");

        card.innerHTML = `
            <div class="order-table">
                <h3>${escapeHTML(order.table_name)}</h3>
                <span>${escapeHTML(order.order_time)}</span>
            </div>

            <div class="order-foods">
                ${foods}
            </div>

            <div class="order-quantities">
                ${quantities}
            </div>

            <div class="order-notes">
                ${notes}
            </div>

            <div class="order-actions">
                <button type="button" class="btn-print">
                    In đơn
                </button>

                <button type="button" class="btn-complete">
                    Hoàn thành đơn
                </button>
            </div>
        `;

        return card;
    }

    function showNewOrder(order) {
        if (document.querySelector(
            `.order-card[data-order-id="${order.id}"]`
        )) {
            return;
        }

        removeEmptyMessage(newOrders);

        const card = createOrderCard(order);

        newOrders.prepend(card);

        updateCounts();

        // Hiệu ứng thông báo đơn mới
        card.classList.add("new-order-animation");

        // Phát âm thanh nếu trình duyệt cho phép
        console.log("Có đơn hàng mới:", order.id);
    }

    function showCompletedOrder(orderId) {
        const card = newOrders.querySelector(
            `.order-card[data-order-id="${orderId}"]`
        );

        if (!card) return;

        // Xóa thông báo khi có đơn hàng sẵn sàng
        removeEmptyMessage(completedOrders);

        card.classList.add("completed-card");

        card.querySelector(".order-actions").innerHTML = `
            <span class="completed-label">
                ✓ Đã hoàn tất
            </span>
        `;

        newOrders.removeChild(card);
        completedOrders.prepend(card);

        updateCounts();
    }

    // Chuyển tab
    tabs.forEach(tab => {
        tab.addEventListener("click", () => {
            tabs.forEach(item => item.classList.remove("active"));

            tab.classList.add("active");

            const isNew = tab.dataset.tab === "new";

            newOrders.classList.toggle("hidden", !isNew);
            completedOrders.classList.toggle("hidden", isNew);
        });
    });

    // Nhận đơn mới từ nhân viên phục vụ
    socket.on("new_order", order => {
        showNewOrder(order);
    });

    // Nhận thông báo hoàn thành đơn
    socket.on("order_ready", data => {
        showCompletedOrder(data.order_id);
    });

    socket.on("order_served", data => {
        removeServedOrder(data.order_id);
    });

    socket.on("connect", () => {
        console.log("Đã kết nối máy chủ SocketIO");
    });

    socket.on("disconnect", () => {
        console.log("Mất kết nối SocketIO");
    });

    // Xử lý hoàn thành đơn
    document.addEventListener("click", async event => {
        const button = event.target.closest(".btn-complete");

        if (!button) return;

        const card = button.closest(".order-card");
        const orderId = card.dataset.orderId;

        button.disabled = true;

        try {
            const response = await fetch(
                `/api/orders/${orderId}/complete`,
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    }
                }
            );

            const data = await response.json();

            if (!response.ok || !data.success) {
                throw new Error(
                    data.message || "Không thể hoàn thành đơn"
                );
            }

            showCompletedOrder(orderId);

        } catch (error) {
            alert(error.message);
            button.disabled = false;
        }
    });



    updateCounts();
});
