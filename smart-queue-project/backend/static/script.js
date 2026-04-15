const ctx = document.getElementById("chart").getContext("2d")
const crowdInput = document.getElementById("crowdInput")
const predictButton = document.getElementById("predictButton")
const formMessage = document.getElementById("formMessage")

let chart = new Chart(ctx, {
    type: "line",
    data: {
        labels: [],
        datasets: [{
            label: "Crowd Level",
            data: [],
            borderColor: "#355cff",
            backgroundColor: "rgba(53, 92, 255, 0.1)",
            fill: true,
            tension: 0.35,
            pointRadius: 2
        }]
    },
    options: {
        maintainAspectRatio: false,
        scales: {
            y: {
                beginAtZero: true,
                ticks: {
                    precision: 0
                }
            }
        }
    }
})

function crowdStatus(crowd) {
    if (crowd < 20) return "Low"
    if (crowd < 50) return "Medium"
    return "High"
}

function showMessage(message, type = "success") {
    formMessage.textContent = message
    formMessage.classList.remove("error", "success")
    formMessage.classList.add(type)
}

/*async function predict() {
    const crowdValue = crowdInput.value
    const crowd = Number(crowdValue)

    if (crowdValue === "" || Number.isNaN(crowd) || crowd < 0) {
        showMessage("Please enter a valid crowd size (0 or higher).", "error")
        return
    }

    predictButton.disabled = true
    showMessage("Generating prediction...")

    try {
        const res = await fetch("/predict", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ crowd })
        })

        if (!res.ok) {
            throw new Error("Prediction request failed")
        }

        const data = await res.json()

        document.getElementById("crowd").innerText = data.crowd
        document.getElementById("wait").innerText = data.waiting_time
        document.getElementById("status").innerText = crowdStatus(data.crowd)

        await loadHistory()
        showMessage("Prediction updated successfully.")
    } catch (error) {
        showMessage("Unable to fetch prediction. Please try again.", "error")
    } finally {
        predictButton.disabled = false
    }
}*/

async function fetchLatest() {

    const res = await fetch("/latest")

    const data = await res.json()

    document.getElementById("crowd").innerText = data.crowd
    document.getElementById("wait").innerText = data.waiting_time
    document.getElementById("status").innerText = crowdStatus(data.crowd)

    loadHistory()
}

async function loadHistory() {
    const res = await fetch("/history")

    if (!res.ok) {
        showMessage("Unable to load crowd history.", "error")
        return
    }

    const data = await res.json()

    chart.data.labels = data.time
    chart.data.datasets[0].data = data.crowd
    chart.update()

    document.getElementById("total").innerText = data.crowd.length
}

fetchLatest()
setInterval(fetchLatest, 3000)