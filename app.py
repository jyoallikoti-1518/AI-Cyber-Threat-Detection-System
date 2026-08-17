from flask import Flask, render_template, request, send_file,jsonify
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
import pandas as pd
import numpy as np
import joblib
import os

app = Flask(__name__)

# ---------------- LOAD MODELS ----------------
model = joblib.load("model/attack_model.pkl")
#print(model.feature_names_in_)
label_encoder = joblib.load("model/attack_encoder.pkl")

live_model = joblib.load("model/live_model.pkl")
live_encoder = joblib.load("model/live_label_encoder.pkl")

latest_report = {}

# ---------------- HOME ----------------
@app.route("/")
def home():
    return render_template(
        "index.html",
        total=0,
        threats=0,
        safe=0,
        attacks=[],
        logs=[],
        attack_summary={},
        prediction=None
    )
# ---------------- CSV PREDICTION ----------------
@app.route("/predict", methods=["POST"])
def predict():

    global latest_report

    try:
        file = request.files["file"]

        if file.filename == "":
            return render_template(
                "index.html",
                total=0,
                threats=0,
                safe=0,
                attacks=[],
                logs=[],
                attack_summary={},
                prediction="Please upload a CSV file."
            )

        data = pd.read_csv(file)
        data.columns = data.columns.str.strip()

        if "Label" in data.columns:
            data = data.drop(columns=["Label"])

        data = data.apply(pd.to_numeric, errors="coerce")
        data.replace([np.inf, -np.inf], np.nan, inplace=True)
        data.fillna(0, inplace=True)

        data = data.reindex(columns=model.feature_names_in_, fill_value=0)

        predictions = model.predict(data)
        attack_names = label_encoder.inverse_transform(predictions)

        total = len(attack_names)
        threats = sum(1 for attack in attack_names if attack != "BENIGN")
        safe = total - threats

        attack_summary = {}

        for attack in attack_names:
            if attack != "BENIGN":
                attack_summary[attack] = attack_summary.get(attack, 0) + 1

        logs = []

        # Show first 10 Safe records
        safe_count = 0
        for i, attack in enumerate(attack_names):
            if attack == "BENIGN":
                logs.append({
                    "record": i + 1,
                    "attack": attack,
                    "status": "🟢 Safe"
                })
                safe_count += 1
                if safe_count == 10:
                    break

        # Show first 10 Threat records
        threat_count = 0
        for i, attack in enumerate(attack_names):
            if attack != "BENIGN":
                logs.append({
                    "record": i + 1,
                    "attack": attack,
                    "status": "🚨 Threat"
                })
                threat_count += 1
                if threat_count == 10:
                    break

        latest_report = {
            "total": total,
            "safe": safe,
            "threats": threats,
            "attack_summary": attack_summary,
            "logs": logs
        }

        risk = (threats / total) * 100

        if risk == 0:
            status = "SAFE"
        elif risk < 1:
            status = "LOW RISK"
        else:
            status = "THREAT DETECTED"

        return render_template(
            "index.html",
            total=total,
            threats=threats,
            safe=safe,
            status=status,
            attacks=attack_names,
            logs=logs,
            attack_summary=attack_summary,
            prediction="Analysis Completed Successfully"
        )

    except Exception as e:
        print(e)

        return render_template(
            "index.html",
            total=0,
            threats=0,
            safe=0,
            attacks=[],
            logs=[],
            attack_summary={},
            prediction=f"Error: {e}"
        )
    # ---------------- LIVE DETECTION ----------------

@app.route("/live")
def live():

    try:

        df = pd.read_csv("live_detection/flows.csv")

        df.columns = df.columns.str.strip()

        protocol_map = {
            "TCP": 1,
            "UDP": 2
        }

        df["Protocol"] = df["Protocol"].map(protocol_map).fillna(0)

        X = df[[
            "Protocol",
            "Src_Port",
            "Dst_Port",
            "Packet_Length"
        ]]

        pred = live_model.predict(X)

        labels = live_encoder.inverse_transform(pred)

        total = len(labels)

        threats = sum(
            1 for x in labels
            if x == "THREAT"
        )

        safe = total - threats

        logs = []

        for i in range(min(20, total)):

            logs.append({
                "record": i + 1,
                "attack": labels[i],
                "status": "🚨 Threat"
                if labels[i] == "THREAT"
                else "🟢 Safe"
            })

        attack_summary = {
            "Threat": threats,
            "Safe": safe
        }

        return render_template(
            "index.html",
            total=total,
            threats=threats,
            safe=safe,
            attacks=[],
            logs=logs,
            attack_summary=attack_summary,
            prediction="Live Detection Running"
        )

    except Exception as e:

        return {
            "error": str(e)
        }


# ---------------- LIVE API ----------------

@app.route("/api/live")
def api_live():

    global latest_report

    try:

        df = pd.read_csv("live_detection/flows.csv")
        df.columns = df.columns.str.strip()

        if df.empty:
            return jsonify({
                "total": 0,
                "threats": 0,
                "safe": 0,
                "logs": []
            })

        protocol_map = {
            "TCP": 1,
            "UDP": 2
        }

        df["Protocol"] = df["Protocol"].map(protocol_map).fillna(0)

        X = df[[
            "Protocol",
            "Src_Port",
            "Dst_Port",
            "Packet_Length"
        ]]

        pred = live_model.predict(X)

        labels = live_encoder.inverse_transform(pred)

        total = len(labels)

        threats = sum(
            1 for x in labels
            if x == "THREAT"
        )

        safe = total - threats

        # ---------------- RECENT LOGS ----------------

        logs = []

        recent_indices = df.tail(20).index

        for i in recent_indices:

            if "Time" in df.columns:
                time_value = str(df.loc[i, "Time"])
            else:
                time_value = f"Record {i + 1}"

            logs.append({
                "time": time_value,
                "attack": labels[i],
                "status": "🚨 Threat"
                if labels[i] == "THREAT"
                else "🟢 Safe"
            })

        # ---------------- SAVE REPORT ----------------

        latest_report = {
            "total": total,
            "threats": threats,
            "safe": safe,
            "attack_summary": {
                "Threat": threats,
                "Safe": safe
            },
            "logs": [
                {
                    "record": i + 1,
                    "attack": labels[i],
                    "status": "🚨 Threat"
                    if labels[i] == "THREAT"
                    else "🟢 Safe"
                }
                for i in recent_indices
            ]
        }

        # ---------------- SEND TO JAVASCRIPT ----------------

        return jsonify({
            "total": total,
            "threats": threats,
            "safe": safe,
            "logs": logs
        })

    except Exception as e:

        return jsonify({
            "error": str(e)
        })


# ---------------- DOWNLOAD PDF REPORT ----------------

@app.route("/download_report")
def download_report():

    global latest_report

    pdf_file = "Cyber_Threat_Report.pdf"

    doc = SimpleDocTemplate(pdf_file)

    styles = getSampleStyleSheet()

    story = []


    story.append(
        Paragraph(
            "AI-Based Real-Time Cyber Threat Detection Report",
            styles["Title"]
        )
    )

    story.append(
        Paragraph(
            "<br/>",
            styles["Normal"]
        )
    )


    story.append(
        Paragraph(
            f"Total Records : {latest_report.get('total', 0)}",
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            f"Threat Records : {latest_report.get('threats', 0)}",
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            f"Safe Records : {latest_report.get('safe', 0)}",
            styles["Normal"]
        )
    )


    story.append(
        Paragraph(
            "<br/><b>Attack Summary</b>",
            styles["Heading2"]
        )
    )


    for attack, count in latest_report.get(
        "attack_summary", {}
    ).items():

        story.append(
            Paragraph(
                f"{attack} : {count}",
                styles["Normal"]
            )
        )


    story.append(
        Paragraph(
            "<br/><b>Detection Logs</b>",
            styles["Heading2"]
        )
    )


    for log in latest_report.get("logs", []):

        story.append(
            Paragraph(
                f"Record {log['record']} - "
                f"{log['attack']} - "
                f"{log['status']}",
                styles["Normal"]
            )
        )


    doc.build(story)

    return send_file(
        pdf_file,
        as_attachment=True
    )


# ---------------- RUN APP ----------------

if __name__ == "__main__":

    app.run(debug=True)