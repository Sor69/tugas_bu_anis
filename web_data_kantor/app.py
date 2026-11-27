from flask import Flask, render_template, request, redirect, url_for, flash
import pymysql

app = Flask(__name__)
app.secret_key = "kunci-rahasia-ganti-untuk-pengembangan"

# ==================================
# KONFIGURASI DATABASE
# ==================================

def koneksi_database():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="",
        database="db_tes",
        cursorclass=pymysql.cursors.DictCursor
    )


# ==================================
# HALAMAN UTAMA
# ==================================

@app.route("/")
def index():
    keyword = request.args.get("keyword", "").strip()

    koneksi = koneksi_database()

    try:
        with koneksi.cursor() as cursor:

            if keyword:
                sql = """
                    SELECT * FROM karyawan
                    WHERE nama LIKE %s OR jabatan LIKE %s
                    ORDER BY id DESC
                """

                pola = f"%{keyword}%"
                cursor.execute(sql, (pola, pola))

            else:
                sql = "SELECT * FROM karyawan ORDER BY id DESC"
                cursor.execute(sql)

            data_karyawan = cursor.fetchall()

            cursor.execute("SELECT COUNT(*) AS total FROM karyawan")
            hasil = cursor.fetchone()
            total_karyawan = hasil["total"]

        return render_template(
            "index.html",
            karyawan=data_karyawan,
            total_karyawan=total_karyawan,
            keyword=keyword
        )

    finally:
        koneksi.close()


# ==================================
# TAMBAH DATA KARYAWAN
# ==================================

@app.route("/tambah", methods=["GET", "POST"])
def tambah():
    if request.method == "POST":

        nama = request.form.get("nama", "").strip()
        jabatan = request.form.get("jabatan", "").strip()
        gaji = request.form.get("gaji", "").strip()

        if not all([nama, jabatan, gaji]):
            flash("Semua kolom wajib harus diisi.", "error")
            return redirect(url_for("tambah"))

        koneksi = koneksi_database()

        try:
            with koneksi.cursor() as cursor:
                sql = """
                    INSERT INTO karyawan
                    (nama, jabatan, gaji)
                    VALUES (%s, %s, %s)
                """

                cursor.execute(sql, (nama, jabatan, gaji))

            koneksi.commit()

            flash("Data karyawan berhasil ditambahkan.", "success")
            return redirect(url_for("index"))

        finally:
            koneksi.close()

    return render_template("form.html", mode="tambah", karyawan=None)


# ==================================
# EDIT DATA KARYAWAN
# ==================================

@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):

    koneksi = koneksi_database()

    try:
        with koneksi.cursor() as cursor:
            cursor.execute("SELECT * FROM karyawan WHERE id = %s", (id,))
            data_karyawan = cursor.fetchone()

        if data_karyawan is None:
            flash("Data karyawan tidak ditemukan.", "error")
            return redirect(url_for("index"))

        if request.method == "POST":

            nama = request.form.get("nama", "").strip()
            jabatan = request.form.get("jabatan", "").strip()
            gaji = request.form.get("gaji", "").strip()

            if not all([nama, jabatan, gaji]):
                flash("Semua kolom wajib harus diisi.", "error")
                return redirect(url_for("edit", id=id))

            with koneksi.cursor() as cursor:
                sql = """
                    UPDATE karyawan
                    SET nama = %s,
                        jabatan = %s,
                        gaji = %s
                    WHERE id = %s
                """

                cursor.execute(sql, (nama, jabatan, gaji, id))

            koneksi.commit()

            flash("Data karyawan berhasil diperbarui.", "success")
            return redirect(url_for("index"))

        return render_template(
            "form.html",
            mode="edit",
            karyawan=data_karyawan
        )

    finally:
        koneksi.close()


# ==================================
# HAPUS DATA KARYAWAN
# ==================================

@app.route("/hapus/<int:id>", methods=["POST"])
def hapus(id):

    koneksi = koneksi_database()

    try:
        with koneksi.cursor() as cursor:
            cursor.execute("DELETE FROM karyawan WHERE id = %s", (id,))

            if cursor.rowcount > 0:
                flash("Data karyawan berhasil dihapus.", "success")
            else:
                flash("Data karyawan tidak ditemukan.", "error")

        koneksi.commit()

    finally:
        koneksi.close()

    return redirect(url_for("index"))


# ==================================
# MENJALANKAN APLIKASI
# ==================================

if __name__ == "__main__":
    app.run(debug=True)