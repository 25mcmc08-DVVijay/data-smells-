
import pandas as pd
import re
import json
from pathlib import Path



# STEP 1: Dataset Profiling

def dataset_profiling(df):

    profile = []

    for column in df.columns:

        profile.append([
            column,
            str(df[column].dtype),
            int(df[column].isnull().sum()),
            int(df[column].nunique())
        ])

    return profile



# STEP 2: Missing Value Detection

def detect_missing_values(df):

    missing_values = df.isnull().sum()

    total_missing = missing_values.sum()

    return int(total_missing)




# STEP 3: Duplicate Row Detection

def detect_duplicates(df):

    duplicate_count = df.duplicated().sum()

    return int(duplicate_count)




# STEP 4: Inconsistent Capitalization

def detect_capitalization(df):

    text_columns = df.select_dtypes(
        include=["object", "string"]
    ).columns

    inconsistent_count = 0

    for column in text_columns:

        # Remove missing values
        values = df[column].dropna().astype(str)

        # Convert values to lowercase
        lower_values = values.str.lower()

        # Check capitalization differences
        if lower_values.nunique() < values.nunique():

            inconsistent_count += 1

    return inconsistent_count



# STEP 5: Numerical Outlier Detection

def detect_outliers(df):

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns

    total_outliers = 0

    for column in numeric_columns:

        values = df[column].dropna()

        if len(values) == 0:
            continue

        # Calculate quartiles
        Q1 = values.quantile(0.25)
        Q3 = values.quantile(0.75)

        # Calculate IQR
        IQR = Q3 - Q1

        # Calculate boundaries
        lower_limit = Q1 - 1.5 * IQR
        upper_limit = Q3 + 1.5 * IQR

        # Detect outliers
        outliers = values[
            (values < lower_limit) |
            (values > upper_limit)
        ]

        total_outliers += len(outliers)

    return total_outliers




# STEP 6: Constant Column Detection

def detect_constant_columns(df):

    constant_count = 0

    for column in df.columns:

        unique_count = df[column].nunique()

        if unique_count == 1:

            constant_count += 1

    return constant_count




# STEP 7: Unique Identifier Detection

def detect_unique_identifiers(df):

    unique_id_count = 0

    total_rows = len(df)

    for column in df.columns:

        unique_values = df[column].nunique()

        missing_values = df[column].isnull().sum()

        if (
            total_rows > 1
            and unique_values == total_rows
            and missing_values == 0
        ):

            unique_id_count += 1

    return unique_id_count



# STEP 8: Correlated Feature Detection

def detect_correlations(df):

    correlated_count = 0

    # Select numerical columns
    numeric_df = df.select_dtypes(include="number")

    # Calculate Pearson correlation
    correlation = numeric_df.corr(method="pearson")

    columns = correlation.columns

    # Compare each pair of columns
    for i in range(len(columns)):

        for j in range(i + 1, len(columns)):

            value = correlation.iloc[i, j]

            # Check strong correlation
            if abs(value) >= 0.8:

                correlated_count += 1

    return correlated_count



# STEP 9: Numerical Strings Detection

def detect_numeric_strings(df):

    numeric_string_count = 0

    text_columns = df.select_dtypes(
        include=["object", "string"]
    )

    for column in text_columns.columns:

        values = df[column].dropna()

        if len(values) == 0:
            continue

        # Convert strings into numbers
        converted = pd.to_numeric(
            values,
            errors="coerce"
        )

        numeric_count = converted.notna().sum()

        # Calculate numerical percentage
        ratio = (numeric_count / len(values)) * 100

        if ratio >= 80:

            numeric_string_count += 1

    return numeric_string_count




# STEP 10: Inconsistent Format Detection

def detect_inconsistent_formats(df):

    inconsistent_format_count = 0

    keywords = [
        "date", "phone", "mobile", "postal", "zip"
    ]

    for column in df.columns:

        # Select format-sensitive columns
        if not any(
            word in column.lower()
            for word in keywords
        ):
            continue

        values = df[column].dropna().astype(str)

        patterns = set()

        for value in values:

            # Replace digits with D
            pattern = re.sub(r"\d", "D", value)

            # Replace alphabets with A
            pattern = re.sub(r"[a-zA-Z]", "A", pattern)

            patterns.add(pattern)

        # Check multiple formats
        if len(patterns) > 1:

            inconsistent_format_count += 1

    return inconsistent_format_count



# STEP 11: Dataset Preview

def dataset_preview(df):

    # Select first 10 records
    preview = df.head(10)

    # Convert missing values to JSON null
    return json.loads(
        preview.to_json(orient="values")
    )


# STEP 12: Combine All Analysis Results

def analyze_dataset(df):

    results = {

        # Dataset overview
        "total_rows": len(df),

        "total_columns": len(df.columns),

        "missing_values": detect_missing_values(df),

        "duplicate_records": detect_duplicates(df),

        # Data smell detection
        "capitalization_count": detect_capitalization(df),

        "outlier_count": detect_outliers(df),

        "constant_columns": detect_constant_columns(df),

        "unique_identifiers": detect_unique_identifiers(df),

        "correlated_pairs": detect_correlations(df),

        "numerical_strings": detect_numeric_strings(df),

        "inconsistent_formats": detect_inconsistent_formats(df),

        # Dataset information
        "columns": list(df.columns),

        "preview": dataset_preview(df),

        "profile": dataset_profiling(df)
    }

    return results



# STEP 13: Test the Python Program

if __name__ == "__main__":

    # Locate sample.csv in the backend folder
    file_path = Path(__file__).parent / "sample.csv"

    # Read CSV dataset
    df = pd.read_csv(file_path)

    # Execute all detection algorithms
    results = analyze_dataset(df)

    # Display analysis results
    print(json.dumps(results, indent=4))

    print("\nAnalysis completed successfully.")
