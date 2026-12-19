document.addEventListener("DOMContentLoaded", function () {

    const showPayment = document.getElementById("showPayment");
    const paymentModal = document.getElementById("paymentModal");
    const closePayment = document.getElementById("closePayment");
    const cancelPayment = document.getElementById("cancelPayment");
    const paymentOverlay = document.getElementById("paymentOverlay");
    const confirmPayment = document.getElementById("confirmPayment");

    function openPayment() {
        if (paymentModal) {
            paymentModal.hidden = false;
            document.body.style.overflow = "hidden";
        }
    }

    function closeModal() {
        if (paymentModal) {
            paymentModal.hidden = true;
            document.body.style.overflow = "";
        }
    }

    // Mở hộp thoại thanh toán
    if (showPayment) {
        showPayment.addEventListener("click", openPayment);
    }

    // Đóng hộp thoại
    if (closePayment) {
        closePayment.addEventListener("click", closeModal);
    }

    if (cancelPayment) {
        cancelPayment.addEventListener("click", closeModal);
    }

    if (paymentOverlay) {
        paymentOverlay.addEventListener("click", closeModal);
    }

    // Xác nhận thanh toán
    if (confirmPayment) {
        confirmPayment.addEventListener("click", async function () {

            const selectedMethod = document.querySelector(
                'input[name="payment_method"]:checked'
            );

            if (!selectedMethod) {
                alert("Vui lòng chọn phương thức thanh toán!");
                return;
            }

            if (!confirm("Bạn xác nhận thanh toán hóa đơn này?")) {
                return;
            }

            confirmPayment.disabled = true;
            confirmPayment.textContent = "ĐANG XỬ LÝ...";

            try {
                const response = await fetch(
                    confirmPayment.dataset.paymentUrl,
                    {
                        method: "POST",
                        headers: {
                            "Content-Type": "application/json"
                        },
                        body: JSON.stringify({
                            method: selectedMethod.value
                        })
                    }
                );

                const result = await response.json();

                if (!response.ok) {
                    alert(result.message || "Thanh toán thất bại!");

                    confirmPayment.disabled = false;
                    confirmPayment.textContent = "XÁC NHẬN THANH TOÁN";
                    return;
                }

                alert(result.message || "Thanh toán thành công!");

                window.location.href = confirmPayment.dataset.redirectUrl;

            } catch (error) {
                console.error("Payment error:", error);

                alert("Không thể kết nối đến máy chủ!");

                confirmPayment.disabled = false;
                confirmPayment.textContent = "XÁC NHẬN THANH TOÁN";
            }
        });
    }

});
