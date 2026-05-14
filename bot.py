import telebot
import subprocess
import os

BOT_TOKEN = ("...")
bot = telebot.TeleBot(BOT_TOKEN)

@bot.message_handler(commands=['start', 'help'])
def handle_start(message):
    bot.send_message(message.chat.id, "Привет! Отправь мне TON-адрес, и я пришлю CSV с транзакциями.")

@bot.message_handler(func=lambda m: len(m.text) > 20 and m.text.startswith("UQ"))
def handle_ton_address(message):
    address = message.text.strip()
    bot.send_message(message.chat.id, f"Обрабатываю адрес:\n`{address}`", parse_mode="Markdown")

    try:
        result = subprocess.run(
            ['python', 'main.py', address],
            capture_output=True,
            text=True
        )

        if result.returncode != 0:
            bot.send_message(message.chat.id, f"Ошибка:\n{result.stderr}")
            return

        csv_filename = f"{address}_tx.csv"
        if os.path.exists(csv_filename):
            with open(csv_filename, "rb") as f:
                bot.send_document(message.chat.id, f, caption="Вот ваш CSV файл с транзакциями.")
            os.remove(csv_filename)
        else:
            bot.send_message(message.chat.id, "Файл не найден. Что-то пошло не так.")
    except Exception as e:
        bot.send_message(message.chat.id, f"Произошла ошибка:\n{e}")

bot.polling()
