document.addEventListener("DOMContentLoaded", function () {

    const tabs = document.querySelectorAll(".order-tab");

    const newOrders = document.getElementById("newOrders");
    const completedOrders = document.getElementById("completedOrders");

    const newTabCount = document.getElementById("newTabCount");
    const completedTabCount = document.getElementById("completedTabCount");

    let currentTab = "new";

    // =====================================
    // KIỂM TRA DANH SÁCH TRỐNG
    // =====================================

    function checkEmpty(list, message) {

        let empty = list.querySelector(".order-empty");

        const hasOrders = list.querySelectorAll(".order-card").length > 0;

        if (!hasOrders) {

            if (!empty) {
                empty = document.createElement("div");
                empty.className = "order-empty";
                empty.innerHTML = `
                    <h3>${message}</h3>
                    <p>Các đơn hàng sẽ xuất hiện tại đây.</p>
                `;

                list.appendChild(empty);
            }

        } else if (empty) {
            empty.remove();
        }
    }

    // =====================================
    // CẬP NHẬT SỐ LƯỢNG ĐƠN
    // =====================================

    function updateCounts() {

        const newTotal =
            newOrders.querySelectorAll(".order-card").length;

        const completedTotal =
            completedOrders.querySelectorAll(".order-card").length;

        newTabCount.textContent = newTotal;
        completedTabCount.textContent = completedTotal;

        checkEmpty(newOrders, "Chưa có đơn hàng mới");

        checkEmpty(
            completedOrders,
            "Chưa có đơn hàng hoàn tất"
        );
    }

    // =====================================
    // CHUYỂN TAB
    // =====================================

    tabs.forEach(function (tab) {

        tab.addEventListener("click", function () {

            tabs.forEach(function (item) {
                item.classList.remove("active");
            });

            tab.classList.add("active");

            currentTab = tab.dataset.tab;

            newOrders.classList.toggle(
                "hidden",
                currentTab !== "new"
            );

            completedOrders.classList.toggle(
                "hidden",
                currentTab !== "completed"
            );

        });

    });

    // =====================================
    // HOÀN THÀNH ĐƠN
    // =====================================

    document.addEventListener("click", async function (event) {

        const button = event.target.closest(".btn-complete");

        if (!button) return;

        const card = button.closest(".order-card");

        if (!card) return;

        const orderId = card.dataset.orderId;

        const confirmed = confirm(
            "Bạn có chắc chắn muốn hoàn thành đơn này?"
        );

        if (!confirmed) return;

        button.disabled = true;
        button.textContent = "Đang cập nhật...";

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

            if (!response.ok) {
                throw new Error(data.message || "Không thể hoàn thành đơn!");
            }

            const actions = card.querySelector(".order-actions");

            actions.innerHTML = `
                <span class="completed-label">
                    ✓ Đã chế biến xong
                </span>
            `;

            card.classList.add("completed-card");

            completedOrders.prepend(card);

            updateCounts();

        } catch (error) {

            alert(error.message);

            button.disabled = false;
            button.textContent = "Hoàn thành đơn";

        }

    });

    // =====================================
    // IN ĐƠN
    // =====================================

    document.addEventListener("click", function (event) {

        const button = event.target.closest(".btn-print");

        if (!button) return;

        const card = button.closest(".order-card");

        if (!card) return;

        document.querySelectorAll(".order-card").forEach(function (item) {
            item.classList.remove("printing-order");
        });

        card.classList.add("printing-order");

        document.body.classList.add("printing-single-order");

        window.print();

    });

    window.addEventListener("afterprint", function () {

        document.body.classList.remove("printing-single-order");

        document.querySelectorAll(".printing-order").forEach(function (item) {
            item.classList.remove("printing-order");
        });

    });

    updateCounts();

});