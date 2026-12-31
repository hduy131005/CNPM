document.addEventListener("DOMContentLoaded", function () {
    const tableGrid = document.getElementById("tableGrid");
    const emptyState = document.getElementById("emptyState");
    const searchInput = document.getElementById("tableSearch");
    const floorFilter = document.getElementById("floorFilter");
    const filterButtons = document.querySelectorAll(".filter-btn");
    let currentStatus = "all";

    function filterTables() {
        const tableCards = document.querySelectorAll(".table-card");
        const searchValue = searchInput ? searchInput.value.toLowerCase().trim() : "";
        const selectedFloor = floorFilter ? floorFilter.value : "all";
        let visibleCount = 0;

        tableCards.forEach(function (card) {
            const status = card.dataset.status;
            const floor = card.dataset.floor;
            const name = (card.dataset.name || "").toLowerCase();
            const matchStatus = currentStatus === "all" || status === currentStatus;
            const matchFloor = selectedFloor === "all" || floor === selectedFloor;
            const matchSearch = name.includes(searchValue);
            const isVisible = matchStatus && matchFloor && matchSearch;

            card.style.display = isVisible ? "" : "none";
            if (isVisible) visibleCount++;
        });

        if (emptyState) emptyState.style.display = visibleCount === 0 ? "block" : "none";
        if (tableGrid) tableGrid.style.display = visibleCount === 0 ? "none" : "grid";
    }

    function updateStatistics() {
        const tableCards = document.querySelectorAll(".table-card");
        let total = 0;
        let available = 0;
        let occupied = 0;

        tableCards.forEach(function (card) {
            total++;
            switch (card.dataset.status) {
                case "available":
                    available++;
                    break;
                case "occupied":
                    occupied++;
                    break;
            }
        });

        const totalCount = document.getElementById("totalCount");
        const availableCount = document.getElementById("availableCount");
        const occupiedCount = document.getElementById("occupiedCount");
        const allFilterCount = document.getElementById("allFilterCount");

        if (totalCount) totalCount.textContent = total;
        if (availableCount) availableCount.textContent = available;
        if (occupiedCount) occupiedCount.textContent = occupied;
        if (allFilterCount) allFilterCount.textContent = total;
    }

    function updateTableCard(data) {
        const tableCard = document.querySelector(`.table-card[data-table-id="${data.table_id}"]`);
        if (!tableCard) return;

        const status = String(data.status).toLowerCase();
        if (!["available", "occupied"].includes(status)) return;

        tableCard.dataset.status = status;

        const statusBadge = tableCard.querySelector(".status-badge");
        if (statusBadge) {
            statusBadge.className = `status-badge ${status}`;
            statusBadge.textContent = status === "available" ? "Còn trống" : "Đang sử dụng";
        }

        const illustration = tableCard.querySelector(".table-illustration");
        if (illustration) illustration.className = `table-illustration ${status}-color`;

        const actions = tableCard.querySelector(".table-actions");
        if (actions) {
            if (status === "available") {
                actions.innerHTML = `
                    <button class="action-btn select-btn" type="button" data-action="select" data-table-id="${data.table_id}">
                        Chọn bàn
                    </button>
                `;
            } else {
                actions.innerHTML = `
                    <button class="action-btn add-items-btn" type="button" data-action="add-items" data-table-id="${data.table_id}">
                        Gọi thêm món
                    </button>
                    <button class="action-btn payment-btn" type="button" data-action="payment" data-table-id="${data.table_id}">
                        Thanh toán
                    </button>
                `;
            }
        }

        updateStatistics();
        filterTables();
    }

    if (typeof io !== "undefined") {
        const tableSocket = io();

        tableSocket.on("connect", function () {
            console.log("Socket.IO connected:", tableSocket.id);
        });

        tableSocket.on("disconnect", function () {
            console.log("Socket.IO disconnected");
        });

        tableSocket.on("table_updated", function (data) {
            console.log("Table updated:", data);
            updateTableCard(data);
        });
    } else {
        console.error("Socket.IO chưa được tải!");
    }

    filterButtons.forEach(function (button) {
        button.addEventListener("click", function () {
            filterButtons.forEach(function (btn) {
                btn.classList.remove("active");
            });

            button.classList.add("active");
            currentStatus = button.dataset.filter;
            filterTables();
        });
    });

    if (searchInput) {
        searchInput.addEventListener("input", function () {
            filterTables();
        });
    }

    if (floorFilter) {
        floorFilter.addEventListener("change", function () {
            filterTables();
        });
    }

    document.addEventListener("click", function (event) {
        const button = event.target.closest(".action-btn");
        if (!button) return;
        event.preventDefault();
        event.stopPropagation();
        const tableId = button.dataset.tableId;
        const action = button.dataset.action;
        if (!tableId) {
            alert("Không tìm thấy thông tin bàn!");
            return;
        }
        switch (action) {
            case "select":
                window.location.href = `/menu?table_id=${tableId}`;
                break;
            case "add-items":
                window.location.href = `/menu?table_id=${tableId}&mode=add`;
                break;
            case "payment":
                window.location.href = `/invoice?table_id=${tableId}`;
                break;
            default:
                alert("Thao tác không hợp lệ!");
        }
    });
    updateStatistics();
    filterTables();
});