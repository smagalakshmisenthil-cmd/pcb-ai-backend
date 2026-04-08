from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import random

app = FastAPI()

# ✅ CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load data
data = pd.read_csv("../data/pcb_data.csv")

# -------------------------------
# DEFECT LOGIC
# -------------------------------
def detect_defect(row):
    if row["Paste_Volume"] > 140 and row["Paste_Height"] > 160 and row["Alignment_Offset"] > 80:
        return "Solder Bridge"
    elif row["Paste_Volume"] < 75 and row["Paste_Height"] < 90:
        return "Insufficient Solder"
    elif row["Placement_Error_um"] > 40:
        return "Missing Component"
    elif row["Temperature_C"] > 270:
        return "Short Circuit"
    else:
        return "No Defect"

def generate_response(row):
    if row["Predicted_Defect"] == "Solder Bridge":
        return f"Solder Bridge detected in {row['PCB_ID']}"
    elif row["Predicted_Defect"] == "Insufficient Solder":
        return f"Insufficient solder in {row['PCB_ID']}"
    elif row["Predicted_Defect"] == "Missing Component":
        return f"Missing component in {row['PCB_ID']}"
    elif row["Predicted_Defect"] == "Short Circuit":
        return f"Short circuit risk in {row['PCB_ID']}"
    else:
        return f"{row['PCB_ID']} is normal"

# Apply once
data["Predicted_Defect"] = data.apply(detect_defect, axis=1)
data["AI_Response"] = data.apply(generate_response, axis=1)

# -------------------------------
# API
# -------------------------------

@app.get("/data")
def get_data():
    # simulate real-time
    data["Temperature_C"] = data["Temperature_C"].apply(
        lambda x: x + random.randint(-3, 3)
    )

    data["Predicted_Defect"] = data.apply(detect_defect, axis=1)
    data["AI_Response"] = data.apply(generate_response, axis=1)

    return data.to_dict(orient="records")


@app.get("/defects")
def get_defects():
    return data[data["Predicted_Defect"] != "No Defect"].to_dict(orient="records")


@app.get("/chat")
def chat(query: str):
    query = query.lower()

    if "all" in query:
        return data.to_dict(orient="records")

    elif "defect" in query:
        return data[data["Predicted_Defect"] != "No Defect"].to_dict(orient="records")

    elif "pcb" in query:
        pcb = query.split()[-1].upper()
        return data[data["PCB_ID"] == pcb].to_dict(orient="records")

    else:
        return []
import os

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)