"""
Основные обработчики (handlers) Telegram-бота "Погода".
Реализует онбординг, команды, настройки и подписку.
"""

import json
import os
import re
from datetime import datetime, timedelta

from aiogram import Bot, Dispatcher, F, Router, types
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
    ReplyKeyboardRemove,
)
from dotenv import load_dotenv

from database import (
    create_user,
    get_user,
    set_owner,
    update_subscription,
    update_user_contact,
    update_user_dispatch_time,
    update_user_language,
    update_user_location,
)

OWNER_TELEGRAM_ID = int(os.getenv("OWNER_TELEGRAM_ID", "0"))
from i18n import get_text
from states import OnboardingStates, SettingsStates
from weather_api import format_weather_message, get_current_weather, search_city

try:
    from timezonefinder import TimezoneFinder
    _TZ_FINDER = TimezoneFinder()
except Exception:
    _TZ_FINDER = None

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
SUPPORT_USERNAME = os.getenv("SUPPORT_USERNAME", "jonn_017")

dp = Dispatcher(storage=MemoryStorage())
router = Router()
dp.include_router(router)


# ============================================================
# UTILITY
# ============================================================

def _get_user_data(user_id: int) -> dict:
    """Получить данные пользователя из БД."""
    row = get_user(user_id)
    return dict(row) if row else {}


def _get_lang(user_id: int) -> str:
    """Получить язык пользователя."""
    data = _get_user_data(user_id)
    return data.get("language", "ru")


def _main_keyboard(lang: str) -> ReplyKeyboardMarkup:
    """Основная клавиатура после онбординга."""
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text=get_text(lang, "btn_forecast")),
                KeyboardButton(text=get_text(lang, "btn_subscribe")),
            ],
            [
                KeyboardButton(text=get_text(lang, "btn_settings")),
                KeyboardButton(text=get_text(lang, "btn_help")),
            ],
        ],
        resize_keyboard=True,
    )


def _contact_keyboard(lang: str) -> ReplyKeyboardMarkup:
    """Клавиатура запроса контакта (только reply-клавиатура умеет request_contact)."""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=get_text(lang, "btn_share_contact"), request_contact=True)],
            [KeyboardButton(text=get_text(lang, "btn_skip_contact"))],
        ],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


# ============================================================
# /start
# ============================================================

@router.message(CommandStart())
async def cmd_start(message: types.Message, state: FSMContext):
    """Начало онбординга — выбор языка."""
    await state.clear()

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang_ru"),
                InlineKeyboardButton(text="🇺🇿 O'zbek", callback_data="lang_uz"),
                InlineKeyboardButton(text="🇬🇧 English", callback_data="lang_en"),
            ]
        ]
    )

    await message.answer(get_text("ru", "welcome"), reply_markup=kb)


@router.callback_query(F.data.startswith("lang_"))
async def cb_language(callback: types.CallbackQuery, state: FSMContext):
    """Пользователь выбрал язык."""
    lang = callback.data.split("_")[1]
    user_id = callback.from_user.id

    # Создать пользователя
    create_user(
        telegram_id=user_id,
        first_name=callback.from_user.first_name,
        username=callback.from_user.username,
        language=lang,
    )

    # Пометить владельца бота (не учитывается в аналитике дашборда)
    if OWNER_TELEGRAM_ID and user_id == OWNER_TELEGRAM_ID:
        set_owner(user_id, True)

    await state.update_data(language=lang)

    # Проверить, есть ли уже контакт
    user_data = _get_user_data(user_id)

    # Убираем инлайн-кнопки под старым сообщением (язык уже выбран)
    try:
        await callback.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass

    if user_data.get("phone_number"):
        # Контакт уже есть — не спрашиваем повторно, сразу к выбору города
        await _ask_city(callback.message, user_id, lang, state)
    else:
        # Запрос контакта — только через обычную (reply) клавиатуру
        await callback.message.answer(
            get_text(lang, "privacy_policy"),
            reply_markup=_contact_keyboard(lang),
        )
        await state.set_state(OnboardingStates.waiting_contact)

    await callback.answer()


# ============================================================
# Контакт
# ============================================================

@router.message(OnboardingStates.waiting_contact, F.contact)
async def msg_contact_received(message: types.Message, state: FSMContext):
    """Пользователь поделился контактом."""
    user_id = message.from_user.id
    lang = _get_lang(user_id)

    update_user_contact(
        telegram_id=user_id,
        phone_number=message.contact.phone_number,
        first_name=message.contact.first_name,
        username=message.from_user.username,
    )

    await message.answer(
        get_text(lang, "contact_received"),
        reply_markup=ReplyKeyboardRemove(),
    )
    await _ask_city(message, user_id, lang, state)


@router.message(OnboardingStates.waiting_contact, F.text)
async def msg_skip_contact(message: types.Message, state: FSMContext):
    """Пользователь нажал 'Пропустить' (текстовая кнопка reply-клавиатуры)."""
    user_id = message.from_user.id
    lang = _get_lang(user_id)

    await message.answer(
        get_text(lang, "contact_skipped"),
        reply_markup=ReplyKeyboardRemove(),
    )
    await _ask_city(message, user_id, lang, state)


async def _ask_city(message, user_id: int, lang: str, state: FSMContext):
    """Запросить город."""
    await state.set_state(OnboardingStates.waiting_city)
    await message.answer("🏙 Напишите название вашего города:")


# ============================================================
# Город
# ============================================================

@router.message(OnboardingStates.waiting_city, F.text)
async def msg_city_input(message: types.Message, state: FSMContext):
    """Пользователь ввёл название города."""
    user_id = message.from_user.id
    lang = _get_lang(user_id)
    city_name = message.text.strip()

    results = await search_city(city_name)

    if not results:
        await message.answer(get_text(lang, "city_not_found"))
        return

    if len(results) == 1:
        city = results[0]
        await _save_city_and_ask_time(
            message, user_id, lang, state,
            city["name"], city["latitude"], city["longitude"], city.get("country", "")
        )
    else:
        results = results[:5]
        buttons = []
        for idx, r in enumerate(results):
            buttons.append([
                InlineKeyboardButton(
                    text=f"{r.get('name', '')} — {r.get('country', '')}",
                    callback_data=f"city_{idx}"
                )
            ])

        await state.update_data(city_results=results)
        await message.answer(
            get_text(lang, "city_found_multiple"),
            reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons),
        )
        await state.set_state(OnboardingStates.choosing_city)


@router.callback_query(F.data.startswith("city_"), OnboardingStates.choosing_city)
async def cb_city_choice(callback: types.CallbackQuery, state: FSMContext):
    """Пользователь выбрал город из списка."""
    user_id = callback.from_user.id
    lang = _get_lang(user_id)

    idx = int(callback.data.split("_")[1])
    data = await state.get_data()
    results = data.get("city_results", [])

    if idx >= len(results):
        await callback.answer()
        return

    city_data = results[idx]

    await _save_city_and_ask_time(
        callback.message, user_id, lang, state,
        city_data["name"], city_data["latitude"], city_data["longitude"], city_data.get("country", "")
    )
    await callback.answer()


async def _save_city_and_ask_time(message, user_id: int, lang: str, state: FSMContext,
                                   city_name: str, lat: float, lon: float, country: str):
    """Сохранить город и перейти к выбору времени."""
    timezone = _estimate_timezone(lat, lon)

    update_user_location(
        telegram_id=user_id,
        city_name=city_name,
        latitude=lat,
        longitude=lon,
        timezone=timezone,
        country=country,
    )

    await state.update_data(city_name=city_name, timezone=timezone)

    time_buttons = [
        [
            InlineKeyboardButton(text=get_text(lang, "btn_time_7"), callback_data="time_07:00"),
            InlineKeyboardButton(text=get_text(lang, "btn_time_8"), callback_data="time_08:00"),
            InlineKeyboardButton(text=get_text(lang, "btn_time_9"), callback_data="time_09:00"),
        ],
        [
            InlineKeyboardButton(text=get_text(lang, "btn_time_10"), callback_data="time_10:00"),
            InlineKeyboardButton(text=get_text(lang, "btn_time_12"), callback_data="time_12:00"),
            InlineKeyboardButton(text=get_text(lang, "btn_time_18"), callback_data="time_18:00"),
        ],
        [
            InlineKeyboardButton(text=get_text(lang, "btn_time_21"), callback_data="time_21:00"),
            InlineKeyboardButton(text=get_text(lang, "btn_other_time"), callback_data="time_custom"),
        ],
    ]

    await message.answer(
        get_text(lang, "choose_dispatch_time"),
        reply_markup=InlineKeyboardMarkup(inline_keyboard=time_buttons),
    )
    await state.set_state(OnboardingStates.choosing_dispatch_time)


def _estimate_timezone(lat: float, lon: float) -> str:
    """Определить точный часовой пояс по координатам."""
    if _TZ_FINDER is None:
        return "Asia/Tashkent"
    try:
        tz = _TZ_FINDER.timezone_at(lat=lat, lng=lon)
        return tz if tz else "Asia/Tashkent"
    except Exception:
        return "Asia/Tashkent"


# ============================================================
# Время рассылки
# ============================================================

@router.callback_query(F.data.startswith("time_"), OnboardingStates.choosing_dispatch_time)
async def cb_dispatch_time(callback: types.CallbackQuery, state: FSMContext):
    """Пользователь выбрал время."""
    user_id = callback.from_user.id
    lang = _get_lang(user_id)

    if callback.data == "time_custom":
        await callback.message.edit_text(
            get_text(lang, "dispatch_time_custom"),
            reply_markup=InlineKeyboardMarkup(
                inline_keyboard=[
                    [InlineKeyboardButton(text=get_text(lang, "btn_back"), callback_data="back_to_time")]
                ]
            ),
        )
        await state.set_state(OnboardingStates.entering_dispatch_time)
        await callback.answer()
        return

    time_str = callback.data[5:]
    await _save_dispatch_time(callback.message, user_id, lang, time_str)
    await callback.answer()


@router.callback_query(F.data == "back_to_time")
async def cb_back_to_time(callback: types.CallbackQuery, state: FSMContext):
    """Вернуться к выбору времени."""
    user_id = callback.from_user.id
    lang = _get_lang(user_id)

    time_buttons = [
        [
            InlineKeyboardButton(text=get_text(lang, "btn_time_7"), callback_data="time_07:00"),
            InlineKeyboardButton(text=get_text(lang, "btn_time_8"), callback_data="time_08:00"),
            InlineKeyboardButton(text=get_text(lang, "btn_time_9"), callback_data="time_09:00"),
        ],
        [
            InlineKeyboardButton(text=get_text(lang, "btn_time_10"), callback_data="time_10:00"),
            InlineKeyboardButton(text=get_text(lang, "btn_time_12"), callback_data="time_12:00"),
            InlineKeyboardButton(text=get_text(lang, "btn_time_18"), callback_data="time_18:00"),
        ],
        [
            InlineKeyboardButton(text=get_text(lang, "btn_time_21"), callback_data="time_21:00"),
            InlineKeyboardButton(text=get_text(lang, "btn_other_time"), callback_data="time_custom"),
        ],
    ]

    await callback.message.edit_text(
        get_text(lang, "choose_dispatch_time"),
        reply_markup=InlineKeyboardMarkup(inline_keyboard=time_buttons),
    )
    await state.set_state(OnboardingStates.choosing_dispatch_time)
    await callback.answer()


@router.message(OnboardingStates.entering_dispatch_time, F.text)
async def msg_custom_time(message: types.Message, state: FSMContext):
    """Пользователь ввёл время вручную."""
    user_id = message.from_user.id
    lang = _get_lang(user_id)
    time_str = message.text.strip()

    if not re.match(r"^\d{1,2}:\d{2}$", time_str):
        await message.answer(get_text(lang, "dispatch_time_custom"))
        return

    await _save_dispatch_time(message, user_id, lang, time_str)


async def _save_dispatch_time(message, user_id: int, lang: str, time_str: str):
    """Сохранить время и завершить онбординг."""
    parts = time_str.split(":")
    hour, minute = int(parts[0]), int(parts[1])
    normalized = f"{hour:02d}:{minute:02d}"

    update_user_dispatch_time(user_id, normalized)

    user_data = _get_user_data(user_id)
    city = user_data.get("city_name", "—")
    tz = user_data.get("timezone", "Asia/Tashkent")

    langs_labels = {"ru": "Русский", "uz": "O'zbek", "en": "English"}

    await message.answer(
        get_text(lang, "dispatch_time_saved", time=normalized, timezone=tz)
    )
    await message.answer(
        get_text(lang, "onboarding_complete",
                 city=city, time=normalized, lang=langs_labels.get(lang, lang))
    )
    await message.answer("👇 Используйте кнопки ниже:", reply_markup=_main_keyboard(lang))


# ============================================================
# /forecast
# ============================================================

@router.message(Command("forecast"))
@router.message(F.text.in_(["🌤 Погода сейчас"]))
async def cmd_forecast(message: types.Message):
    """Показать текущую погоду."""
    user_id = message.from_user.id
    lang = _get_lang(user_id)
    user_data = _get_user_data(user_id)

    if not user_data.get("city_name"):
        await message.answer(get_text(lang, "not_configured"))
        return

    await message.answer("⏳ Загружаю погоду...")

    weather = await get_current_weather(
        user_data["latitude"],
        user_data["longitude"],
        user_data["timezone"],
    )

    if weather is None:
        await message.answer(get_text(lang, "weather_error"))
        return

    msg = format_weather_message(weather, user_data["city_name"])
    await message.answer(msg if msg else get_text(lang, "weather_error"))


# ============================================================
# /subscribe
# ============================================================

@router.message(Command("subscribe"))
@router.message(F.text.in_(["💎 Купить подписку"]))
async def cmd_subscribe(message: types.Message):
    """Покупка подписки."""
    user_id = message.from_user.id
    lang = _get_lang(user_id)
    user_data = _get_user_data(user_id)

    if not user_data.get("city_name"):
        await message.answer(get_text(lang, "not_configured"))
        return

    if user_data.get("subscription_active"):
        end_date = user_data.get("subscription_end", "?")
        await message.answer(get_text(lang, "subscription_active", date=end_date))
        return

    invoice = types.LabeledPrice(label="7-day hourly weather updates", amount=50)
    await message.answer_invoice(
        title="Hourly Weather Updates — 7 Days",
        description=get_text(lang, "subscription_title"),
        prices=[invoice],
        currency="XTR",
        payload=f"sub_{user_id}_{int(datetime.utcnow().timestamp())}",
    )


@router.pre_checkout_query()
async def pre_checkout_handler(query: types.PreCheckoutQuery):
    """Предпроверка оплаты."""
    await query.answer(ok=True)


@router.message(F.successful_payment)
async def successful_payment(message: types.Message):
    """Оплата прошла успешно."""
    user_id = message.from_user.id
    lang = _get_lang(user_id)

    end_date = (datetime.utcnow() + timedelta(days=7)).strftime("%Y-%m-%d")
    update_subscription(user_id, active=True, end_date=end_date)

    await message.answer(get_text(lang, "payment_success", date=end_date))


# ============================================================
# /settings
# ============================================================

@router.message(Command("settings"))
@router.message(F.text.in_(["⚙️ Настройки"]))
async def cmd_settings(message: types.Message):
    """Меню настроек."""
    user_id = message.from_user.id
    lang = _get_lang(user_id)
    user_data = _get_user_data(user_id)

    if not user_data.get("city_name"):
        await message.answer(get_text(lang, "not_configured"))
        return

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=get_text(lang, "change_city"), callback_data="settings_city")],
            [InlineKeyboardButton(text=get_text(lang, "change_time"), callback_data="settings_time")],
            [InlineKeyboardButton(text=get_text(lang, "change_contact"), callback_data="settings_contact")],
            [InlineKeyboardButton(text=get_text(lang, "change_language"), callback_data="settings_language")],
            [InlineKeyboardButton(text=get_text(lang, "btn_support"), url=f"https://t.me/{SUPPORT_USERNAME}")],
        ]
    )
    await message.answer(get_text(lang, "settings_title"), reply_markup=kb)


@router.callback_query(F.data == "settings_city")
async def cb_settings_city(callback: types.CallbackQuery, state: FSMContext):
    """Сменить город."""
    lang = _get_lang(callback.from_user.id)
    await callback.message.answer(
        get_text(lang, "new_city_prompt"),
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[[InlineKeyboardButton(text=get_text(lang, "btn_back"), callback_data="settings_back")]]
        ),
    )
    await state.set_state(SettingsStates.waiting_new_city)
    await callback.answer()


@router.message(SettingsStates.waiting_new_city, F.text)
async def msg_new_city(message: types.Message, state: FSMContext):
    """Пользователь ввёл новый город."""
    user_id = message.from_user.id
    lang = _get_lang(user_id)
    city_name = message.text.strip()

    results = await search_city(city_name)

    if not results:
        await message.answer(get_text(lang, "city_not_found"))
        return

    if len(results) == 1:
        city = results[0]
        await _save_settings_city(message, user_id, lang, city["name"], city["latitude"], city["longitude"], city.get("country", ""))
    else:
        results = results[:5]
        buttons = []
        for idx, r in enumerate(results):
            buttons.append([InlineKeyboardButton(
                text=f"{r.get('name', '')} — {r.get('country', '')}",
                callback_data=f"settings_city_{idx}"
            )])

        await state.update_data(city_results=results)
        await message.answer(get_text(lang, "city_found_multiple"),
                            reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons))
        await state.set_state(SettingsStates.choosing_new_city)


@router.callback_query(F.data.startswith("settings_city_"), SettingsStates.choosing_new_city)
async def cb_settings_city_choice(callback: types.CallbackQuery, state: FSMContext):
    """Выбор нового города из списка."""
    user_id = callback.from_user.id
    lang = _get_lang(user_id)

    idx = int(callback.data.split("_")[2])
    data = await state.get_data()
    results = data.get("city_results", [])

    if idx >= len(results):
        await callback.answer()
        return

    city_data = results[idx]

    await _save_settings_city(callback.message, user_id, lang,
                               city_data["name"], city_data["latitude"], city_data["longitude"], city_data.get("country", ""))
    await callback.answer()


async def _save_settings_city(message, user_id: int, lang: str,
                               city_name: str, lat: float, lon: float, country: str):
    """Сохранить новый город."""
    timezone = _estimate_timezone(lat, lon)

    update_user_location(
        telegram_id=user_id,
        city_name=city_name,
        latitude=lat,
        longitude=lon,
        timezone=timezone,
        country=country,
    )

    await message.answer(get_text(lang, "settings_updated", info=f"📍 {city_name}"))


@router.callback_query(F.data == "settings_time")
async def cb_settings_time(callback: types.CallbackQuery, state: FSMContext):
    """Сменить время рассылки."""
    lang = _get_lang(callback.from_user.id)
    await callback.message.answer(
        get_text(lang, "new_time_prompt"),
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[[InlineKeyboardButton(text=get_text(lang, "btn_back"), callback_data="settings_back")]]
        ),
    )
    await state.set_state(SettingsStates.entering_new_time)
    await callback.answer()


@router.message(SettingsStates.entering_new_time, F.text)
async def msg_new_time(message: types.Message, state: FSMContext):
    """Пользователь ввёл новое время."""
    user_id = message.from_user.id
    lang = _get_lang(user_id)
    time_str = message.text.strip()

    if not re.match(r"^\d{1,2}:\d{2}$", time_str):
        await message.answer(get_text(lang, "new_time_prompt"))
        return

    parts = time_str.split(":")
    normalized = f"{int(parts[0]):02d}:{int(parts[1]):02d}"

    update_user_dispatch_time(user_id, normalized)
    await message.answer(get_text(lang, "settings_updated", info=f"⏰ {normalized}"))


@router.callback_query(F.data == "settings_contact")
async def cb_settings_contact(callback: types.CallbackQuery, state: FSMContext):
    """Сменить контакт."""
    lang = _get_lang(callback.from_user.id)
    await callback.message.answer(
        get_text(lang, "new_contact_prompt"),
        reply_markup=ReplyKeyboardMarkup(
            keyboard=[
                [KeyboardButton(text=get_text(lang, "btn_share_contact"), request_contact=True)],
                [KeyboardButton(text=get_text(lang, "btn_back"))],
            ],
            resize_keyboard=True,
            one_time_keyboard=True,
        ),
    )
    await state.set_state(SettingsStates.waiting_new_contact)
    await callback.answer()


@router.message(SettingsStates.waiting_new_contact, F.contact)
async def msg_new_contact(message: types.Message, state: FSMContext):
    """Новый контакт получен."""
    user_id = message.from_user.id
    lang = _get_lang(user_id)

    update_user_contact(
        telegram_id=user_id,
        phone_number=message.contact.phone_number,
        first_name=message.contact.first_name,
        username=message.from_user.username,
    )

    await message.answer(
        get_text(lang, "settings_updated", info="📞 Контакт обновлён"),
        reply_markup=ReplyKeyboardRemove(),
    )
    await state.clear()


@router.message(SettingsStates.waiting_new_contact, F.text)
async def msg_settings_contact_back(message: types.Message, state: FSMContext):
    """Отмена смены контакта (нажата кнопка 'Назад')."""
    user_id = message.from_user.id
    lang = _get_lang(user_id)
    await message.answer(get_text(lang, "settings_title"), reply_markup=ReplyKeyboardRemove())
    await state.clear()
    await cmd_settings(message)


@router.callback_query(F.data == "settings_language")
async def cb_settings_language(callback: types.CallbackQuery):
    """Сменить язык."""
    lang = _get_lang(callback.from_user.id)
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🇷🇺 Русский", callback_data="set_lang_ru"),
                InlineKeyboardButton(text="🇺🇿 O'zbek", callback_data="set_lang_uz"),
                InlineKeyboardButton(text="🇬🇧 English", callback_data="set_lang_en"),
            ]
        ]
    )
    await callback.message.edit_text(get_text(lang, "choose_language"), reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data.startswith("set_lang_"))
async def cb_set_language(callback: types.CallbackQuery):
    """Установка нового языка."""
    new_lang = callback.data.split("_")[2]
    user_id = callback.from_user.id
    update_user_language(user_id, new_lang)

    langs_labels = {"ru": "Русский", "uz": "O'zbek", "en": "English"}
    await callback.message.answer(
        get_text(new_lang, "settings_updated", info=f"🌐 {langs_labels.get(new_lang, new_lang)}")
    )
    await callback.answer()


@router.callback_query(F.data == "settings_back")
async def cb_settings_back(callback: types.CallbackQuery):
    """Назад в настройки."""
    await cmd_settings(callback.message)
    await callback.answer()


# ============================================================
# /help
# ============================================================

@router.message(Command("help"))
@router.message(F.text.in_(["📖 Помощь"]))
async def cmd_help(message: types.Message):
    """Помощь."""
    lang = _get_lang(message.from_user.id)
    await message.answer(
        get_text(lang, "help_text", support=SUPPORT_USERNAME),
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text=get_text(lang, "btn_support"), url=f"https://t.me/{SUPPORT_USERNAME}")]
            ]
        ),
    )


# ============================================================
# Обработка ошибок (блокировка бота)
# ============================================================

@dp.errors()
async def error_handler(event: types.ErrorEvent):
    """Если бот заблокирован — пометить пользователя, иначе залогировать ошибку."""
    exception = event.exception
    update = event.update

    if "Forbidden" in str(exception) or "bot was blocked" in str(exception).lower():
        try:
            if update.message and update.message.from_user:
                from database import mark_user_blocked
                mark_user_blocked(update.message.from_user.id)
        except Exception:
            pass
    else:
        import logging
        logging.getLogger("weather_bot").error(f"Update {update} caused error: {exception}", exc_info=True)
    return True
