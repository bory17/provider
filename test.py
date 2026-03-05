from flask import Flask, render_template, request
import pandas as pd
import os

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = "uploads"

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/upload", methods=["POST"])
def upload():
    file = request.files["file"]

    if file:
        filepath = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
        file.save(filepath)

        # Baca CSV
        df = pd.read_csv(filepath)

        # Bersihkan nama kolom
        df.columns = df.columns.str.strip().str.lower()

        # Rename supaya aman
        df = df.rename(columns={
            "kota/kabupaten": "kab_kota",
            "data suplier": "data_suplier"
        })

        # Hilangkan NaN
        df = df.fillna("")

        # Bersihkan isi
        for col in ["data_suplier","kab_kota","kelurahan","provider","strata"]:
            df[col] = df[col].astype(str).str.strip()

        # Statistik
        total_responden = len(df)
        total_kab = df["kab_kota"].nunique()
        total_kel = df["kelurahan"].nunique()
        top_provider = df["provider"].value_counts().idxmax()

        # List dropdown awal (hanya suplier)
        suplier_list = sorted(df["data_suplier"].unique().tolist())

        return render_template(
            "dashboard.html",
            data=df.to_dict(orient="records"),
            suplier_list=suplier_list,
            total_responden=total_responden,
            total_kab=total_kab,
            total_kel=total_kel,
            top_provider=top_provider
        )

if __name__ == "__main__":
    app.run(debug=True)