# =============================================
# Jimma Freshman Resource Hub Bot
# Creator: Dani
# =============================================

from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
import asyncio
import os
from keep_alive import keep_alive
# =============================================
# CONFIGURATION
# =============================================
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
if not TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN environment variable is required")

ADMIN_ID = 6736339513
CHANNEL_LINK = "https://t.me/+S5PLBvioLzNmN2Q0"
PRICE = 100

# PAYMENT METHODS CONFIGURATION
PAYMENT_METHODS = {
    "cbe": {
        "bank": "CBE (Commercial Bank of Ethiopia)",
        "name": "Daniel Takela",
        "account": "1000478987459"
    },
    "awash": {
        "bank": "Awash Bank", 
        "name": "Daniel Takela",
        "account": "013201440271"
    }
}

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
    payment_options = "\n".join([
        f"🏦 {method['bank']}\n"
        f"   👤 Name: {method['name']}\n"
        f"   📊 Account: {method['account']}\n"
        for method in PAYMENT_METHODS.values()
    ])
    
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
        f"💰 Access fee: *{PRICE} birr*\n\n"
        "💳 *Payment Methods:*\n\n"
        f"{payment_options}\n\n"
        "💡 *Tip:* Use /payment to easily copy bank details\n\n"
        "📸 After payment, send a *screenshot of your bank receipt* here."
    ).format(name=message.from_user.first_name)
    await message.answer(text, parse_mode="Markdown")

# =============================================
# PAYMENT METHODS COMMAND
# =============================================
@dp.message(Command("payment"))
async def show_payment_methods(message: types.Message):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🏦 CBE Bank", callback_data="bank_cbe")],
        [InlineKeyboardButton(text="🏦 Awash Bank", callback_data="bank_awash")]
    ])
    
    await message.answer(
        "💳 *Choose Your Preferred Bank:*\n\n"
        f"💰 Amount: *{PRICE} birr*",
        reply_markup=keyboard,
        parse_mode="Markdown"
    )

# =============================================
# BANK SELECTION HANDLER
# =============================================
@dp.callback_query(F.data.startswith("bank_"))
async def send_bank_details(callback: types.CallbackQuery):
    bank_type = callback.data.split("_")[1]
    bank = PAYMENT_METHODS.get(bank_type)
    
    if not bank:
        await callback.answer("❌ Bank not found!", show_alert=True)
        return
    
    bank_details = (
        f"🏦 *{bank['bank']}*\n\n"
        f"👤 Account Name: *{bank['name']}*\n"
        f"📊 Account Number: *{bank['account']}*\n"
        f"💰 Amount: *{PRICE} birr*\n\n"
        "📸 After payment, please send the receipt screenshot here for verification."
    )
    
    await callback.message.answer(bank_details, parse_mode="Markdown")
    await callback.answer()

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
    keep_alive()
    print("🤖 Bot is running...")
    await dp.start_polling(bot, skip_updates=True)

if __name__ == "__main__":
    asyncio.run(main())
