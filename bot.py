import random
import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

TOKEN = "8732826601:AAGGCR77aiVD0MktugJ0S8mBrxc9QJkd9ZE"

# --- загрузка только Нового Завета ---
def load_verses():
    verses = []

    NT_BOOKS = [
        "Матфея","Марка","Луки","Иоанна","Деяния",
        "Римлянам","1 Коринфянам","2 Коринфянам",
        "Галатам","Ефесянам","Филиппийцам","Колоссянам",
        "1 Фессалоникийцам","2 Фессалоникийцам",
        "1 Тимофею","2 Тимофею","Титу","Филимону",
        "Евреям","Иакова","1 Петра","2 Петра",
        "1 Иоанна","2 Иоанна","3 Иоанна","Иуды",
        "Откровение"
    ]

    with open("verses.txt", "r", encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split("|")
            if len(parts) == 2:
                reference = parts[0]

                if any(reference.startswith(book) for book in NT_BOOKS):
                    verses.append({
                        "reference": reference,
                        "text": parts[1]
                    })

    return verses


VERSES = load_verses()

bot = Bot(token=TOKEN)
dp = Dispatcher()

user_state = {}

main_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="✍️ Продолжи стих")],
        [KeyboardButton(text="📍 Выбери место")]
    ],
    resize_keyboard=True
)


@dp.message()
async def handler(message: types.Message):
    user_id = message.from_user.id

    # старт
    if message.text == "/start":
        await message.answer("Выбери режим:", reply_markup=main_keyboard)
        return

    # режим 1
    if message.text == "✍️ Продолжи стих":
        verse = random.choice(VERSES)

        user_state[user_id] = {
            "mode": "write",
            "answer": verse["text"]
        }

        await message.answer(f"{verse['reference']}\n\n{verse['text'][:25]}...")
        return

    # режим 2
    if message.text == "📍 Выбери место":
        verse = random.choice(VERSES)

        wrong = random.sample([v for v in VERSES if v != verse], 3)
        options = wrong + [verse]
        random.shuffle(options)

        kb = ReplyKeyboardMarkup(keyboard=[], resize_keyboard=True)

        for v in options:
            kb.keyboard.append([KeyboardButton(text=v["reference"])])

        user_state[user_id] = {
            "mode": "quiz",
            "answer": verse["reference"]
        }

        await message.answer(f"Где написано:\n\n{verse['text']}", reply_markup=kb)
        return

    # проверка
    state = user_state.get(user_id)
    if not state:
        return

    if state["mode"] == "write":
        if message.text.lower() in state["answer"].lower():
            await message.answer("✅ Правильно!", reply_markup=main_keyboard)
        else:
            await message.answer(
                f"❌ Неверно\n\nПравильный ответ:\n{state['answer']}",
                reply_markup=main_keyboard
            )

    elif state["mode"] == "quiz":
        if message.text == state["answer"]:
            await message.answer("✅ Верно!", reply_markup=main_keyboard)
        else:
            await message.answer(
                f"❌ Неверно\nПравильно: {state['answer']}",
                reply_markup=main_keyboard
            )


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
