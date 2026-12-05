import asyncio
import random
import os
from threading import Thread
from flask import Flask
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery

# --- ВЕБ-СЕРВЕР ДЛЯ RENDER (чтобы Render не выключал бота) ---
app = Flask(__name__)

@app.route('/')
def home():
    return "Bot is running!"

def run_flask():
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 8080)))

# --- КОД БОТА ---
BOT_TOKEN = os.environ.get("BOT_TOKEN", "9216858472:AAGiH2YI0ZaMpyxPBP7RR9QfaxvVo7WNqFs")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
users_db = {}

BRAINROTS = {
    "Капибара": {"damage": 10, "rarity": "Обычный"},
    "Скибиди Туалет": {"damage": 25, "rarity": "Редкий"},
    "Тралалеро Тралала": {"damage": 40, "rarity": "Эпический"},
    "Амонг Ас": {"damage": 15, "rarity": "Обычный"},
    "Титан Спикер": {"damage": 80, "rarity": "Легендарный"}
}

def get_user(user_id):
    if user_id not in users_db:
        users_db[user_id] = {"coins": 0, "inventory": []}
    return users_db[user_id]

def main_menu():
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎮 Заработать монеты", callback_data="play")],
        [InlineKeyboardButton(text="🛒 Магазин кейсов", callback_data="shop")],
        [InlineKeyboardButton(text="🎒 Инвентарь", callback_data="inventory")],
        [InlineKeyboardButton(text="🥊 Бокс-арена", callback_data="box")],
        [InlineKeyboardButton(text="💰 Мой баланс", callback_data="balance")]
    ])
    return keyboard

@dp.message(Command("start"))
async def start_cmd(message: types.Message):
    get_user(message.from_user.id)
    await message.answer("👋 Добро пожаловать в Brainrot Бокс!\n\nЗдесь ты можешь зарабатывать монеты, красть брейнротов и драться на арене.", reply_markup=main_menu())

@dp.callback_query(F.data == "menu")
async def back_to_menu(callback: CallbackQuery):
    await callback.message.edit_text("Главное меню:", reply_markup=main_menu())
    await callback.answer()

@dp.callback_query(F.data == "balance")
async def balance(callback: CallbackQuery):
    user = get_user(callback.from_user.id)
    text = f"💰 **Твой профиль**\n\nМонеты: **{user['coins']}**\nБрейнроты в инвентаре: **{len(user['inventory'])}** шт."
    await callback.message.edit_text(text, reply_markup=main_menu(), parse_mode="Markdown")
    await callback.answer()

@dp.callback_query(F.data == "shop")
async def shop_menu(callback: CallbackQuery):
    user = get_user(callback.from_user.id)
    text = f"🛒 **Магазин кейсов**\n\n💰 Твой баланс: {user['coins']} монет.\n\nКейс стоит 15 монет."
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📦 Открыть кейс (15 монет)", callback_data="buy_case")],
        [InlineKeyboardButton(text="⬅️ Назад", callback_data="menu")]
    ])
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="Markdown")
    await callback.answer()

@dp.callback_query(F.data == "buy_case")
async def buy_case(callback: CallbackQuery):
    user = get_user(callback.from_user.id)
    if user["coins"] >= 15:
        user["coins"] -= 15
        chance = random.random()
        if chance < 0.50:
            drop = "Капибара"
        elif chance < 0.75:
            drop = "Амонг Ас"
        elif chance < 0.90:
            drop = "Скибиди Туалет"
        elif chance < 0.98:
            drop = "Тралалеро Тралала"
        else:
            drop = "Титан Спикер"

        user["inventory"].append(drop)
        text = f"🎁 Ты открыл кейс!\n\nТебе выпал: **{drop}** ({BRAINROTS[drop]['rarity']})\n\n💰 Остаток монет: {user['coins']}"
    else:
        text = f"❌ Недостаточно монет!\n\nУ тебя {user['coins']} монет, а нужно 15.\nИди зарабатывай!"
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🛒 Ещё кейс", callback_data="shop")],
        [InlineKeyboardButton(text="⬅️ В меню", callback_data="menu")]
    ])
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="Markdown")
    await callback.answer()

@dp.callback_query(F.data == "inventory")
async def inventory(callback: CallbackQuery):
    user = get_user(callback.from_user.id)
    if not user["inventory"]:
        text = "🎒 Твой инвентарь пуст. Купи кейс в магазине или укради брейнрота!"
    else:
        items = {}
        for item in user["inventory"]:
            items[item] = items.get(item, 0) + 1
        
        text = "🎒 **Твой инвентарь:**\n\n"
        for item, count in items.items():
            text += f"• {item} x{count} (Урон: {BRAINROTS[item]['damage']})\n"
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🥷 Украсть брейнрота", callback_data="steal")],
        [InlineKeyboardButton(text="⬅️ Назад", callback_data="menu")]
    ])
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="Markdown")
    await callback.answer()

@dp.callback_query(F.data == "steal")
async def steal(callback: CallbackQuery):
    user = get_user(callback.from_user.id)
    if random.random() < 0.6:
        stolen = random.choice(list(BRAINROTS.keys()))
        user["inventory"].append(stolen)
        text = f"🥷 **Успешная кража!**\n\nТы стащил брейнрота: **{stolen}** ({BRAINROTS[stolen]['rarity']})"
    else:
        text = f"🚨 **Тебя поймали!**\n\nКража провалилась. Ты потерял 5 монет в качестве штрафа."
        user["coins"] = max(0, user["coins"] - 5) 
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎒 В инвентарь", callback_data="inventory")],
        [InlineKeyboardButton(text="⬅️ В меню", callback_data="menu")]
    ])
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="Markdown")
    await callback.answer()

@dp.callback_query(F.data == "box")
async def box_menu(callback: CallbackQuery):
    user = get_user(callback.from_user.id)
    if not user["inventory"]:
        await callback.message.edit_text("🥊 Для бокса нужен хотя бы один брейнрот в инвентаре!", reply_markup=main_menu())
        await callback.answer()
        return

    text = "🥊 **Бокс-арена**\n\nВыбери бойца из своего инвентаря. Победа принесет 20 монет!\n\nТвои бойцы:"
    buttons = []
    unique_items = list(set(user["inventory"]))
    for item in unique_items:
        buttons.append([InlineKeyboardButton(text=f"{item} (Урон: {BRAINROTS[item]['damage']})", callback_data=f"fight_{item}")])
    
    buttons.append([InlineKeyboardButton(text="⬅️ Назад", callback_data="menu")])
    keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)
    
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="Markdown")
    await callback.answer()

@dp.callback_query(F.data.startswith("fight_"))
async def fight(callback: CallbackQuery):
    user = get_user(callback.from_user.id)
    my_brainrot = callback.data.split("_", 1)[1]
    enemy = random.choice(list(BRAINROTS.keys()))
    
    my_dmg = BRAINROTS[my_brainrot]['damage']
    enemy_dmg = BRAINROTS[enemy]['damage']
    
    if my_dmg >= enemy_dmg:
        user["coins"] += 20
        text = f"🥊 **Бой!**\n\nТвой **{my_brainrot}** (Урон: {my_dmg}) сразился с **{enemy}** (Урон: {enemy_dmg}).\n\n🏆 **Ты победил!**\n💰 Ты заработал 20 монет."
    else:
        text = f"🥊 **Бой!**\n\nТвой **{my_brainrot}** (Урон: {my_dmg}) сразился с **{enemy}** (Урон: {enemy_dmg}).\n\n💀 **Ты проиграл!**\nТвой брейнрот получил травму, но остался в инвентаре."

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🥊 Драться снова", callback_data="box")],
        [InlineKeyboardButton(text="⬅️ В меню", callback_data="menu")]
    ])
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="Markdown")
    await callback.answer()

@dp.callback_query(F.data == "play")
async def play_game(callback: CallbackQuery):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="1", callback_data="guess_1"),
         InlineKeyboardButton(text="2", callback_data="guess_2"),
         InlineKeyboardButton(text="3", callback_data="guess_3")],
        [InlineKeyboardButton(text="4", callback_data="guess_4"),
         InlineKeyboardButton(text="5", callback_data="guess_5")],
        [InlineKeyboardButton(text="⬅️ Назад в меню", callback_data="menu")]
    ])
    await callback.message.edit_text("🎮 **Угадай число!**\n\nЯ загадал от 1 до 5. Угадаешь — получишь 5 монет на кейс!", reply_markup=keyboard, parse_mode="Markdown")
    await callback.answer()

@dp.callback_query(F.data.startswith("guess_"))
async def check_guess(callback: CallbackQuery):
    user = get_user(callback.from_user.id)
    user_guess = int(callback.data.split("_")[1])
    secret_number = random.randint(1, 5)
    
    if user_guess == secret_number:
        user["coins"] += 5
        text = f"🎉 **Победа!** Я загадал {secret_number}.\n\n💰 Ты получил **5 монет**!\nТвой баланс: {user['coins']} монет."
    else:
        text = f"❌ **Мимо!** Ты нажал {user_guess}, а я загадал {secret_number}.\n\n💰 Твой баланс: {user['coins']} монет."
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔄 Играть снова", callback_data="play")],
        [InlineKeyboardButton(text="⬅️ В меню", callback_data="menu")]
    ])
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="Markdown")
    await callback.answer()

async def main():
    print("Бокс-симулятор запущен!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    # Запускаем веб-сервер в фоне (для Render)
    t = Thread(target=run_flask)
    t.start()
    
    # Запускаем бота
    asyncio.run(main())
