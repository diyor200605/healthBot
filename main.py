import asyncio
import os
from datetime import datetime
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import Message, ReplyKeyboardRemove, CallbackQuery
from openai import OpenAI

from db import init_db, show_symptoms, add_symptoms
from kb import kb_menu, kb_corousel
from state import PersonalData, HealthForm, LocationForm
from location import get_city_coordinates, search_places, format_single_place

from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=OPEN_AI)

api_token = os.getenv("API_TOKEN")
open_ai = os.getenv("OPEN_AI")

bot = Bot(token=api_token)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)


@dp.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "Здравствуйте! Я помогу вам проанализировать ваши симптомы и дать рекомендации.\n\n"
        "Как вас зовут?"
    )
    await state.set_state(PersonalData.name)


@dp.message(PersonalData.name)
async def process_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer("Сколько вам лет?")
    await state.set_state(PersonalData.age)


@dp.message(PersonalData.age)
async def process_age(message: Message, state: FSMContext):
    await state.update_data(age=message.text)
    await message.answer("Какой у вас пол?")
    await state.set_state(PersonalData.gender)


@dp.message(PersonalData.gender)
async def process_gender(message: Message, state: FSMContext):
    await state.update_data(gender=message.text)
    await message.answer(
        "Отлично! Теперь я могу проанализировать ваши симптомы и дать рекомендации.\n\n"
        "Чтобы начать анализ нажмите на кнопку ниже",
        reply_markup=kb_menu,
    )
    await state.set_state(None)


@dp.message(F.text == "Узнать симптомы🔍")
async def start_analysis(message: Message, state: FSMContext):
    data = await state.get_data()
    if "name" not in data:
        await message.answer(
            "Пожалуйста, сначала введите /start, чтобы я мог узнать ваше имя."
        )
        return
    await message.answer(
        f"Здравствуйте, {data.get('name')}! Как вы себя чувствуете в целом? (например: слабость, головокружение и т.д.)",
        reply_markup=ReplyKeyboardRemove(),
    )
    await state.set_state(HealthForm.generral_condition)


@dp.message(F.text == "История симптомов📝")
async def history(message: Message, state: FSMContext):
    user_id = message.from_user.id
    symptoms = show_symptoms(user_id)

    if symptoms:
        await message.answer("Вот ваша история симптомов:")
        for symptom in symptoms:
            await message.answer(
                f"Симптомы: {symptom[0]}\nПродолжительность: {symptom[1]}\nВремя: {symptom[2]}"
            )
    else:
        await message.answer("У вас пока нет симптомов")


@dp.message(HealthForm.generral_condition)
async def generral_condition(message: Message, state: FSMContext):
    await state.update_data(generral_condition=message.text)

    data = await state.get_data()

    await message.answer(
        f"Отлично! {data.get('name')}, {data.get('age')} лет, {data.get('gender')} пол.\n\n"
        "Теперь расскажите подробнее: что именно и где болит? Опишите все симптомы как можно подробнее.",
        reply_markup=ReplyKeyboardRemove(),
    )
    await state.set_state(HealthForm.symptoms)


@dp.message(HealthForm.symptoms)
async def symptoms(message: Message, state: FSMContext):
    await state.update_data(symptoms=message.text)
    await message.answer("Понял. Теперь скажите, сколько времени у вас")
    await state.set_state(HealthForm.duration)


@dp.message(HealthForm.duration)
async def duration(message: Message, state: FSMContext):
    await state.update_data(duration=message.text)

    data = await state.get_data()

    await message.answer(f"Понял. Анализирую...")

    prompt = f"""
            Проанализируй следущую информацию о самочуствие пациента и дай краткое заключение:
            Общее состояние: {data.get('generral_condition')}
            Симптомы: {data.get('symptoms')}
            Продолжительность: {data.get('duration')}

            Предоставь краткий анализ (2-3 абзаца)
            1. Что это может быть (возможные причины)
            2. Насколько это может быть серьзно
            3. Какие рекоммендации (обратиться к врачу, домашнее лечение и т.д. Но лучше врач)"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": "Ты опытный медицинский ассистент. Даешь аккуратные, осторожные рекомендации",
            },
            {"role": "user", "content": prompt},
        ],
        max_tokens=1000,
        temperature=0.4,
    )
    analysis = response.choices[0].message.content

    await message.answer(f"Вот анализ симптомов:\n\n{analysis}")

    await message.answer("Анализ завершен. Если у вас есть еще вопросы, дайте знать!")
    add_symptoms(
        message.from_user.id,
        data.get("symptoms"),
        data.get("duration"),
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    )
    await state.update_data(symptoms=None, duration=None)
    await state.set_state(None)
    await message.answer(
        "Анализ завершён. Нажмите /start для нового анализа", reply_markup=kb_menu
    )


@dp.message(F.text == "Найти ближайшее мед учреждение🏥")
async def find_hospital(message: Message, state: FSMContext):
    await message.answer(
        "Введите название вашего города:", reply_markup=ReplyKeyboardRemove()
    )
    await state.set_state(LocationForm.city)


@dp.message(LocationForm.city)
async def process_city(message: Message, state: FSMContext):
    await state.update_data(city=message.text)
    await message.answer(
        "Введите что вы хотите найти:\n\n\nНапример: стоматология, аптека, кардиолог"
    )
    await state.set_state(LocationForm.query)


@dp.message(LocationForm.query)
async def process_query(message: Message, state: FSMContext):
    user_query = message.text
    data = await state.get_data()
    city = data.get("city")

    await message.answer("Ищу информацию...")

    coords = get_city_coordinates(city)

    if not coords:
        await message.answer(
            f"Не удалось найти город {city}. Попробуйте еще раз с начала.",
            reply_markup=kb_menu,
        )
        await state.set_state(None)
        return

    lat, lon = coords
    places = search_places(user_query, lat, lon)

    if not places:
        await message.answer("Ничего не найдено", reply_markup=kb_menu)
        await state.set_state(None)
        return

    await state.update_data(places=places, current_index=0)
    await state.set_state(LocationForm.corusel)

    place_text = format_single_place(places[0], 0, len(places))
    await message.answer(place_text, reply_markup=kb_corousel(0, len(places)))
    await state.set_state(LocationForm.corusel)


@dp.callback_query(F.data.startswith("next_"))
async def next_place(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    places = data.get("places", [])
    current_inx = data.get("current_index")

    if current_inx < len(places) - 1:
        new_inx = current_inx + 1
        await state.update_data(current_index=new_inx)

        place_text = format_single_place(places[new_inx], new_inx, len(places))
        await callback.message.edit_text(
            place_text, reply_markup=kb_corousel(new_inx, len(places))
        )

    await callback.answer()


@dp.callback_query(F.data.startswith("prev_"))
async def prev_place(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    places = data.get("places", [])
    current_inx = data.get("current_index")

    if current_inx > 0:
        new_inx = current_inx - 1
        await state.update_data(current_index=new_inx)

        place_text = format_single_place(places[new_inx], new_inx, len(places))
        await callback.message.edit_text(
            place_text, reply_markup=kb_corousel(new_inx, len(places))
        )

    await callback.answer()


@dp.callback_query(F.data.startswith("open_"))
async def open_place(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    places = data.get("places", [])
    current_inx = data.get("current_index")

    if current_inx < len(places):
        place = places[current_inx]
        lat = place["latitude"]
        lon = place["longitude"]

        if lat and lon:
            await callback.message.answer_location(latitude=lat, longitude=lon)
            await callback.answer("📍 Локация отправлена!")
        else:
            await callback.answer("📍 Локация не найдена!", show_alert=True)

    await callback.answer()


@dp.callback_query(F.data == "back_to_menu")
async def back_to_menu(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("Главное меню")
    await callback.message.answer("Выберите действие", reply_markup=kb_menu)
    await callback.answer()


@dp.message()
async def unknown(message: Message):
    await message.answer("Я не понимаю эту команду. Напишите /start чтобы начать")


async def main():
    init_db()
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
