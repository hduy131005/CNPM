document.addEventListener("DOMContentLoaded", function () {

    const checkoutItems = document.getElementById("checkoutItems");
    const totalPrice = document.getElementById("totalPrice");

    const confirmModal = document.getElementById("confirmModal");
    const payBtn = document.getElementById("payBtn");
    const backBtn = document.getElementById("backBtn");
    const cancelPayBtn = document.getElementById("cancelPayBtn");
    const confirmPayBtn = document.getElementById("confirmPayBtn");

    let isUpdatingCart = false;
    let isSubmittingOrder = false;

    // =====================================
    // FORMAT PRICE
    // =====================================

    function formatPrice(price) {
        return Number(price).toLocaleString("vi-VN") + "đ";
    }

    // =====================================
    // UPDATE TOTAL
    // =====================================

   function updateTotal() {
        let total = 0;

        document.querySelectorAll(".checkout-item").forEach(item => {
            const price = Number(item.dataset.price);
            const quantity = Number(
                item.querySelector(".item-quantity").textContent
            );

            total += price * quantity;
        });

        totalPrice.textContent = formatPrice(total);
    }

    // =====================================
    // GET CART DATA
    // =====================================

    function getCartData() {
        const items = [];

        document.querySelectorAll(".checkout-item").forEach(item => {
            items.push({
                id: Number(item.dataset.dishId),
                quantity: Number(
                    item.querySelector(".item-quantity").textContent
                ),
                note: item.dataset.note || ""
            });
        });

        return items;
    }

    // =====================================
    // SAVE CART TO FLASK SESSION
    // =====================================

    async function saveCart() {
        const items = getCartData();

        const params = new URLSearchParams(window.location.search);
        const tableId = params.get("table_id") || checkoutItems.dataset.tableId;

        const response = await fetch("/api/carts", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                tableId: tableId,
                items: items
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.message || "Không thể cập nhật giỏ hàng!");
        }

        return data;
    }

    // =====================================
    // INCREASE / DECREASE QUANTITY
    // =====================================

    checkoutItems.addEventListener("click", async function (event) {

        const button = event.target.closest(".quantity-btn");

        if (!button || isUpdatingCart || isSubmittingOrder) {
            return;
        }

        const item = button.closest(".checkout-item");
        const quantityElement = item.querySelector(".item-quantity");

        const oldQuantity = Number(quantityElement.textContent);
        let newQuantity = oldQuantity;

        if (button.classList.contains("increase-btn")) {
            newQuantity++;
        }

        if (button.classList.contains("decrease-btn")) {
            newQuantity = Math.max(1, newQuantity - 1);
        }

        if (newQuantity === oldQuantity) {
            return;
        }

        quantityElement.textContent = newQuantity;
        updateTotal();

        isUpdatingCart = true;

        const buttons = checkoutItems.querySelectorAll(".quantity-btn");
        buttons.forEach(btn => btn.disabled = true);

        try {
            await saveCart();
        } catch (error) {
            quantityElement.textContent = oldQuantity;
            updateTotal();

            alert(error.message);
            console.error("Lỗi cập nhật giỏ hàng:", error);
        } finally {
            isUpdatingCart = false;
            buttons.forEach(btn => btn.disabled = false);
        }
    });

    // =====================================
    // INITIAL TOTAL
    // =====================================

    updateTotal();

    // =====================================
    // BACK BUTTON
    // =====================================

    backBtn.addEventListener("click", function () {
        window.history.back();
    });

    // =====================================
    // OPEN CONFIRM MODAL
    // =====================================

    payBtn.addEventListener("click", function () {
        if (isUpdatingCart) return;

        if (getCartData().length === 0) {
            alert("Giỏ hàng đang trống!");
            return;
        }

        confirmModal.hidden = false;
    });

    // =====================================
    // CLOSE CONFIRM MODAL
    // =====================================

    cancelPayBtn.addEventListener("click", function () {
        confirmModal.hidden = true;
    });

    // =====================================
    // CONFIRM ORDER
    // =====================================

    confirmPayBtn.addEventListener("click", async function () {

        if (isUpdatingCart || isSubmittingOrder) {
            return;
        }

        try {
            isSubmittingOrder = true;
            confirmPayBtn.disabled = true;

            // Đảm bảo giỏ hàng mới nhất đã được lưu
            await saveCart();

            const response = await fetch("/api/orders", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                }
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.message || "Đặt hàng thất bại!");
            }

            alert(data.message || "Xác nhận đơn hàng thành công!");

            window.location.href = "/table";

        } catch (error) {
            alert(error.message || "Không thể kết nối đến máy chủ!");
            console.error("Lỗi xác nhận đơn hàng:", error);

        } finally {
            isSubmittingOrder = false;
            confirmPayBtn.disabled = false;
        }
    });

});
