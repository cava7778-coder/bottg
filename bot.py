import json
import os
from datetime import date
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

# Файл для сохранения графика
DATA_FILE = "schedule.json"

# Загружаем график из файла (если есть)
def load_schedule():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    else:
        return {
            "доставка": "",
            "открытие": "",
            "перемещение": "",
            "дата": str(date.today())
        }

# Сохраняем график в файл
def save_schedule(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# Команды
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "✅ Бот для графика дежурств запущен!\n\n"
        "Команды (на английском):\n"
        "/delivery [Имя] — назначить на доставку\n"
        "/opening [Имя] — назначить на открытие магазина\n"
        "/moving [Имя] — назначить на перемещение\n"
        "/schedule — показать текущий график"
    )

async def assign(update: Update, context: ContextTypes.DEFAULT_TYPE, task: str):
    if not context.args:
        await update.message.reply_text(f"❌ Укажи имя! Пример: /{task} Иван")
        return
    name = " ".join(context.args)
    schedule = load_schedule()
    # Сохраняем в русскоязычных ключах, но команды — на английском
    if task == "delivery":
        schedule["доставка"] = name
    elif task == "opening":
        schedule["открытие"] = name
    elif task == "moving":
        schedule["перемещение"] = name
    schedule["дата"] = str(date.today())
    save_schedule(schedule)
    await update.message.reply_text(f"✅ {task.capitalize()}: {name}")

async def delivery(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await assign(update, context, "delivery")

async def opening(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await assign(update, context, "opening")

async def moving(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await assign(update, context, "moving")

async def show_schedule(update: Update, context: ContextTypes.DEFAULT_TYPE):
    schedule = load_schedule()
    today = schedule["дата"]
    msg = f"📅 График на {today}:\n\n"
    msg += f"🚛 Доставка: {schedule['доставка'] or '—'}\n"
    msg += f"🏪 Открытие: {schedule['открытие'] or '—'}\n"
    msg += f"📦 Перемещение: {schedule['перемещение'] or '—'}"
    await update.message.reply_text(msg)

# Запуск
if __name__ == "__main__":
    TOKEN = "8136335916:AAGvQN6uwEjmv4rdn6LuLiLZwT36J2v26qM"  # ← ОБЯЗАТЕЛЬНО ЗАМЕНИ!
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("delivery", delivery))
    app.add_handler(CommandHandler("opening", opening))
    app.add_handler(CommandHandler("moving", moving))
    app.add_handler(CommandHandler("schedule", show_schedule))

    print("✅ Бот запущен!")
    app.run_polling()
