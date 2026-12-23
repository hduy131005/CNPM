document.addEventListener("DOMContentLoaded", () => {
    const dataElement = document.getElementById("dashboardData");
    if (!dataElement) return;

    const data = JSON.parse(dataElement.textContent);
    const colors = ["#B8860B", "#3E2F1F", "#A0522D", "#D6B76C", "#8C795D", "#C5A46D", "#A9A08B", "#6E5035"];

    const revenueCanvas = document.getElementById("revenueChart");
    const revenueLabels = data.revenueLabels;
    const revenueValues = data.revenue;

    const revenueChart = new Chart(revenueCanvas, {
        type: "bar",
        data: {
            labels: revenueLabels,
            datasets: [{
                label: "Doanh thu",
                data: revenueValues,
                backgroundColor: revenueValues.map((value, index) => index === 2 ? "#B8860B" : "#3E2F1F"),
                borderRadius: 4,
                borderSkipped: false,
                barPercentage: 0.65,
                categoryPercentage: 0.7
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: (context) => context.raw.toLocaleString("vi-VN") + "đ"
                    }
                }
            },
            scales: {
                x: {
                    grid: { display: false },
                    ticks: {
                        color: "#777",
                        font: { family: "IBM Plex Mono", size: 11 }
                    },
                    border: { display: false }
                },
                y: {
                    beginAtZero: true,
                    ticks: {
                        stepSize: 10000000,
                        color: "#999",
                        callback: (value) => value === 0 ? "0" : value / 1000000 + " tr",
                        font: { family: "IBM Plex Mono", size: 11 }
                    },
                    grid: { color: "#E6DCC6" },
                    border: { display: false }
                }
            }
        }
    });

    const foodCanvas = document.getElementById("foodChart");

    const foodChart = new Chart(foodCanvas, {
        type: "doughnut",
        data: {
            labels: data.foodNames,
            datasets: [{
                data: data.foodValues,
                backgroundColor: colors,
                borderColor: "#FFFFFF",
                borderWidth: 3,
                hoverOffset: 8
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            cutout: "62%",
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: (context) => {
                            const total = context.dataset.data.reduce((sum, value) => sum + value, 0);
                            const percentage = (context.raw / total * 100).toFixed(1);
                            return `${context.label}: ${context.raw} phần (${percentage}%)`;
                        }
                    }
                }
            }
        }
    });

    const legendContainer = document.getElementById("foodLegend");

    function renderFoodLegend() {
        const total = data.foodValues.reduce((sum, value) => sum + value, 0);
        legendContainer.innerHTML = "";

        data.foodNames.forEach((name, index) => {
            const value = data.foodValues[index];
            const percentage = total ? (value / total * 100).toFixed(1) : 0;

            const item = document.createElement("div");
            item.className = "legend-item";

            const nameContainer = document.createElement("div");
            nameContainer.className = "legend-name";

            const color = document.createElement("span");
            color.className = "legend-color";
            color.style.backgroundColor = colors[index % colors.length];

            const label = document.createElement("span");
            label.textContent = name;

            const valueLabel = document.createElement("span");
            valueLabel.className = "legend-value";
            valueLabel.textContent = `${percentage}%`;

            nameContainer.append(color, label);
            item.append(nameContainer, valueLabel);
            legendContainer.appendChild(item);
        });
    }

    renderFoodLegend();

    const startDate = document.getElementById("startDate");
    const endDate = document.getElementById("endDate");

    function updateRevenueChart() {
        if (!startDate.value || !endDate.value) return;

        if (startDate.value > endDate.value) {
            alert("Ngày bắt đầu không được lớn hơn ngày kết thúc!");
            return;
        }

        const start = new Date(startDate.value + "T00:00:00");
        const end = new Date(endDate.value + "T00:00:00");
        const labels = [];
        const values = [];
        const current = new Date(start);

        while (current <= end && labels.length < 366) {
            const label = `${current.getDate()}/${current.getMonth() + 1}`;
            labels.push(label);

            const originalIndex = revenueLabels.indexOf(label);
            values.push(originalIndex !== -1 ? revenueValues[originalIndex] : 0);

            current.setDate(current.getDate() + 1);
        }

        revenueChart.data.labels = labels;
        revenueChart.data.datasets[0].data = values;
        revenueChart.data.datasets[0].backgroundColor = values.map((value, index) =>
            index === values.indexOf(Math.max(...values)) ? "#B8860B" : "#3E2F1F"
        );

        revenueChart.update();
    }

    startDate.addEventListener("change", updateRevenueChart);
    endDate.addEventListener("change", updateRevenueChart);
});