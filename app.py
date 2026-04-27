from flask import Flask, render_template, request, send_file
import os, datetime
import numpy as np
from docx import Document

app = Flask(__name__)

COUNTER = "counter.txt"

def get_no():
    if not os.path.exists(COUNTER):
        open(COUNTER,"w").write("1")
    n = int(open(COUNTER).read())
    open(COUNTER,"w").write(str(n+1))
    return f"CAL-{str(n).zfill(3)}"

def hitung(data, standar, resolusi, u_std):
    mean = np.mean(data)
    deviasi = mean - standar
    koreksi = -deviasi

    s = np.std(data, ddof=1)
    n = len(data)

    UA = s / np.sqrt(n)
    Ures = resolusi / np.sqrt(12)
    Ustd = u_std / 2

    Uc = np.sqrt(UA**2 + Ures**2 + Ustd**2)
    U = 2 * Uc

    return mean, deviasi, koreksi, U

@app.route("/", methods=["GET","POST"])
def index():
    if request.method == "POST":
        resolusi = float(request.form["res"])
        u_std = float(request.form["u_std"])

        titik = [0,25,50,75,100]
        hasil = []

        for t in titik:
            data = list(map(float, request.form[f"d{t}"].split(",")))
            mean, deviasi, koreksi, U = hitung(data, t, resolusi, u_std)

            tol = 0.02
            status = "LULUS" if abs(deviasi) + U <= tol else "TIDAK LULUS"

            hasil.append([t, mean, deviasi, koreksi, U, status])

        nomor = get_no()

        doc = Document()
        doc.add_heading("SERTIFIKAT KALIBRASI", 0)
        doc.add_paragraph("Laboratorium: CAL GAN")
        doc.add_paragraph(f"Nomor: {nomor}")
        doc.add_paragraph(f"Tanggal: {datetime.date.today()}")

        table = doc.add_table(rows=1, cols=6)
        hdr = table.rows[0].cells
        headers = ["Titik","Mean","Deviasi","Koreksi","Uncertainty","Status"]
        for i in range(6):
            hdr[i].text = headers[i]

        for h in hasil:
            row = table.add_row().cells
            for i, val in enumerate(h):
                row[i].text = str(round(val,5)) if isinstance(val,float) else str(val)

        filename = f"{nomor}.docx"
        doc.save(filename)

        return send_file(filename, as_attachment=True)

    return render_template("index.html")

app.run(debug=True)
