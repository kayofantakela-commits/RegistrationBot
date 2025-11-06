# =============================================
# Jimma Freshman Resource Hub Bot
# Creator: Dani
# =============================================

from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
import asyncio
import os

# =============================================
# CONFIGURATION
# =============================================
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
if not TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN environment variable is required")

ADMIN_ID = 6736339513
CHANNEL_LINK = "https://t.me/+S5PLBvioLzNmN2Q0"
PRICE = 100
PAYMENT_METHOD = "Telebirr"
PAYMENT_DETAILS = "Telebirr Name: Daniel T.\nPhone: 0929158872"

# =============================================
# SETUP
# =============================================
bot = Bot(token=TOKEN)
dp = Dispatcher()

# =============================================
# START COMMAND
# =============================================
@dp.message(Command("start"))
async def send_welcome(message: types.Message):
    text = (
        "👋 ሰላም *{name}!* \n\n"
        "Welcome to *Jimma Freshman Resource Hub!* 🎓\n\n"
        "Here you'll find:\n"
        "📘 Lecture Notes\n"
        "🧾 Past Exams\n"
        "📚 Reference Books\n"
        "🧮 Grade Calculator\n\n"
        f"💰 Access fee: *{PRICE} birr*\n"
        f"💳 Payment Method: *{PAYMENT_METHOD}*\n\n"
        f"➡️ Pay using the following details:\n{PAYMENT_DETAILS}\n\n"
        "📸 After payment, send a *screenshot of your Telebirr payment* here."
    ).format(name=message.from_user.first_name)
    await message.answer(text, parse_mode="Markdown")

# =============================================
# PAYMENT PROOF HANDLER
# =============================================
@dp.message(F.photo)
async def handle_payment_proof(message: types.Message):
    if not message.from_user:
        return
    
    user = message.from_user
    username_text = f"@{user.username}" if user.username else "No username"
    
    caption = (
        f"💵 <b>New Payment Proof Received</b>\n"
        f"👤 Name: {user.full_name}\n"
        f"🆔 User ID: <code>{user.id}</code>\n\n"
        f"Sent by: {username_text}"
    )
    
    # Forward the photo to admin
    await message.forward(chat_id=ADMIN_ID)
    # Send caption separately
    await bot.send_message(ADMIN_ID, caption, parse_mode="HTML")

    await message.reply(
        "✅ Your payment screenshot has been sent for verification.\n"
        "Please wait while the admin confirms your payment."
    )

# =============================================
# ADMIN APPROVAL COMMAND
# =============================================
@dp.message(Command("approve"))
async def approve_user(message: types.Message):
    if message.from_user.id != ADMIN_ID:
        return

    parts = message.text.split()
    if len(parts) < 2:
        await message.reply("⚠️ Usage: /approve <user_id>")
        return

    try:
        user_id = int(parts[1])
        await bot.send_message(
            user_id,
            f"🎉 Your payment has been verified!\n\n"
            f"Here's your exclusive access link:\n👉 {CHANNEL_LINK}\n\n"
            "Welcome to the *Jimma Freshman Resource Hub!* 📚",
            parse_mode="Markdown"
        )
        await message.reply(f"✅ Access granted to user {user_id}")
    except ValueError:
        await message.reply("❌ Error: Invalid user ID. Please provide a numeric ID.")
    except Exception as e:
        await message.reply(f"❌ Error: {e}")

# =============================================
# RUN THE BOT
# =============================================
async def main():
    print("🤖 Bot is running...")
    await dp.start_polling(bot, skip_updates=True)

if __name__ == "__main__":
    asyncio.run(main())
