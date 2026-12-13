
// 1. Access HTML Elements

const csvFile = document.getElementById("csvFile");
const analyzeBtn = document.getElementById("analyzeBtn");
const fileStatus = document.getElementById("fileStatus");

const API_URL = "http://127.0.0.1:5000/analyze";

let smellChart = null;


// 2. File Selection and Validation

csvFile.addEventListener("change", function () {

    const file = csvFile.files[0];

    if (!file) {
        fileStatus.textContent = "No file selected";
        return;
    }

    if (!file.name.toLowerCase().endsWith(".csv")) {

        fileStatus.textContent = "Please select a CSV file.";
        fileStatus.style.color = "red";

        csvFile.value = "";
        return;
    }

    fileStatus.textContent = "Selected file: " + file.name;
    fileStatus.style.color = "green";
});


// 3. Connect Frontend to Flask Backend

analyzeBtn.addEventListener("click", async function () {

    const file = csvFile.files[0];

    // Check whether a file is selected
    if (!file) {

        fileStatus.textContent = "Please select a CSV file.";
        fileStatus.style.color = "red";

        return;
    }

    // Create FormData to send the file
    const formData = new FormData();

    formData.append("file", file);

    // Display loading message
    fileStatus.textContent = "Analyzing dataset...";
    fileStatus.style.color = "#0f766e";

    analyzeBtn.disabled = true;
    csvFile.disabled = true;
    analyzeBtn.textContent = "Analyzing...";

    try {

        // Send CSV file to Flask backend
        const response = await fetch(API_URL, {

            method: "POST",

            body: formData
        });

        // Convert JSON response into JavaScript object
        const data = await response.json();

        // Check for backend errors
        if (!response.ok) {

            throw new Error(
                data.error || "Dataset analysis failed"
            );
        }

        // Display actual analysis results
        displayOverview(data);
        displayPreview(data);
        displayProfile(data);
        displaySmells(data);
        displayChart(data);

        fileStatus.textContent =
            "Analysis completed successfully: " + data.filename;

        fileStatus.style.color = "green";

    } catch (error) {

        if (error instanceof TypeError) {

            fileStatus.textContent =
                "Unable to connect to Flask backend. Check the server.";

        } else {

            fileStatus.textContent = error.message;
        }

        fileStatus.style.color = "red";

        console.error(error);

    } finally {

        // Enable controls after analysis
        analyzeBtn.disabled = false;
        csvFile.disabled = false;
        analyzeBtn.textContent = "Analyze Dataset";
    }
});


// 4. Display Dataset Overview

function displayOverview(data) {

    document.getElementById("totalRows").textContent =
        data.total_rows;

    document.getElementById("totalColumns").textContent =
        data.total_columns;

    document.getElementById("missingValues").textContent =
        data.missing_values;

    document.getElementById("duplicateRecords").textContent =
        data.duplicate_records;
}


// 5. Display Dataset Preview

function displayPreview(data) {

    const thead = document.querySelector("#previewTable thead");
    const tbody = document.querySelector("#previewTable tbody");

    // Clear previous results
    thead.innerHTML = "";
    tbody.innerHTML = "";

    // Create column headings
    const headerRow = document.createElement("tr");

    data.columns.forEach(function (column) {

        const th = document.createElement("th");

        th.textContent = column;

        headerRow.appendChild(th);
    });

    thead.appendChild(headerRow);

    // Create dataset rows
    data.preview.forEach(function (row) {

        const tr = document.createElement("tr");

        row.forEach(function (value) {

            const td = document.createElement("td");

            if (value === null || value === "") {

                td.textContent = "Missing";
                td.style.color = "red";

            } else {

                td.textContent = value;
            }

            tr.appendChild(td);
        });

        tbody.appendChild(tr);
    });

    document.getElementById("previewStatus").textContent =
        "Showing " + data.preview.length +
        " of " + data.total_rows + " records.";
}


// 6. Display Column Information

function displayProfile(data) {

    const tbody = document.querySelector("#profileTable tbody");

    tbody.innerHTML = "";

    data.profile.forEach(function (row) {

        const tr = document.createElement("tr");

        row.forEach(function (value) {

            const td = document.createElement("td");

            td.textContent = value;

            tr.appendChild(td);
        });

        tbody.appendChild(tr);
    });
}


// 7. Update Data Smell Status

function updateSmell(id, count) {

    const countCell = document.getElementById(id);

    const statusCell = countCell.nextElementSibling;

    countCell.textContent = count;

    if (count > 0) {

        statusCell.textContent = "Detected";
        statusCell.className = "detected";

    } else {

        statusCell.textContent = "Not Detected";
        statusCell.className = "not-detected";
    }
}


// 8. Display Data Smell Results

function displaySmells(data) {

    updateSmell("smellMissing", data.missing_values);

    updateSmell("smellDuplicates", data.duplicate_records);

    updateSmell("capitalizationCount", data.capitalization_count);

    updateSmell("outlierCount", data.outlier_count);

    updateSmell("constantCount", data.constant_columns);

    updateSmell("uniqueIdCount", data.unique_identifiers);

    updateSmell("correlatedCount", data.correlated_pairs);

    updateSmell("numericStringCount", data.numerical_strings);

    updateSmell("formatCount", data.inconsistent_formats);
}


// 9. Data Smell Visualization

function displayChart(data) {

    if (typeof Chart === "undefined") {

        console.log("Chart.js is not loaded.");

        return;
    }

    const ctx = document.getElementById("smellChart");

    // Remove previous chart
    if (smellChart !== null) {

        smellChart.destroy();
    }

    // Create new bar chart
    smellChart = new Chart(ctx, {

        type: "bar",

        data: {

            labels: [
                "Missing Values",
                "Duplicates",
                "Capitalization",
                "Outliers",
                "Constant Columns",
                "Unique Identifiers",
                "Correlated Features",
                "Numerical Strings",
                "Inconsistent Formats"
            ],

            datasets: [{

                label: "Detected Count",

                data: [
                    data.missing_values,
                    data.duplicate_records,
                    data.capitalization_count,
                    data.outlier_count,
                    data.constant_columns,
                    data.unique_identifiers,
                    data.correlated_pairs,
                    data.numerical_strings,
                    data.inconsistent_formats
                ],

                backgroundColor: "#0f766e",

                borderRadius: 5
            }]
        },

        options: {

            responsive: true,

            scales: {

                y: {

                    beginAtZero: true,

                    ticks: {
                        precision: 0
                    }
                }
            },

            plugins: {

                legend: {
                    display: false
                }
            }
        }
    });
}
