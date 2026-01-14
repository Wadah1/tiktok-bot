import telebot
import requests
import sqlite3
import os

# الإعدادات
API_TOKEN = '8248545315:AAGfwifJyQz5f2MREIIJcjvLo8l5kFZ2sSo'
bot = telebot.TeleBot(API_TOKEN)

# --- إعداد قاعدة البيانات ---
def init_db():
    conn = sqlite3.connect('users.db', check_same_thread=False)
    cursor = conn.cursor()
    cursor.execute('CREATE TABLE IF NOT EXISTS users (user_id INTEGER PRIMARY KEY)')
    conn.commit()
    conn.close()

def add_user(user_id):
    try:
        conn = sqlite3.connect('users.db', check_same_thread=False)
        cursor = conn.cursor()
        cursor.execute('INSERT OR IGNORE INTO users (user_id) VALUES (?)', (user_id,))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Error in DB: {e}")

init_db()

@bot.message_handler(commands=['start'])
def send_welcome(message):
    add_user(message.from_user.id)
    bot.reply_to(message, "أهلاً بك! أرسل رابط تيك توك وسأقوم بتحميله لك بدون علامة مائية 🚀")

@bot.message_handler(commands=['stats'])
def show_stats(message):
    conn = sqlite3.connect('users.db', check_same_thread=False)
    cursor = conn.cursor()
    cursor.execute('SELECT COUNT(*) FROM users')
    count = cursor.fetchone()[0]
    conn.close()
    bot.reply_to(message, f"📊 عدد مستخدمي البوت: {count}")

@bot.message_handler(func=lambda message: "tiktok.com" in message.text)
def handle_tiktok(message):
    add_user(message.from_user.id)
    url = message.text.strip()
    msg = bot.reply_to(message, "⏳ جاري المعالجة...")
    
    try:
        # استخدام API خارجي مستقر
        api_url = f"https://api.tiklydown.eu.org/api/download?url={url}"
        data = requests.get(api_url).json()
        
        if 'video' in data:
            video_url = data['video']['noWatermark']
            bot.send_video(message.chat.id, video_url, caption="✅ تم التحميل بواسطة بوتك")
            bot.delete_message(message.chat.id, msg.message_id)
        else:
            bot.edit_message_text("❌ لم أتمكن من جلب الفيديو، تأكد من أن الحساب ليس خاصاً.", message.chat.id, msg.message_id)
    except:
        bot.edit_message_text("❌ حدث خطأ في السيرفر البديل، حاول لاحقاً.", message.chat.id, msg.message_id)

bot.polling(none_stop=True)
