# -- coding: utf-8 --
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
import mysql.connector

# Telegram bot tokenini buraya koy
TOKEN = "8157568207:AAFkVgDxHiWPDPae2sUBky19VFxHV7hDUcU"

# Veritabanına bağlan
def db_connect():
    return mysql.connector.connect(
        host="localhost",      # Bulut ortamına taşınırsa IP/host değiştir
        user="root",           # XAMPP default kullanıcı
        password="",           # XAMPP default şifre yoksa boş bırak
        database="oyun_db"
    )

# /start komutu
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Selamın Aleykum Sorun Yaşarsan Adminle İletişime Geç Sadece Whatsapp +1 215 201 4229 Ada/Parsel sorgusu için /sorgu komutunu kullan.\n"
        "Örnek: /sorgu Tekirdağ Çorlu 17 28"
    )

# /sorgu komutu: şehir + ilçe + ada + parsel
async def sorgu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    args = context.args
    if len(args) < 4:
        await update.message.reply_text(
            "Kullanım: /sorgu <şehir> <ilçe> <ada> <parsel>\n"
            "Örnek: /sorgu Tekirdağ Çorlu 17 28"
        )
        return

    sehir, ilce, ada, parsel = args

    try:
        conn = db_connect()
        cursor = conn.cursor()
        # Sadece seçtiğin alanları alıyoruz: Name, Surname, BabaAdi, Identify, EdinmeSebebi
        cursor.execute(
            "SELECT Name, Surname, BabaAdi, Identify, EdinmeSebebi "
            "FROM venom_tapu "
            "WHERE İlBilgisi=%s AND İlceBilgisi=%s AND AdaBilgisi=%s AND ParselBilgisi=%s",
            (sehir, ilce, ada, parsel)
        )
        result = cursor.fetchall()
        conn.close()

        if result:
            mesaj = ""
            for row in result:
                # row => (Name, Surname, BabaAdi, Identify, EdinmeSebebi)
                name = row[0] if row[0] is not None else ""
                surname = row[1] if row[1] is not None else ""
                baba = row[2] if row[2] is not None else ""
                tc = row[3] if row[3] is not None else ""
                edinme = row[4] if row[4] is not None else ""
                mesaj += f"{name} {surname} | Baba: {baba} | TC: {tc} | Edinme Sebebi: {edinme}\n"
        else:
            mesaj = "Tapu bulunamadı. Yanlış Yazmış Olabilir Misin?"
        await update.message.reply_text(mesaj)

    except mysql.connector.Error as e:
        await update.message.reply_text(f"Veritabanı hatası: {e}")

# Botu başlat
if __name__ == "__main__":
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("sorgu", sorgu))
    app.run_polling()