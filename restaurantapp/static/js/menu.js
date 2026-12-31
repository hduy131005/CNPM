document.addEventListener("DOMContentLoaded", () => {
    const $ = (id) => document.getElementById(id);
    const menu = $("menu");
    const cards = Array.from(menu.querySelectorAll(".card"));

    const ITEMS = cards.map(card => {
        const item = {
            id: Number(card.dataset.id),
            name: card.querySelector(".name").textContent.trim(),
            price: Number(card.dataset.price),
            category: card.dataset.category,
            img: card.dataset.image
        };

        const thumb = card.querySelector(".thumb");
        if (item.img) {thumb.style.backgroundImage = `url("${item.img}")`;}

        return item;
    });

    function layout() {
        const width = window.innerWidth;
        if (width > 1100) return { cols: 5, rows: 2 };
        if (width > 860) return { cols: 4, rows: 2 };
        if (width > 600) return { cols: 3, rows: 2 };
        return { cols: 2, rows: 2 };
    }

    const state = {
        category: "all",
        query: "",
        page: 1,
        order: {},
        notes: {}
    };

    const money = (number) => Number(number).toLocaleString("vi-VN") + "đ";

    function findItem(id) {
        return ITEMS.find(item => item.id === Number(id));
    }

    function getQuantity(id) {
        return state.order[id] || 0;
    }

    function filtered() {
        const keyword = state.query.trim().toLowerCase();

        return cards.filter(card => {
            const category = card.dataset.category;
            const name = card.dataset.name;
            const matchCategory = state.category === "all" || category === state.category;
            const matchSearch = name.includes(keyword);

            return matchCategory && matchSearch;
        });
    }

    const categoryButtons = document.querySelectorAll("#categories .pill");

    categoryButtons.forEach(button => {
        button.addEventListener("click", () => {
            state.category = button.dataset.category;
            state.page = 1;
            categoryButtons.forEach(btn => {btn.classList.toggle("active", btn === button);});
            renderMenu();
        });
    });

    const detailView = $("detailView");
    const backBtn = $("backBtn");
    const detailImage = $("detailImage");
    const detailName = $("detailName");
    const detailPrice = $("detailPrice");
    const quantityValue = $("quantityValue");
    const decreaseBtn = $("decreaseBtn");
    const increaseBtn = $("increaseBtn");
    const dishNote = $("dishNote");
    const detailOrderBtn = $("detailOrderBtn");

    let selectedDetailItem = null;
    let detailQuantity = 1;

    function openDetail(id) {
        const item = findItem(id);
        if (!item) return;

        selectedDetailItem = item;
        detailQuantity = 1;
        detailName.textContent = item.name;
        detailPrice.textContent = money(item.price);

        if (item.img) {
            detailImage.src = item.img;
            detailImage.alt = item.name;
            detailImage.style.display = "block";
        } else {
            detailImage.removeAttribute("src");
            detailImage.alt = "";
            detailImage.style.display = "none";
        }

        dishNote.value = state.notes[id] || "";
        updateDetailQuantity();
        detailView.hidden = false;
        document.body.style.overflow = "hidden";
        backBtn.focus();
    }

    function updateDetailQuantity() {
        quantityValue.textContent = detailQuantity;
        decreaseBtn.disabled = detailQuantity <= 1;
    }

    decreaseBtn.addEventListener("click", () => {
        if (detailQuantity > 1) {
            detailQuantity--;
            updateDetailQuantity();
        }
    });

    increaseBtn.addEventListener("click", () => {
        detailQuantity++;
        updateDetailQuantity();
    });

    function closeDetail() {
        detailView.hidden = true;
        document.body.style.overflow = "";
        selectedDetailItem = null;
    }

    backBtn.addEventListener("click", closeDetail);

    document.addEventListener("keydown", event => {
        if (event.key === "Escape" && !detailView.hidden) {
            closeDetail();
        }
    });

    cards.forEach(card => {
        card.addEventListener("click", () => {
            openDetail(card.dataset.id);
        });

        card.addEventListener("keydown", event => {
            if (event.key === "Enter" || event.key === " ") {
                event.preventDefault();
                openDetail(card.dataset.id);
            }
        });
    });

    function addItem(id, quantity = 1, note = null) {
        state.order[id] = getQuantity(id) + quantity;

        if (note !== null) {
            state.notes[id] = note;
        }

        renderMenu();
        renderSummary();
    }

    function removeItem(id) {
        const quantity = getQuantity(id);

        if (quantity <= 1) {
            delete state.order[id];
            delete state.notes[id];
        } else {
            state.order[id] = quantity - 1;
        }

        renderMenu();
        renderSummary();
    }

    detailOrderBtn.addEventListener("click", () => {
        if (!selectedDetailItem) return;

        const id = selectedDetailItem.id;
        const note = dishNote.value.trim();
        addItem(id, detailQuantity, note);
        closeDetail();
    });

    function renderMenu() {
        const { cols, rows } = layout();
        const pageSize = cols * rows;
        const list = filtered();
        const totalPages = Math.max(1, Math.ceil(list.length / pageSize));

        state.page = Math.max(1, Math.min(state.page, totalPages));

        const startIndex = (state.page - 1) * pageSize;
        const currentItems = list.slice(startIndex, startIndex + pageSize);

        menu.style.setProperty("--cols", cols);
        menu.style.setProperty("--rows", rows);

        cards.forEach(card => {card.hidden = true;});

        currentItems.forEach(card => {
            card.hidden = false;

            const id = Number(card.dataset.id);
            const quantity = getQuantity(id);

            card.classList.toggle("selected", quantity > 0);
            card.setAttribute("aria-pressed", quantity > 0 ? "true" : "false");

            const oldBadge = card.querySelector(".badge");
            if (oldBadge) {oldBadge.remove();}

            if (quantity > 0) {
                const badge = document.createElement("span");
                badge.className = "badge";
                badge.textContent = quantity;
                card.appendChild(badge);
            }
        });

        let empty = menu.querySelector(".empty");

        if (currentItems.length === 0) {
            if (!empty) {
                empty = document.createElement("p");
                empty.className = "empty";
                menu.appendChild(empty);
            }

            empty.textContent = "Không tìm thấy món nào. Thử từ khóa khác.";
            empty.hidden = false;
        } else if (empty) {
            empty.hidden = true;
        }

        $("prevBtn").disabled = state.page <= 1;
        $("nextBtn").disabled = state.page >= totalPages;
    }

    function renderSummary() {
        const summary = $("summary");
        summary.innerHTML = "";

        const ids = Object.keys(state.order);
        const count = ids.reduce((total, id) => total + state.order[id], 0);
        const total = ids.reduce((sum, id) => {
            const item = findItem(id);
            return sum + (item ? item.price * state.order[id] : 0);
        }, 0);

        if (count === 0) {
            summary.textContent = "Chưa chọn món nào";
            $("orderBtn").disabled = true;
            return;
        }

        const strong = document.createElement("strong");
        strong.textContent = `${count} món · ${money(total)}`;

        const clear = document.createElement("button");
        clear.type = "button";
        clear.className = "clear";
        clear.textContent = "Xóa hết";

        clear.addEventListener("click", () => {
            state.order = {};
            state.notes = {};
            renderMenu();
            renderSummary();
        });

        summary.append(strong, clear);
        $("orderBtn").disabled = false;
    }

    $("search").addEventListener("input", event => {
        state.query = event.target.value;
        state.page = 1;
        renderMenu();
    });

    $("prevBtn").addEventListener("click", () => {
        if (state.page > 1) {
            state.page--;
            renderMenu();
        }
    });

    $("nextBtn").addEventListener("click", () => {
        const { cols, rows } = layout();
        const pageSize = cols * rows;
        const totalPages = Math.max(1, Math.ceil(filtered().length / pageSize));

        if (state.page < totalPages) {
            state.page++;
            renderMenu();
        }
    });

    let resizeTimeout;

    window.addEventListener("resize", () => {
        clearTimeout(resizeTimeout);
        resizeTimeout = setTimeout(() => {renderMenu();}, 150);
    });

    document.addEventListener("keydown", event => {
        if (event.target === $("search")) return;
        if (!detailView.hidden) return;

        if (event.key === "ArrowLeft" && !$("prevBtn").disabled) {
            $("prevBtn").click();
        }

        if (event.key === "ArrowRight" && !$("nextBtn").disabled) {
            $("nextBtn").click();
        }
    });

    $("orderBtn").addEventListener("click", async () => {
        const ids = Object.keys(state.order);

        if (ids.length === 0) {
            alert("Vui lòng chọn món trước khi đặt đơn!");
            return;
        }

        const params = new URLSearchParams(window.location.search);
        const tableId = params.get("table_id");

        if (!tableId) {
            alert("Không tìm thấy thông tin bàn!");
            return;
        }

        const orderData = ids.map(id => ({
            id: Number(id),
            quantity: state.order[id],
            note: state.notes[id] || ""
        }));

        const orderBtn = $("orderBtn");

        try {
            orderBtn.disabled = true;

            const response = await fetch("/api/carts", {
                method: "POST",
                headers: {"Content-Type": "application/json"},
                body: JSON.stringify({
                    tableId: Number(tableId),
                    items: orderData
                })
            });

            const data = await response.json();

            if (!response.ok) {
                alert(data.message || "Không thể lưu giỏ hàng!");
                return;
            }

            window.location.href = `/order?table_id=${encodeURIComponent(tableId)}`;

        } catch (error) {
            console.error("Lỗi lưu giỏ hàng:", error);
            alert("Không thể kết nối đến máy chủ!");
        } finally {
            orderBtn.disabled = false;
        }
    });

    renderMenu();
    renderSummary();
});