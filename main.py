# =============================================
# Jimma Freshman Resource Hub Bot
# Creator: Dani
# =============================================

from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
import asyncio

# =============================================
# CONFIGURATION
# =============================================
TOKEN = "8210383932:AAH6do8oGCrwxWCGOvOCpBqGkzGTaBP02uA"  # <-- Replace this with your BotFather token
ADMIN_ID = 6736339513                # Your Telegram ID (Dani)
CHANNEL_LINK = "https://t.me/+S5PLBvioLzNmN2Q0"  # Replace with your private channel link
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
        "Here you’ll find:\n"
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
    user = message.from_user
    caption = (
        f"💵 *New Payment Proof Received*\n"
        f"👤 Name: {user.full_name}\n"
        f"🆔 User ID: `{user.id}`\n\n"
        f"Sent by: @{user.username if user.username else 'No username'}"
    )
    # Forward image to admin
    await message.forward_to(ADMIN_ID)
    await bot.send_message(ADMIN_ID, caption, parse_mode="Markdown")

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

    args = message.text.split(maxsplit=1)[1] if len(message.text.split()) > 1 else None
    if not args:
        await message.reply("⚠️ Usage: /approve <user_id>")
        return

    try:
        user_id = int(args)
        await bot.send_message(
            user_id,
            f"🎉 Your payment has been verified!\n\n"
            f"Here’s your exclusive access link:\n👉 {CHANNEL_LINK}\n\n"
            "Welcome to the *Jimma Freshman Resource Hub!* 📚"
        )
        await message.reply(f"✅ Access granted to user {user_id}")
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