document.addEventListener("DOMContentLoaded", function () {

    // =====================================
    // DOM ELEMENTS
    // =====================================

    const tableGrid = document.getElementById("tableGrid");
    const emptyState = document.getElementById("emptyState");

    const searchInput = document.getElementById("tableSearch");
    const floorFilter = document.getElementById("floorFilter");

    const filterButtons = document.querySelectorAll(".filter-btn");

    let currentStatus = "all";

    // =====================================
    // FILTER TABLES
    // =====================================

    function filterTables() {

        const tableCards = document.querySelectorAll(".table-card");

        const searchValue = searchInput
            ? searchInput.value.toLowerCase().trim()
            : "";

        const selectedFloor = floorFilter
            ? floorFilter.value
            : "all";

        let visibleCount = 0;

        tableCards.forEach(function (card) {

            const status = card.dataset.status;
            const floor = card.dataset.floor;
            const name = (card.dataset.name || "").toLowerCase();

            const matchStatus =
                currentStatus === "all" ||
                status === currentStatus;

            const matchFloor =
                selectedFloor === "all" ||
                floor === selectedFloor;

            const matchSearch =
                name.includes(searchValue);

            const isVisible =
                matchStatus && matchFloor && matchSearch;

            card.style.display = isVisible ? "" : "none";

            if (isVisible) {
                visibleCount++;
            }

        });

        if (emptyState) {
            emptyState.style.display =
                visibleCount === 0 ? "block" : "none";
        }

        if (tableGrid) {
            tableGrid.style.display =
                visibleCount === 0 ? "none" : "grid";
        }
    }


    // =====================================
    // UPDATE TABLE STATISTICS
    // =====================================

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

        // Cập nhật tổng số bàn
        if (totalCount) {
            totalCount.textContent = total;
        }

        if (availableCount) {
            availableCount.textContent = available;
        }

        if (occupiedCount) {
            occupiedCount.textContent = occupied;
        }

        if (allFilterCount) {
            allFilterCount.textContent = total;
        }

    }


    // =====================================
    // UPDATE TABLE CARD FROM SOCKET.IO
    // =====================================

    function updateTableCard(data) {

        const tableCard = document.querySelector(
            `.table-card[data-table-id="${data.table_id}"]`
        );

        if (!tableCard) {
            return;
        }

        const status = String(data.status).toLowerCase();

        if (!["available", "occupied"].includes(status)) {
            return;
        }

        // Cập nhật trạng thái bàn
        tableCard.dataset.status = status;

        // Cập nhật badge
        const statusBadge = tableCard.querySelector(".status-badge");

        if (statusBadge) {

            statusBadge.className = `status-badge ${status}`;

            statusBadge.textContent =
                status === "available"
                    ? "Còn trống"
                    : "Đang sử dụng";

        }

        // Cập nhật hình minh họa
        const illustration = tableCard.querySelector(".table-illustration");

        if (illustration) {

            illustration.className =
                `table-illustration ${status}-color`;

        }

        // Cập nhật các nút thao tác
        const actions = tableCard.querySelector(".table-actions");

        if (actions) {

            if (status === "available") {

                actions.innerHTML = `
                    <button
                        class="action-btn select-btn"
                        type="button"
                        data-action="select"
                        data-table-id="${data.table_id}">
                        Chọn bàn
                    </button>
                `;

            } else {

                actions.innerHTML = `
                    <button
                        class="action-btn add-items-btn"
                        type="button"
                        data-action="add-items"
                        data-table-id="${data.table_id}">
                        Gọi thêm món
                    </button>

                    <button
                        class="action-btn payment-btn"
                        type="button"
                        data-action="payment"
                        data-table-id="${data.table_id}">
                        Thanh toán
                    </button>
                `;

            }

        }

        // Cập nhật số lượng bàn
        updateStatistics();

        // Áp dụng lại bộ lọc
        filterTables();

    }


    // =====================================
    // SOCKET.IO CONNECTION
    // =====================================

    if (typeof io !== "undefined") {

        const tableSocket = io();

        tableSocket.on("connect", function () {
            console.log("Socket.IO connected:", tableSocket.id);
        });

        tableSocket.on("disconnect", function () {
            console.log("Socket.IO disconnected");
        });

        // Nhận sự kiện cập nhật trạng thái bàn
        tableSocket.on("table_updated", function (data) {

            console.log("Table updated:", data);

            updateTableCard(data);

        });

    } else {

        console.error("Socket.IO chưa được tải!");

    }


    // =====================================
    // FILTER BY STATUS
    // =====================================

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


    // =====================================
    // SEARCH TABLE
    // =====================================

    if (searchInput) {

        searchInput.addEventListener("input", function () {
            filterTables();
        });

    }


    // =====================================
    // FILTER BY FLOOR
    // =====================================

    if (floorFilter) {

        floorFilter.addEventListener("change", function () {
            filterTables();
        });

    }


    // =====================================
    // TABLE ACTIONS
    // EVENT DELEGATION
    // =====================================

    document.addEventListener("click", function (event) {

        const button = event.target.closest(".action-btn");

        if (!button) {
            return;
        }

        event.preventDefault();
        event.stopPropagation();

        const tableId = button.dataset.tableId;
        const action = button.dataset.action;

        if (!tableId) {
            alert("Không tìm thấy thông tin bàn!");
            return;
        }

        switch (action) {

            // Chọn bàn trống
            case "select":

                window.location.href =
                    `/menu?table_id=${tableId}`;

                break;


            // Gọi thêm món
            case "add-items":

                window.location.href =
                    `/menu?table_id=${tableId}&mode=add`;

                break;


            // Thanh toán
            case "payment":

                window.location.href =
                    `/invoice?table_id=${tableId}`;

                break;


            default:

                alert("Thao tác không hợp lệ!");

        }

    });


    // =====================================
    // INITIALIZE
    // =====================================

    updateStatistics();

    filterTables();

});
