import json
import os
from datetime import time
from zoneinfo import ZoneInfo

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

TOKEN = "8956302021:AAFiros5hHj9omEJA2_ZX3Qgpa9WnU7F878"
TZ = ZoneInfo("Asia/Tashkent")
FILE = "tasks.json"
BOSHLASH = 6
TUGASH = 21


def yukla():
    if os.path.exists(FILE):
        with open(FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def saqla(data):
    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def royxat_matni(tasks):
    if not tasks:
        return "Hozircha ishlar yo'q."
    satrlar = []
    for i, t in enumerate(tasks, 1):
        belgi = "✅" if t["done"] else "⬜"
        vaqt = f"{t['time']} " if t.get("time") else ""
        satrlar.append(f"{i}. {belgi} {vaqt}{t['text']}")
    return "\n".join(satrlar)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = str(update.effective_chat.id)
    data = yukla()
    data.setdefault(chat_id, [])
    saqla(data)
    await update.message.reply_text(
        "Salom! Men sizning kunlik yordamchingizman.\n\n"
        "/add 09:00 Ish matni - ish qo'shish (vaqt ixtiyoriy)\n"
        "/list - bugungi ishlar\n"
        "/done 2 - 2-ishni bajarildi deb belgilash\n"
        "/del 2 - 2-ishni o'chirish\n"
        "/clear - hamma ishlarni tozalash\n\n"
        "Har soatda 6:00 dan 21:00 gacha eslatib turaman."
    )


async def add(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Masalan: /add 09:00 Stomatologga borish")
        return
    chat_id = str(update.effective_chat.id)
    vaqt = None
    args = list(context.args)
    if ":" in args[0] and len(args[0]) <= 5:
        vaqt = args.pop(0)
    matn = " ".join(args).strip()
    if not matn:
        await update.message.reply_text("Ish matnini ham yozing.")
        return
    data = yukla()
    data.setdefault(chat_id, []).append({"text": matn, "time": vaqt, "done": False})
    saqla(data)
    await update.message.reply_text("Qo'shildi ✅")


async def royxat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = str(update.effective_chat.id)
    tasks = yukla().get(chat_id, [])
    await update.message.reply_text(royxat_matni(tasks))


async def done(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = str(update.effective_chat.id)
    data = yukla()
    tasks = data.get(chat_id, [])
    try:
        n = int(context.args[0]) - 1
        tasks[n]["done"] = True
        saqla(data)
        await update.message.reply_text("Barakalla! Bajarildi 🎉")
    except (IndexError, ValueError):
        await update.message.reply_text("Masalan: /done 2")


async def delete(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = str(update.effective_chat.id)
    data = yukla()
    tasks = data.get(chat_id, [])
    try:
        n = int(context.args[0]) - 1
        tasks.pop(n)
        saqla(data)
        await update.message.reply_text("O'chirildi.")
    except (IndexError, ValueError):
        await update.message.reply_text("Masalan: /del 2")


async def clear(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = str(update.effective_chat.id)
    data = yukla()
    data[chat_id] = []
    saqla(data)
    await update.message.reply_text("Hamma ishlar tozalandi.")


async def soatlik(context: ContextTypes.DEFAULT_TYPE):
    data = yukla()
    for chat_id, tasks in data.items():
        qolgan = [t for t in tasks if not t["done"]]
        if not qolgan:
            continue
        matn = "⏰ Eslatma! Qolgan ishlar:\n" + royxat_matni(qolgan)
        await context.bot.send_message(chat_id=int(chat_id), text=matn)


async def ertalabki(context: ContextTypes.DEFAULT_TYPE):
    data = yukla()
    for chat_id, tasks in data.items():
        matn = "🌅 Xayrli tong! Bugungi rejangiz:\n" + royxat_matni(tasks)
        await context.bot.send_message(chat_id=int(chat_id), text=matn)


def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("add", add))
    app.add_handler(CommandHandler("list", royxat))
    app.add_handler(CommandHandler("done", done))
    app.add_handler(CommandHandler("del", delete))
    app.add_handler(CommandHandler("clear", clear))

    app.job_queue.run_daily(ertalabki, time=time(BOSHLASH, 0, tzinfo=TZ))
    for soat in range(BOSHLASH + 1, TUGASH + 1):
        app.job_queue.run_daily(soatlik, time=time(soat, 0, tzinfo=TZ))

    app.run_polling()


if __name__ == "__main__":
    main()
