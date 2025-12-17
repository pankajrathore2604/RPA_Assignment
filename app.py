import os
from flask import Flask, render_template, request
from automation import run_automation
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "templates"),
    static_folder=os.path.join(BASE_DIR, "static")
)

@app.route("/", methods=["GET", "POST"])
def dashboard():
    result = None
    csv_data = None

    if request.method == "POST":
        data = {
            "username": request.form.get("username"),
            "password": request.form.get("password"),
            "first_name": request.form.get("first_name"),
            "last_name": request.form.get("last_name"),
            "emp_id": request.form.get("emp_id"),
        }

        # Run the automation script
        status = run_automation(data)
        result = {**data, "status": status}

        # Only read CSV if it exists and is not empty
        csv_file = os.path.join(BASE_DIR, "data", "employees.csv")
        if os.path.exists(csv_file) and os.path.getsize(csv_file) > 0:
            try:
                csv_data = pd.read_csv(csv_file).to_dict(orient="records")
            except Exception as e:
                csv_data = None
                print(f"Error reading CSV: {e}")

    return render_template("dashboard.html", result=result, csv_data=csv_data)

if __name__ == "__main__":
    app.run(debug=True)
