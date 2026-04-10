const ctx = document.getElementById("chart").getContext("2d")

let chart = new Chart(ctx, {
    type: "line",
    data: {
        labels: [],
        datasets: [{
            label: "Crowd Level",
            data: [],
            borderColor: "blue",
            fill: false
        }]
    }
})

function crowdStatus(crowd) {

    if (crowd < 20) return "Low"

    if (crowd < 50) return "Medium"

    return "High"

}

async function predict() {

    let crowd = document.getElementById("crowdInput").value

    const res = await fetch("/predict", {

        method: "POST",

        headers: {
            "Content-Type": "application/json"
        },

        body: JSON.stringify({
            crowd: crowd
        })

    })

    const data = await res.json()

    document.getElementById("crowd").innerText = data.crowd
    document.getElementById("wait").innerText = data.waiting_time

    let status = crowdStatus(data.crowd)

    document.getElementById("status").innerText = status

    loadHistory()

}

async function loadHistory() {

    const res = await fetch("/history")

    const data = await res.json()

    chart.data.labels = data.time
    chart.data.datasets[0].data = data.crowd

    chart.update()

    document.getElementById("total").innerText = data.crowd.length

}

loadHistory()