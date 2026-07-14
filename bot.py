import telebot
import random
import json
import os

TOKEN = "7761579938:AAEa8lgyh0TVKXiFMbHmMM7l0SlNvN8ZwJw"

bot = telebot.TeleBot(TOKEN)

SLOTS = ['🍒', '🍋', '🍊', '🍇', '💎', '7️⃣', '⭐', '🔔']

DATA_FILE = "balances.json"

# --- РАБОТА С БАЛАНСОМ ---
def load_balances():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def save_balances(balances):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(balances, f, ensure_ascii=False, indent=2)

def get_balance(user_id):
    balances = load_balances()
    user_id = str(user_id)
    if user_id not in balances:
        balances[user_id] = 1  # 1 монета при первом входе
        save_balances(balances)
    return balances[user_id]

def update_balance(user_id, amount):
    balances = load_balances()
    user_id = str(user_id)
    balances[user_id] = amount
    save_balances(balances)

# --- ПРОВЕРКА ВЫИГРЫША ---
def check_win(result):
    if result[0] == result[1] == result[2]:
        return 5, f"🎉 ДЖЕКПОТ! +5 монет! 🎉\n🧸 Ты выиграл мишку!"
    elif result[0] == result[1] or result[1] == result[2] or result[0] == result[2]:
        return 2, "🍀 Два совпадения! +2 монеты!"
    else:
        return 0, "❌ Проигрыш! Попробуй еще раз."

# --- КНОПКИ МАГАЗИНА ---
def shop_keyboard():
    markup = telebot.types.InlineKeyboardMarkup(row_width=2)
    btn1 = telebot.types.InlineKeyboardButton("⭐ 1 монета = 1⭐", callback_data="buy_1")
    btn2 = telebot.types.InlineKeyboardButton("⭐ 5 монет = 5⭐", callback_data="buy_5")
    btn3 = telebot.types.InlineKeyboardButton("⭐ 10 монет = 10⭐", callback_data="buy_10")
    btn4 = telebot.types.InlineKeyboardButton("⭐ 25 монет = 25⭐", callback_data="buy_25")
    btn5 = telebot.types.InlineKeyboardButton("⭐ 50 монет = 50⭐", callback_data="buy_50")
    btn6 = telebot.types.InlineKeyboardButton("⭐ 100 монет = 100⭐", callback_data="buy_100")
    markup.add(btn1, btn2, btn3, btn4, btn5, btn6)
    return markup

def main_keyboard():
    markup = telebot.types.InlineKeyboardMarkup(row_width=2)
    btn_shop = telebot.types.InlineKeyboardButton("🛒 Купить монеты", callback_data="shop")
    btn_balance = telebot.types.InlineKeyboardButton("💰 Баланс", callback_data="balance")
    markup.add(btn_shop, btn_balance)
    return markup

# --- КОМАНДЫ ---
@bot.message_handler(commands=['start'])
def start(message):
    user_id = message.chat.id
    balance = get_balance(user_id)
    
    bot.send_message(
        message.chat.id,
        f"🎰 Привет! Я слот-машина!\n\n"
        f"💰 Твой баланс: {balance} монет\n\n"
        "Напиши **лудка** чтобы крутить слоты!\n"
        "Стоимость одного прокрута: **1 монета**\n\n"
        "🎯 Выигрыши:\n"
        "• 3 одинаковых → +5 монет + мишка 🧸\n"
        "• 2 одинаковых → +2 монеты\n"
        "• Проигрыш → 0 монет\n\n"
        "⭐ Купить монеты можно за Telegram Stars!\n"
        "Нажми кнопку 🛒 Купить монеты",
        reply_markup=main_keyboard()
    )

@bot.message_handler(commands=['balance'])
def balance_command(message):
    user_id = message.chat.id
    balance = get_balance(user_id)
    bot.send_message(
        message.chat.id,
        f"💰 Твой баланс: {balance} монет",
        reply_markup=main_keyboard()
    )

@bot.message_handler(commands=['shop'])
def shop_command(message):
    bot.send_message(
        message.chat.id,
        "⭐ **Магазин монет** ⭐\n\n"
        "1 Star = 1 монета\n\n"
        "Выбери сколько монет купить:",
        reply_markup=shop_keyboard()
    )

# --- ОБРАБОТЧИК НАЖАТИЙ КНОПОК ---
@bot.callback_query_handler(func=lambda call: True)
def callback_handler(call):
    user_id = call.message.chat.id
    
    if call.data == "shop":
        bot.edit_message_text(
            "⭐ **Магазин монет** ⭐\n\n1 Star = 1 монета\n\nВыбери сколько монет купить:",
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            reply_markup=shop_keyboard()
        )
        bot.answer_callback_query(call.id)
        return
    
    if call.data == "balance":
        balance = get_balance(user_id)
        bot.answer_callback_query(call.id, text=f"💰 Баланс: {balance} монет", show_alert=True)
        return
    
    # ПОКУПКА МОНЕТ — ОТПРАВЛЯЕМ СЧЕТ НА ОПЛАТУ
    if call.data.startswith('buy_'):
        amount = int(call.data.split('_')[1])
        stars_cost = amount  # 1 Star = 1 монета
        
        # Отправляем официальный счет Telegram Stars
        # Важно: provider_token = "" для Stars, currency = "XTR" [citation:7]
        try:
            bot.send_invoice(
                chat_id=call.message.chat.id,
                title=f"⭐ {amount} монет",
                description=f"Покупка {amount} монет для игры в слоты. 1 Star = 1 монета.",
                invoice_payload=f"coins_{amount}_{user_id}",  # Для идентификации платежа
                provider_token="",  # Для Stars обязательно пустая строка [citation:7]
                currency="XTR",
                prices=[telebot.types.LabeledPrice(label=f"{amount} монет", amount=amount)],
                start_parameter="buy_coins"
            )
            bot.answer_callback_query(call.id)
        except Exception as e:
            bot.send_message(call.message.chat.id, f"❌ Ошибка при создании счета: {e}")
            bot.answer_callback_query(call.id)
        return

# --- ПОДТВЕРЖДЕНИЕ ПЛАТЕЖА ---
@bot.pre_checkout_query_handler(func=lambda query: True)
def pre_checkout_handler(pre_checkout_query):
    # Обязательно нужно подтвердить запрос перед оплатой
    bot.answer_pre_checkout_query(pre_checkout_query.id, ok=True)

@bot.message_handler(content_types=['successful_payment'])
def payment_success_handler(message):
    payment_info = message.successful_payment
    user_id = message.chat.id
    
    # Извлекаем количество монет из payload
    # payload в формате: "coins_5_123456789"
    try:
        payload_parts = payment_info.invoice_payload.split('_')
        if payload_parts[0] == "coins":
            amount = int(payload_parts[1])
            
            # Начисляем монеты
            current_balance = get_balance(user_id)
            new_balance = current_balance + amount
            update_balance(user_id, new_balance)
            
            bot.send_message(
                message.chat.id,
                f"✅ **Оплата прошла успешно!**\n\n"
                f"⭐ Списано: {amount} Stars\n"
                f"💰 Получено: {amount} монет\n"
                f"💰 Твой новый баланс: {new_balance} монет\n\n"
                "🎰 Теперь можно крутить слоты! Напиши **лудка**",
                reply_markup=main_keyboard()
            )
        else:
            bot.send_message(message.chat.id, "⚠️ Неизвестный тип платежа.")
    except Exception as e:
        bot.send_message(message.chat.id, f"❌ Ошибка обработки платежа: {e}")

# --- ИГРОВОЙ ЛОГИКА ---
@bot.message_handler(content_types=['text'])
def handle_text(message):
    if 'лудка' in message.text.lower():
        user_id = message.chat.id
        balance = get_balance(user_id)
        
        if balance <= 0:
            bot.send_message(
                message.chat.id,
                "❌ У тебя нет монет! Купи монеты за Stars в магазине!\n"
                "Нажми 🛒 Купить монеты",
                reply_markup=main_keyboard()
            )
            return
        
        balance -= 1
        update_balance(user_id, balance)
        
        result = [random.choice(SLOTS) for _ in range(3)]
        line = ' | '.join(result)
        
        win_amount, win_text = check_win(result)
        
        if win_amount > 0:
            balance += win_amount
            update_balance(user_id, balance)
        
        bot.send_message(
            message.chat.id,
            f"🎰 {line} 🎰\n\n"
            f"{win_text}\n\n"
            f"💰 Твой баланс: {balance} монет",
            reply_markup=main_keyboard()
        )
    else:
        bot.send_message(
            message.chat.id,
            "Напиши **лудка**, чтобы крутить слоты! 🎰\n"
            "Или нажми кнопку 🛒 Купить монеты",
            reply_markup=main_keyboard()
        )

@bot.message_handler(content_types=['sticker', 'photo'])
def handle_sticker(message):
    user_id = message.chat.id
    balance = get_balance(user_id)
    
    if balance <= 0:
        bot.reply_to(
            message,
            "❌ У тебя нет монет! Купи монеты за Stars в магазине!",
            reply_markup=main_keyboard()
        )
        return
    
    balance -= 1
    update_balance(user_id, balance)
    
    result = [random.choice(SLOTS) for _ in range(3)]
    line = ' | '.join(result)
    
    win_amount, win_text = check_win(result)
    
    if win_amount > 0:
        balance += win_amount
        update_balance(user_id, balance)
    
    bot.reply_to(
        message,
        f"🎰 {line} 🎰\n\n"
        f"{win_text}\n\n"
        f"💰 Твой баланс: {balance} монет",
        reply_markup=main_keyboard()
    )

if __name__ == "__main__":
    print("🎰 Бот запущен! Пишите 'лудка'...")
    bot.infinity_polling(timeout=60)
