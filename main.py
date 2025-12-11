from flask import Flask, request, jsonify, render_template
import csv
import os

app = Flask(__name__)

# Folder where CSV will be stored
DATA_FOLDER = "data"
CSV_FILE = os.path.join(DATA_FOLDER, "contacts.csv")

# Create folder + CSV file if missing
if not os.path.exists(DATA_FOLDER):
    os.makedirs(DATA_FOLDER)

if not os.path.exists(CSV_FILE):
    with open(CSV_FILE, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["name", "number"])  # header


@app.route("/")
def home():
    return render_template("register.html")


@app.route("/register", methods=["POST"])
def register():
    name = request.form.get("name").strip()
    raw_number = request.form.get("number").strip()

    # Validate: must be 11 digits and start with 09
    if not raw_number.isdigit() or len(raw_number) != 11 or not raw_number.startswith("09"):
        return "❌ Invalid number! Philippine mobile numbers must be 11 digits and start with 09."

    # Convert 09123456789 → +639123456789
    number = "+63" + raw_number[1:]

    # Ensure CSV exists and has header
    if not os.path.exists(CSV_FILE) or os.path.getsize(CSV_FILE) == 0:
        with open(CSV_FILE, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["name", "number"])

    # Check for duplicates
    with open(CSV_FILE, "r") as f:
        reader = csv.reader(f)
        next(reader, None)
        for row in reader:
            if len(row) >= 2 and row[1] == number:
                return "❌ This mobile number is already registered!"

    # Save the validated + converted number
    with open(CSV_FILE, "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([name, number])

    return f"✅ Registration successful! Stored as: {number}"


@app.route("/contacts")
def contacts():
    numbers = []
    with open(CSV_FILE, "r") as f:
        reader = csv.reader(f)
        next(reader)
        for row in reader:
            numbers.append(row[1])

    return jsonify({"contacts": numbers})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
