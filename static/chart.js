const ctx = document.getElementById("ttlChart").getContext("2d");

const gradient = ctx.createLinearGradient(0, 0, 0, 400);
gradient.addColorStop(0, 'rgba(102, 252, 241, 0.5)');
gradient.addColorStop(1, 'rgba(102, 252, 241, 0)');

let chart = new Chart(ctx, {
    type: "line",
    data: {
        labels: [],
        datasets: [{
            label: "TTL Change",
            data: [],
            borderColor: "#66fcf1",
            backgroundColor: gradient,
            fill: true,
            tension: 0.4,
            pointRadius: 3,
            pointHoverRadius: 6
        }]
    },
    options: {
        responsive: true,
        plugins: {
            legend: { labels: { color: "#66fcf1" } },
            tooltip: {
                mode: 'index',
                intersect: false,
                backgroundColor: '#1f2833',
                titleColor: '#66fcf1',
                bodyColor: '#c5c6c7'
            }
        },
        scales: {
            x: { 
                ticks: { color: "#c5c6c7" }, 
                grid: { color: "#1f2833" } 
            },
            y: { 
                beginAtZero: true, 
                ticks: { color: "#c5c6c7" }, 
                grid: { color: "#1f2833" } 
            }
        }
    }
});
