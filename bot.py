import telebot
from telebot.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

# === Настройки ===
TOKEN = "8232815782:AAGrOvlfjJRouS2j5DHRooLy_JpFDNXAeB8"  # вставьте токен от BotFather
ADMIN_ID = 7681733574  # ваш Telegram ID
CHANNEL_USERNAME = "@tradeinvestcs2_bot"  # замените на свой канал (с @)

import telebot
from telebot.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

# === Настройки ===
TOKEN = "8232815782:AAGrOvlfjJRouS2j5DHRooLy_JpFDNXAeB8"  # вставьте токен от BotFather
ADMIN_ID = 7681733574               # ваш Telegram ID
CHANNEL_USERNAME = "@tradeinvestcs2"  # замените на свой канал

bot = telebot.TeleBot(TOKEN)
user_trade_links = {}  # словарь: id пользователя -> трейд-ссылка

# === Клавиатуры ===
def main_reply_keyboard():
    kb = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    kb.row(KeyboardButton("🎁 Получить скин"), KeyboardButton("⚙️ Как убрать задержку"))
    kb.row(KeyboardButton("🔍 Как найти трейд"), KeyboardButton("💬 Отзывы"))
    kb.row(KeyboardButton("💎 Как заработать поинты"), KeyboardButton("🎮 Обновить трейд-ссылку"))
    return kb

def points_inline_keyboard():
    kb = InlineKeyboardMarkup()
    kb.add(
        InlineKeyboardButton("✨ Как заработать поинты", callback_data="how_to_points"),
        InlineKeyboardButton("Главное меню", callback_data="main_menu")
    )
    return kb

def subscribe_keyboard():
    kb = InlineKeyboardMarkup()
    kb.add(
        InlineKeyboardButton("Перейти в канал", url=f"https://t.me/{CHANNEL_USERNAME[1:]}"),
        InlineKeyboardButton("Главное меню", callback_data="main_menu")
    )
    return kb

def main_menu_inline_keyboard():
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("Главное меню", callback_data="main_menu"))
    return kb

# === Главное меню с приветствием ===
def send_main_menu(chat_id):
    welcome_text = (
        "👋 Привет! Это официальный бот.\n\n"
        "Здесь вы можете получать скины, обновлять трейд-ссылку и узнавать полезную информацию.\n\n"
        f"📢 Наш Telegram-канал: {CHANNEL_USERNAME}\n\n"
        "Выбери действие из меню ниже 👇"
    )
    bot.send_message(chat_id, welcome_text, reply_markup=main_reply_keyboard())

# === Команда /start ===
@bot.message_handler(commands=["start"])
def cmd_start(message):
    send_main_menu(message.chat.id)

# === Получить скин с проверкой подписки ===
@bot.message_handler(func=lambda m: m.text == "🎁 Получить скин")
def send_skin(message):
    try:
        member = bot.get_chat_member(CHANNEL_USERNAME, message.chat.id)
        if member.status in ["member", "creator", "administrator"]:
            bot.send_message(
                message.chat.id,
                "💎 У вас 0 поинтов\nКак заработать поинты вы можете узнать ниже 👇",
                reply_markup=points_inline_keyboard()
            )
        else:
            bot.send_message(
                message.chat.id,
                "❗ Для начала подпишитесь на канал, чтобы забрать скин",
                reply_markup=subscribe_keyboard()
            )
    except Exception:
        bot.send_message(
            message.chat.id,
            "❗ Для начала подпишитесь на канал, чтобы забрать скин",
            reply_markup=subscribe_keyboard()
        )

# === Обновление трейд-ссылки ===
@bot.message_handler(func=lambda m: m.text == "🎮 Обновить трейд-ссылку")
def update_trade_link(message):
    msg = bot.send_message(message.chat.id, "🔗 Отправь свою новую трейд-ссылку Steam 👇")
    bot.register_next_step_handler(msg, save_trade_link)

def save_trade_link(message):
    if message.text in ["Главное меню", "🎁 Получить скин", "⚙️ Как убрать задержку",
                        "🔍 Как найти трейд", "💬 Отзывы", "💎 Как заработать поинты", "🎮 Обновить трейд-ссылку"]:
        send_main_menu(message.chat.id)
        return

    trade_link = message.text.strip()
    if not (trade_link.startswith("https://steamcommunity.com/tradeoffer/new/?partner=") and "&token=" in trade_link):
        msg = bot.send_message(
            message.chat.id,
            "❌ Это не похоже на трейд-ссылку Steam.\nПопробуй ещё раз и пришли правильную ссылку 👇",
            reply_markup=main_menu_inline_keyboard()
        )
        bot.register_next_step_handler(msg, save_trade_link)
        return

    user_trade_links[message.chat.id] = trade_link
    bot.send_message(
        message.chat.id,
        f"✅ Трейд-ссылка обновлена!\n\n🔗 {trade_link}",
        reply_markup=main_reply_keyboard()
    )

    try:
        username = message.from_user.username or "без ника"
        bot.send_message(
            ADMIN_ID,
            f"📩 Новая трейд-ссылка от @{username} (ID: {message.chat.id}):\n\n{trade_link}"
        )
        with open("trade_links.txt", "a", encoding="utf-8") as f:
            f.write(f"User: @{username} ({message.chat.id})\n{trade_link}\n\n")
    except Exception as e:
        print(f"⚠️ Не удалось отправить админу: {e}")

# === Inline кнопки ===
@bot.callback_query_handler(func=lambda call: True)
def callback_handler(call):
    if call.data == "how_to_points":
        bot.answer_callback_query(call.id)
        bot.send_message(
            call.message.chat.id,
            "✨ Как заработать поинты\n\n"
            "🎉 Поинты регулярно выдаются самым активным и вовлечённым участникам нашего сообщества.\n"
            "👍 Проявляйте активность в нашем паблике: ставьте лайки, приглашайте — и вы обязательно получите поинты!\n\n"
            "📩 Хотите узнать больше способов или есть идеи? Напишите в бота!",
            reply_markup=main_menu_inline_keyboard()
        )
    elif call.data == "main_menu":
        bot.answer_callback_query(call.id)
        send_main_menu(call.message.chat.id)
    elif call.data == "goto_msg":
        bot.answer_callback_query(call.id)
        bot.send_message(
            call.message.chat.id,
            "Здесь можно отправить ссылку или детали по обмену.",
            reply_markup=main_reply_keyboard()
        )
    elif call.data == "get_skin":
        bot.answer_callback_query(call.id)
        bot.send_message(
            call.message.chat.id,
            "💡 Чтобы получить скин, нажмите «🎮 Обновить трейд-ссылку» ниже 👇",
            reply_markup=main_reply_keyboard()
        )
    else:
        bot.answer_callback_query(call.id, "Неизвестная команда.")

# === Reply-кнопка «Как заработать поинты» ===
@bot.message_handler(func=lambda m: m.text == "💎 Как заработать поинты")
def earn_points_message(message):
    bot.send_message(
        message.chat.id,
        "✨ Как заработать поинты\n\n"
        "🎉 Поинты регулярно выдаются самым активным и вовлечённым участникам нашего сообщества.\n"
        "👍 Проявляйте активность в нашем паблике: ставьте лайки, приглашайте — и вы обязательно получите поинты!\n\n"
        "📩 Хотите узнать больше способов или есть идеи? Напишите в бота!",
        reply_markup=main_menu_inline_keyboard()
    )

# === Как убрать задержку ===
@bot.message_handler(func=lambda m: m.text == "⚙️ Как убрать задержку")
def remove_delay(message):
    bot.send_message(
        message.chat.id,
        "⏳ Почему возникает задержка обмена в Steam?\n\n"
        "Если у вас не привязан мобильный аутентификатор Steam Guard, все обмены будут задерживаться на 15 дней.\n\n"
        "🔓 Чтобы убрать задержку:\n"
        "1. Установите приложение Steam на телефон.\n"
        "2. Включите Steam Guard.\n"
        "3. Через 7 дней обмены станут моментальными!",
        reply_markup=main_menu_inline_keyboard()
    )

# === Как найти трейд ===
@bot.message_handler(func=lambda m: m.text == "🔍 Как найти трейд")
def how_to_find_trade(message):
    bot.send_message(
        message.chat.id,
        "📦 Как найти трейд-ссылку в Steam:\n\n"
        "1. Перейди в Steam → Инвентарь\n"
        "2. Нажми «... Дополнительно» → «Предложения обмена»\n"
        "3. Затем → Кто может отправлять мне предложения обмена?\n"
        "4. Внизу будет твоя трейд-ссылка — скопируй и отправь боту",
        reply_markup=main_menu_inline_keyboard()
    )

# === Отзывы ===
@bot.message_handler(func=lambda m: m.text == "💬 Отзывы")
def reviews(message):
    bot.send_message(
        message.chat.id,
        "💬 Здесь вы можете оставить свой отзыв или предложение по работе бота.",
        reply_markup=main_menu_inline_keyboard()
    )

# === Остальные сообщения ===
@bot.message_handler(func=lambda m: True)
def fallback(message):
    send_main_menu(message.chat.id)

# === Запуск бота ===
if __name__ == "__main__":
    print("✅ Бот запущен...")
    bot.polling(none_stop=True)
