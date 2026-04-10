from flask import Flask, request, jsonify, render_template 
from flask_cors import CORS
import joblib
import datetime
import pandas as pd
from pymongo import MongoClient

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

@app.route("/history")
def history():

    data = list(collection.find().sort("_id",-1).limit(20))

    crowds=[]
    times=[]

    for item in data:

        crowds.append(item["crowd"])

        times.append(item["time"])

    return jsonify({
        "crowd":crowds[::-1],
        "time":times[::-1]
    })

@app.route("/predict", methods=["POST"])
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
    })

app.run(port=5000)