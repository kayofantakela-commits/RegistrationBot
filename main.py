# =============================================
# Jimma Freshman Resource Hub Bot
# Creator: Dani
# =============================================

from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
import asyncio
import os
from keep_alive import keep_alive  # ADD THIS LINE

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
        "🚀 Top Students Aren't Lucky — They're Just Better Prepared!\n\n"
        "Let's be honest — here at Jimma University, most exams look very familiar. "
        "The questions change a little, but the ideas stay the same. "
        "So why struggle alone when others already have the exact past exams and instructor notes that the tests come from?\n\n"
        "After months of searching every group, every channel, and every hidden corner… "
        "We finally collected everything:\n\n"
        "📘 Lecture Notes of active instructors\n"
        "🧾 Collected And Arranged Past Exams of Jimma University\n"
        "📚 Recommended Reference Books\n"
        "👨‍💻 Experience from senior students\n"
        "🧮 Grade Calculator system\n"
        "🔏 And to access the resources, you need to pay a small fee.\n\n"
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
    
    # Create inline keyboard with approve button
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Approve User", callback_data=f"approve_{user.id}")]
    ])
    
    # Forward the photo to admin
    await message.forward(chat_id=ADMIN_ID)
    # Send caption with approve button
    await bot.send_message(ADMIN_ID, caption, parse_mode="HTML", reply_markup=keyboard)

    await message.reply(
        "✅ Your payment screenshot has been sent for verification.\n"
        "Please wait while the admin confirms your payment."
    )

# =============================================
# BUTTON CALLBACK HANDLER
# =============================================
@dp.callback_query(F.data.startswith("approve_"))
async def approve_button_callback(callback: types.CallbackQuery):
    if callback.from_user.id != ADMIN_ID:
        await callback.answer("⛔ You are not authorized!", show_alert=True)
        return
    
    # Extract user_id from callback data
    user_id = int(callback.data.split("_")[1])
    
    try:
        # Send approval message to user
        await bot.send_message(
            user_id,
            f"🎉 Your payment has been verified!\n\n"
            f"Congratulations! You are lucky to get this incredible package. "
            f"Share it with someone who is one step back from the success like you.\n\n"
            f"Here's your exclusive access link:\n👉 {CHANNEL_LINK}\n\n"
            "Welcome to the *Jimma Freshman Resource Hub!* 📚",
            parse_mode="Markdown"
        )
        
        # Update the button message to show it was approved
        await callback.message.edit_text(
            callback.message.text + "\n\n✅ <b>APPROVED</b>",
            parse_mode="HTML"
        )
        
        # Notify admin
        await callback.answer("✅ User approved successfully!", show_alert=True)
        
    except Exception as e:
        await callback.answer(f"❌ Error: {e}", show_alert=True)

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
            f"Congratulations! You are lucky to get this incredible package. "
            f"Share it with someone who is one step back from the success like you.\n\n"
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
    keep_alive()  # ADD THIS LINE - Starts the keep-alive server
    print("🤖 Bot is running...")
    await dp.start_polling(bot, skip_updates=True)

if __name__ == "__main__":
    asyncio.run(main())
