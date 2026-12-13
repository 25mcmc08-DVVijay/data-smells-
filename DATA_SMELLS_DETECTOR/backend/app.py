
from flask import Flask, request, jsonify
from flask_cors import CORS
from DATA_SMELLS import analyze_dataset
import pandas as pd

# Initialize Flask application
app = Flask(__name__)

# Allow communication with the frontend
CORS(app, origins=[
    "http://localhost:5500",
    "http://127.0.0.1:5500"
])

# Maximum upload size: 20 MB
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024


# STEP 1: Home Route

@app.route("/", methods=["GET"])
def home():

    return jsonify({
        "message": "Data Smell Detector Backend is running"
    })


# STEP 2: Dataset Analysis API

@app.route("/analyze", methods=["POST"])
def analyze():

    # Check whether a file is received
    if "file" not in request.files:

        return jsonify({
            "error": "No file uploaded"
        }), 400

    file = request.files["file"]

    # Check whether a file is selected
    if file.filename == "":

        return jsonify({
            "error": "No file selected"
        }), 400

    # Validate CSV file extension
    if not file.filename.lower().endswith(".csv"):

        return jsonify({
            "error": "Only CSV files are allowed"
        }), 400

    try:

        # Read the uploaded CSV file
        df = pd.read_csv(file)

        # Check whether the dataset is empty
        if df.empty:

            return jsonify({
                "error": "The dataset is empty"
            }), 400

        # Execute data smell detection algorithms
        results = analyze_dataset(df)

        # Add filename to the results
        results["filename"] = file.filename

        # Return analysis results to frontend
        return jsonify(results), 200

    except pd.errors.EmptyDataError:

        return jsonify({
            "error": "The uploaded CSV file is empty"
        }), 400

    except pd.errors.ParserError:

        return jsonify({
            "error": "Invalid CSV file format"
        }), 400

    except UnicodeDecodeError:

        return jsonify({
            "error": "Please upload a UTF-8 encoded CSV file"
        }), 400

    except Exception:

        app.logger.exception("Dataset analysis failed")

        return jsonify({
            "error": "Dataset analysis failed"
        }), 500


# STEP 3: File Size Error

@app.errorhandler(413)
def file_too_large(error):

    return jsonify({
        "error": "File size exceeds the 20 MB limit"
    }), 413


# STEP 4: Run Flask Server

if __name__ == "__main__":

    app.run(debug=True, port=5000)
