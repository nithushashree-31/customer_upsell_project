import os
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, send_from_directory
from werkzeug.utils import secure_filename
import pandas as pd
import io
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ---- Flask setup ----
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key")
UPLOAD_FOLDER = os.path.join("static", "uploads")
CHART_FOLDER = os.path.join("static", "charts")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(CHART_FOLDER, exist_ok=True)
ALLOWED_EXTENSIONS = {"csv"}

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

# Simple in-memory store (use session/db for production)
STATE = {
    "csv_path": None,
    "df_head_html": None,
    "df_info": None,
    "summary_html": None,
    "columns": []
}

@app.route("/")
def home():
    return render_template("home.html")

@app.route("/data", methods=["GET", "POST"])
def data_page():
    if request.method == "POST":
        if "file" not in request.files:
            flash("No file part", "error")
            return redirect(request.url)
        file = request.files["file"]
        if file.filename == "":
            flash("No file selected", "error")
            return redirect(request.url)
        if file and allowed_file(file.filename):
            filename = secure_filename(f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{file.filename}")
            filepath = os.path.join(UPLOAD_FOLDER, filename)
            file.save(filepath)
            try:
                df = pd.read_csv(filepath)
            except Exception as e:
                flash(f"Failed to read CSV: {e}", "error")
                return redirect(request.url)

            # store state
            STATE["csv_path"] = filepath
            STATE["columns"] = list(df.columns)
            STATE["df_head_html"] = df.head(20).to_html(classes="table table-striped", index=False)
            desc = df.describe(include="all", datetime_is_numeric=True).transpose()
            STATE["summary_html"] = desc.to_html(classes="table table-compact", na_rep="-")
            buffer = io.StringIO()
            df.info(buf=buffer)
            STATE["df_info"] = buffer.getvalue()

            # generate charts
            make_charts(df)

            flash("File uploaded successfully. Preview and stats generated.", "success")
            return redirect(url_for("data_page"))
        else:
            flash("Allowed file type: .csv", "error")
            return redirect(request.url)

    return render_template("data.html",
                           df_head_html=STATE.get("df_head_html"),
                           summary_html=STATE.get("summary_html"),
                           df_info=STATE.get("df_info"),
                           columns=STATE.get("columns"),
                           csv_path=STATE.get("csv_path"))

def make_charts(df: pd.DataFrame):
    # Save a few common charts if numeric columns exist
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    if len(numeric_cols) == 0:
        return
    sample_cols = numeric_cols[:6]

    # Histogram
    plt.figure()
    df[sample_cols].hist(bins=30, figsize=(10,6))
    plt.tight_layout()
    plt.savefig(os.path.join(CHART_FOLDER, "histogram.png"))
    plt.close()

    # Boxplot
    plt.figure()
    df[sample_cols].plot(kind="box")
    plt.title("Boxplot (sample numeric columns)")
    plt.tight_layout()
    plt.savefig(os.path.join(CHART_FOLDER, "boxplot.png"))
    plt.close()

    # Scatter (first two numeric columns)
    if len(sample_cols) >= 2:
        plt.figure()
        plt.scatter(df[sample_cols[0]], df[sample_cols[1]])
        plt.xlabel(sample_cols[0])
        plt.ylabel(sample_cols[1])
        plt.title("Scatterplot")
        plt.tight_layout()
        plt.savefig(os.path.join(CHART_FOLDER, "scatterplot.png"))
        plt.close()

    # Correlation heatmap
    corr = df[sample_cols].corr(numeric_only=True)
    plt.figure(figsize=(6,5))
    plt.imshow(corr, interpolation='nearest')
    plt.xticks(range(len(sample_cols)), sample_cols, rotation=45, ha="right")
    plt.yticks(range(len(sample_cols)), sample_cols)
    plt.colorbar()
    plt.title("Correlation Heatmap")
    plt.tight_layout()
    plt.savefig(os.path.join(CHART_FOLDER, "heatmap.png"))
    plt.close()

    # Line plot (first numeric column over index)
    plt.figure()
    plt.plot(df.index, df[sample_cols[0]])
    plt.title(f"Line Plot: {sample_cols[0]}")
    plt.xlabel("Row")
    plt.ylabel(sample_cols[0])
    plt.tight_layout()
    plt.savefig(os.path.join(CHART_FOLDER, "lineplot.png"))
    plt.close()

    # Bar chart (mean of numeric cols)
    plt.figure()
    means = df[sample_cols].mean()
    plt.bar(means.index, means.values)
    plt.title("Mean by Column")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(os.path.join(CHART_FOLDER, "bar_chart.png"))
    plt.close()

@app.route("/eda")
def eda():
    # Use generated charts if available, else default placeholders
    chart_folder = CHART_FOLDER
    def chart_or_placeholder(name):
        pth = os.path.join(chart_folder, name)
        if os.path.exists(pth):
            return url_for("static", filename=f"charts/{name}")
        return url_for("static", filename=f"images/{name}")
    charts = {
        "histogram": chart_or_placeholder("histogram.png"),
        "boxplot": chart_or_placeholder("boxplot.png"),
        "scatterplot": chart_or_placeholder("scatterplot.png"),
        "heatmap": chart_or_placeholder("heatmap.png"),
        "pairplot": url_for("static", filename="images/pairplot.png"),
        "bar_chart": chart_or_placeholder("bar_chart.png"),
        "lineplot": chart_or_placeholder("lineplot.png"),
    }
    return render_template("eda.html", charts=charts)

@app.route("/result")
def result():
    # Placeholder recommendation logic demo
    message = None
    if STATE.get("csv_path"):
        message = "Model output: 124 customers prioritized for upsell. Top offer: 5G Unlimited + Intl Pack."
    return render_template("result.html", message=message)

@app.route("/contact")
def contact():
    return render_template("contact.html")

# Serve uploaded files if needed
@app.route("/uploads/<path:filename>")
def uploaded_file(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)

if __name__ == "__main__":
    # Run with:  flask --app app.py run --reload
    app.run(debug=True)
