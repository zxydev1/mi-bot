import os
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

# Токен из BotFather
TOKEN = "8272457964:AAGEkGRFxFbA2VgQLlQDnaBArAraPHnTeO8"
# Твой ID или чат студии (узнай через @userinfobot)
ADMIN_ID = 659457174

bot = Bot(token=TOKEN)
dp = Dispatcher()

# Состояния для формы записи
class BookingForm(StatesGroup):
    name = State()
    phone = State()
    service = State()
    datetime = State()

# Кнопки услуг (из твоего прайса)
services_kb = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="LPG пробный — 750 ₽", callback_data="lpg_trial")],
    [InlineKeyboardButton(text="LPG 30 мин — 1000 ₽", callback_data="lpg_30")],
    [InlineKeyboardButton(text="5 LPG — 4000 ₽", callback_data="lpg_5")],
    [InlineKeyboardButton(text="10 LPG — 7500 ₽", callback_data="lpg_10")],
    [InlineKeyboardButton(text="Вакуум 1 зона — 850 ₽", callback_data="vacuum_1")],
    [InlineKeyboardButton(text="5 вакуум — 3800 ₽", callback_data="vacuum_5")],
    [InlineKeyboardButton(text="10 вакуум — 7200 ₽", callback_data="vacuum_10")],
    [InlineKeyboardButton(text="Формула 5+5 — 7500 ₽", callback_data="combo_5")],
    [InlineKeyboardButton(text="Формула 10+10 — 12900 ₽", callback_data="combo_10")],
])

main_kb = ReplyKeyboardMarkup(keyboard=[
    [KeyboardButton(text="📅 Записаться")],
    [KeyboardButton(text="💰 Прайс"), KeyboardButton(text="📍 Адрес")],
], resize_keyboard=True)

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(
        f"Привет, {message.from_user.first_name}! 🌸\n\n"
        "Я бот студии Mi-studio (LPG-массаж, Воронеж).\n"
        "ЖК «Галактика-3», ул. Независимости, 78Б к2.\n\n"
        "Нажми «📅 Записаться», чтобы выбрать процедуру.",
        reply_markup=main_kb
    )

@dp.message(F.text == "📅 Записаться")
async def start_booking(message: types.Message, state: FSMContext):
    await message.answer("👤 Напишите ваше имя:", reply_markup=types.ReplyKeyboardRemove())
    await state.set_state(BookingForm.name)

@dp.message(BookingForm.name)
async def process_name(message: types.Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer("📱 Напишите номер телефона (например, +79001234567):")
    await state.set_state(BookingForm.phone)

@dp.message(BookingForm.phone)
async def process_phone(message: types.Message, state: FSMContext):
    await state.update_data(phone=message.text)
    await message.answer("💆 Выберите процедуру:", reply_markup=services_kb)
    await state.set_state(BookingForm.service)

@dp.callback_query(BookingForm.service)
async def process_service(callback: types.CallbackQuery, state: FSMContext):
    service_name = callback.data
    await state.update_data(service=service_name)
    await callback.message.answer("🗓 Напишите желаемую дату и время (например, 15 мая в 18:00):")
    await state.set_state(BookingForm.datetime)

@dp.message(BookingForm.datetime)
async def process_datetime(message: types.Message, state: FSMContext):
    data = await state.get_data()
    
    # Формируем заявку
    booking_text = (
        f"🔔 <b>НОВАЯ ЗАПИСЬ</b>\n\n"
        f"👤 {data['name']}\n"
        f"📱 {data['phone']}\n"
        f"💆 {data['service']}\n"
        f"🗓 {message.text}\n\n"
        f"📍 Mi-studio, ЖК «Галактика-3»"
    )
    
    # Отправляем админу
    await bot.send_message(ADMIN_ID, booking_text, parse_mode="HTML")
    
    # Подтверждаем клиенту
    await message.answer(
        f"✅ Спасибо, {data['name']}!\n\n"
        f"Ваша заявка принята:\n"
        f"• Процедура: {data['service']}\n"
        f"• Время: {message.text}\n\n"
        f"Татьяна свяжется с вами в ближайшее время для подтверждения. 🌸",
        reply_markup=main_kb
    )
    await state.clear()

@dp.message(F.text == "💰 Прайс")
async def show_prices(message: types.Message):
    prices = (
        "💰 <b>Прайс-лист Mi-studio</b>\n\n"
        "🌸 <b>LPG-массаж</b>\n"
        "• Пробный — 750 ₽\n"
        "• 30 мин — 1000 ₽\n"
        "• 5 сеансов — 4000 ₽\n"
        "• 10 сеансов — 7500 ₽\n\n"
        "🌀 <b>Вакуумный массаж</b>\n"
        "• 1 зона — 850 ₽\n"
        "• 5 сеансов — 3800 ₽\n"
        "• 10 сеансов — 7200 ₽\n\n"
        "✨ <b>Формула стройности</b>\n"
        "• 5 LPG + 5 вакуум — 7500 ₽\n"
        "• 10 LPG + 10 вакуум — 12900 ₽\n\n"
        "👗 Прокат костюма — 150 ₽"
    )
    await message.answer(prices, parse_mode="HTML")

@dp.message(F.text == "📍 Адрес")
async def show_address(message: types.Message):
    await message.answer(
        "📍 <b>Наш адрес</b>\n"
        "ЖК «Галактика-3»\n"
        "ул. Независимости, 78Б к2\n"
        "Коминтерновский район, Воронеж, 394088\n\n"
        "🗺 <a href='https://yandex.ru/maps/?text=Воронеж,УлицаНезависимост,78Бк2'>Открыть на карте</a>",
        parse_mode="HTML",
        disable_web_page_preview=False
    )

# Запуск
async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())