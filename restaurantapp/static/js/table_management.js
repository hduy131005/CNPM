document.addEventListener("DOMContentLoaded", function () {
    const tableCards = document.querySelectorAll(".table-card");
    const filterButtons = document.querySelectorAll(".filter-btn");

    const searchInput = document.getElementById("tableSearch");
    const floorFilter = document.getElementById("floorFilter");

    const emptyState = document.getElementById("emptyState");
    const tableGrid = document.getElementById("tableGrid");

    let currentStatus = "all";

    // Lọc bàn theo trạng thái, tầng và từ khóa
    function filterTables() {
        const searchValue = searchInput.value.toLowerCase().trim();
        const selectedFloor = floorFilter.value;

        let visibleCount = 0;

        tableCards.forEach(function (card) {
            const status = card.dataset.status;
            const floor = card.dataset.floor;
            const name = card.dataset.name.toLowerCase();

            const matchStatus =
                currentStatus === "all" || status === currentStatus;

            const matchFloor =
                selectedFloor === "all" || floor === selectedFloor;

            const matchSearch =
                name.includes(searchValue);

            const isVisible =
                matchStatus && matchFloor && matchSearch;

            card.style.display = isVisible ? "" : "none";

            if (isVisible) {
                visibleCount++;
            }
        });

        emptyState.style.display =
            visibleCount === 0 ? "block" : "none";

        tableGrid.style.display =
            visibleCount === 0 ? "none" : "grid";
    }

    // Cập nhật số lượng bàn
    function updateStatistics() {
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

    // Chọn bộ lọc trạng thái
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

    // Tìm kiếm bàn
    if (searchInput) {
        searchInput.addEventListener("input", filterTables);
    }

    // Lọc theo tầng
    if (floorFilter) {
        floorFilter.addEventListener("change", filterTables);
    }

    // Xử lý các nút thao tác trên bàn
    document.querySelectorAll(".action-btn").forEach(function (button) {
        button.addEventListener("click", function (event) {
            event.stopPropagation();

            const tableId = button.dataset.tableId;
            const action = button.dataset.action;

            if (!tableId) {
                alert("Không tìm thấy thông tin bàn!");
                return;
            }

            switch (action) {
                case "select":
                    // Chọn bàn trống để bắt đầu gọi món
                    window.location.href = `/menu?table_id=${tableId}`;
                    break;

                case "add-items":
                    // Gọi thêm món cho bàn đang phục vụ
                    window.location.href = `/menu?table_id=${tableId}&mode=add`;
                    break;

                case "payment":
                    // Chuyển đến trang thanh toán
                    window.location.href = `/invoice?table_id=${tableId}`;
                    break;

                default:
                    alert("Thao tác không hợp lệ!");
            }
        });
    });

    // Khởi tạo dữ liệu
    updateStatistics();
    filterTables();
});
