from flask import Flask, render_template, request
import mysql.connector
from datetime import datetime

app = Flask(__name__)

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",   # sesuaikan
    database="parkir_rfid"
)

@app.route("/", methods=["GET", "POST"])
def index():
    cursor = db.cursor(dictionary=True)
    pesan = ""

    if request.method == "POST":
        id_card = request.form["id_card"]

        cursor.execute("SELECT * FROM kartu WHERE id_card=%s", (id_card,))
        kartu = cursor.fetchone()

        if kartu:
            cursor.execute(
                "SELECT * FROM transaksi WHERE id_card=%s AND waktu_keluar IS NULL",
                (id_card,)
            )
            transaksi = cursor.fetchone()

            if transaksi:
                biaya = 3000
                cursor.execute("""
                    UPDATE transaksi
                    SET waktu_keluar=%s, biaya=%s
                    WHERE id=%s
                """, (datetime.now(), biaya, transaksi["id"]))

                cursor.execute("""
                    UPDATE kartu SET saldo = saldo - %s WHERE id_card=%s
                """, (biaya, id_card))

                db.commit()
                pesan = "Keluar parkir berhasil"
            else:
                cursor.execute("""
                    INSERT INTO transaksi (id_card, waktu_masuk)
                    VALUES (%s, %s)
                """, (id_card, datetime.now()))
                db.commit()
                pesan = "Masuk parkir berhasil"
        else:
            pesan = "Kartu tidak terdaftar"

    cursor.execute("SELECT * FROM transaksi ORDER BY id DESC")
    data = cursor.fetchall()

    return render_template("index.html", pesan=pesan, data=data)

if __name__ == "__main__":
    app.run(debug=True)
