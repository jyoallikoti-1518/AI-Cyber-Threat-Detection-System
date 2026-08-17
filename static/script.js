let threatChart;
let pieChart;


// ---------------- LIVE DASHBOARD ----------------

async function updateLiveDashboard() {

    try {

        const response = await fetch("/api/live");

        const data = await response.json();

        if (data.error) {
            console.log(data.error);
            return;
        }

        // Update numbers
        document.getElementById("liveTotal").textContent = data.total;
        document.getElementById("liveThreats").textContent = data.threats;
        document.getElementById("liveSafe").textContent = data.safe;
        // Update live detection logs
const logTable = document.getElementById("liveLogs");

if (logTable && data.logs) {

    logTable.innerHTML = "";

    data.logs.forEach((log, index) => {

        const row = document.createElement("tr");

        row.innerHTML = `
            <td>${log.time}</td>
            <td>${log.attack}</td>
            <td>${log.status}</td>
        `;

        logTable.appendChild(row);
    });
}


        // Risk level
        let risk = "Low";

        if (data.total > 0) {

            const percentage =
                (data.threats / data.total) * 100;

            if (percentage >= 1) {
                risk = "High";
            }
            else if (percentage > 0) {
                risk = "Medium";
            }
        }

        document.getElementById("liveRisk").textContent = risk;


        // Update charts
        updateCharts(data.safe, data.threats);


    } catch (error) {

        console.log("Live dashboard error:", error);

    }
}


// ---------------- CHARTS ----------------

function updateCharts(safe, threats) {

    const canvas = document.getElementById("threatChart");

    if (canvas) {

        if (threatChart) {
            threatChart.destroy();
        }

        threatChart = new Chart(canvas, {

            type: "bar",

            data: {

                labels: ["Safe", "Threat"],

                datasets: [{
                    label: "Live Traffic",
                    data: [safe, threats]
                }]

            }

        });

    }


    const pieCanvas = document.getElementById("pieChart");

    if (pieCanvas) {

        if (pieChart) {
            pieChart.destroy();
        }

        pieChart = new Chart(pieCanvas, {

            type: "pie",

            data: {

                labels: [
                    "SAFE",
                    "THREAT"
                ],

                datasets: [{

                    data: [
                        safe,
                        threats
                    ],

                    backgroundColor: [
                        "#00FF99",
                        "#FF4D4D"
                    ]

                }]

            },

            options: {
                responsive: true,
                maintainAspectRatio: false
            }

        });

    }

}


// First update
updateLiveDashboard();


// Update every 2 seconds
setInterval(updateLiveDashboard, 2000);