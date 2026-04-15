from flask import Flask, request, jsonify, render_template 
from flask_cors import CORS
import joblib
import datetime
import pandas as pd
from pymongo import MongoClient
import random
import threading
import time

def background_simulation():

    while True:

        now = datetime.datetime.now()

        hour = now.hour
        day  = now.weekday()

        crowd = generate_crowd(hour)

        service_time = 2

        input_data = pd.DataFrame(
            [[crowd, hour, day, service_time]],
            columns=["crowd_count","hour","day","service_time"]
        )

        prediction = model.predict(input_data)

        minutes = int(prediction[0])

        collection.insert_one({
            "crowd": crowd,
            "date": now.strftime("%Y-%m-%d"),
            "day": day,
            "time": now.strftime("%H:%M"),
            "waiting_time": minutes
        })

        time.sleep(30)   # generate data every 5 seconds

def generate_crowd(hour):

    # Morning
    if 6 <= hour < 10:
        return random.randint(10, 25)

    # Afternoon
    elif 10 <= hour < 16:
        return random.randint(20, 40)

    # Evening rush
    elif 16 <= hour < 21:
        return random.randint(40, 70)

    # Night
    else:
        return random.randint(5, 15)

app = Flask(__name__, template_folder="templates")
CORS(app)

model = joblib.load(r"C:\Users\advai\Documents\smart-queue-project\model\queue_prediction_model.pkl")

client = MongoClient(
"mongodb+srv://advaithy132_db_user:Adv3699%40%23@clusterqueue.zmd4ruu.mongodb.net/?retryWrites=true&w=majority"
)
db = client["smart_queue_db"]
collection = db["crowd_data"]

@app.route("/")
def dashboard():
    return render_template("dashboard.html")

@app.route("/simulate")
def simulate():

    now = datetime.datetime.now()

    hour = now.hour
    day  = now.weekday()

    crowd = generate_crowd(hour)

    service_time = 2

    input_data = pd.DataFrame(
        [[crowd, hour, day, service_time]],
        columns=["crowd_count","hour","day","service_time"]
    )

    prediction = model.predict(input_data)

    minutes = int(prediction[0])

    collection.insert_one({
        "crowd": crowd,
        "hour": hour,
        "day": day,
        "waiting_time": minutes,
        "time": now.strftime("%H:%M")
    })

    return jsonify({
        "crowd": crowd,
        "waiting_time": minutes
    })

'''@app.route("/collect-data", methods=["POST"])
def collect_data():

    data = request.json

    crowd = int(data["crowd"])
    date  = data["date"]
    time  = data["time"]

    dt = datetime.datetime.strptime(date + " " + time, "%Y-%m-%d %H:%M")

    hour = dt.hour
    day  = dt.weekday()

    service_time = 2

    input_data = pd.DataFrame(
        [[crowd, hour, day, service_time]],
        columns=["crowd_count","hour","day","service_time"]
    )

    prediction = model.predict(input_data)

    minutes = int(prediction[0])

    hours = minutes // 60
    mins  = minutes % 60

    if hours > 0:
        formatted_time = f"{hours} hr {mins} min"
    else:
        formatted_time = f"{mins} min"

    # Save data (same as ESP would send)
    collection.insert_one({
        "crowd": crowd,
        "date": date,
        "time": time,
        "waiting_time": minutes
    })

    return jsonify({
        "crowd": crowd,
        "waiting_time": formatted_time
    })'''

@app.route("/history")
def history():

    data = list(collection.find().sort("_id",-1).limit(20))

    crowds=[]
    times=[]

    for item in data:

        crowds.append(item["crowd"])

        times.append(item.get("time","--"))

    return jsonify({
        "crowd":crowds[::-1],
        "time":times[::-1]
    })

@app.route("/latest")
def latest():

    data = collection.find_one(sort=[("_id",-1)])

    if not data:
        return jsonify({
            "crowd": 0,
            "waiting_time": "0 min",
            "date": "--",
            "time": "--"
        })

    minutes = data["waiting_time"]

    hours = minutes // 60
    mins  = minutes % 60

    if hours > 0:
        formatted = f"{hours} hr {mins} min"
    else:
        formatted = f"{mins} min"

    return jsonify({
        "crowd": data["crowd"],
        "date": data["date"],
        "time": data["time"],
        "waiting_time": formatted

        
    })

'''@app.route("/predict", methods=["POST"])
def predict():

    data = request.json
    crowd = int(data["crowd"])

    hour = datetime.datetime.now().hour
    day = datetime.datetime.now().weekday()
    service_time = 2

    input_data = pd.DataFrame(
        [[crowd, hour, day, service_time]],
        columns=["crowd_count","hour","day","service_time"]
    )

    prediction = model.predict(input_data)

    minutes = int(prediction[0])

    hours = minutes // 60
    mins = minutes % 60

    if hours > 0:
        formatted = f"{hours} hr {mins} min"
    else:
        formatted = f"{mins} min"

    collection.insert_one({
        "crowd":crowd,
        "waiting_time":minutes,
        "hour":hour,
        "day":day
    })

    return jsonify({
        "crowd":crowd,
        "waiting_time":formatted
    })'''

thread = threading.Thread(target=background_simulation)
thread.daemon = True
thread.start()

app.run(port=5000)