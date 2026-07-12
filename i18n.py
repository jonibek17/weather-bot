"""
Модуль локализации для Telegram-бота "Погода".
Поддерживает русский, узбекский и английский языки.
"""

TRANSLATIONS = {
    "ru": {
        # Onboarding
        "welcome": "👋 Добро пожаловать в бот «Погода»!\n\nЯ буду присылать вам ежедневный прогноз погоды. Давайте настроим ваш бот!\n\nДоступные команды:\n/start — начать заново\n/settings — изменить настройки\n/forecast — погода сейчас\n/subscribe — купить подписку\n/help — помощь",
        "choose_language": "Выберите язык интерфейса:",
        "privacy_policy": "⚠️ Мы просим ваш номер телефона для будущего дашборда аналитики. Ваши данные защищены и не передаются третьим лицам.\n\nПожалуйста, нажмите кнопку ниже, чтобы поделиться контактом.",
        "privacy_policy_reask": "🙏 Пожалуйста, поделитесь контактом — это поможет нам в будущем развивать сервис. Но вы можете продолжить и без этого.\n\nНажмите кнопку ниже или пропустите этот шаг.",
        "contact_received": "✅ Контакт получен! Спасибо.\n\nТеперь укажите ваш город. Напишите название города текстом.",
        "contact_skipped": "Вы пропустили этот шаг. Это нормально!\n\nТеперь укажите ваш город. Напишите название города текстом.",
        "city_found_multiple": "Я нашёл несколько городов с таким названием. Выберите нужный:",
        "city_not_found": "Город не найден. Пожалуйста, попробуйте ввести название ещё раз или уточните (например, «Ташкент, Узбекистан»).",
        "city_selected": "✅ Город выбран: {city}\n\nТеперь выберите время для ежедневной рассылки погоды.",
        "choose_dispatch_time": "⏰ Выберите время ежедневной рассылки:",
        "dispatch_time_custom": "✏️ Введите время в формате ЧЧ:ММ (например, 08:00):",
        "dispatch_time_saved": "✅ Время рассылки установлено: {time}\n\nТеперь я буду присылать вам погоду каждый день в {time} по местному времени ({timezone}).",
        "onboarding_complete": "🎉 Всё готово!\n\nВаш бот настроен:\n📍 Город: {city}\n🕐 Рассылка: {time}\n🌐 Язык: {lang}\n\nДоступные команды:\n/settings — изменить настройки\n/forecast — посмотреть погоду сейчас\n/help — помощь",
        "subscribe_hourly": "\n💎 Подписка (50 ⭐): почасовые обновления на 7 дней.\nКупить: /subscribe",

        # Main
        "current_weather": "🌤 Погода сейчас в {city}:\n\n🌡 Температура: {temp}°C\n💨 Ветер: {wind} м/с\n💧 Осадки: {precip} мм\n📝 {description}",
        "weather_error": "Извините, у нас сейчас техническая ошибка, как только она будет решена — мы вам сообщим.",
        "settings_title": "⚙️ Настройки\n\nВыберите действие:",
        "change_city": "📍 Сменить город",
        "change_time": "⏰ Сменить время рассылки",
        "change_contact": "📞 Изменить контакт",
        "change_language": "🌐 Сменить язык",
        "new_city_prompt": "Введите название нового города:",
        "new_time_prompt": "Введите новое время в формате ЧЧ:ММ:",
        "new_contact_prompt": "🙏 Пожалуйста, поделитесь контактом, нажав кнопку ниже.",
        "settings_updated": "✅ Настройка обновлена: {info}",
        "not_configured": "Вы ещё не завершили настройку бота. Используйте /start.",

        # Subscription
        "subscription_title": "💎 Почасовые обновления погоды\n\nПолучайте прогноз каждый час на 7 дней!\nЦена: 50 ⭐ (Telegram Stars)\n\nНажмите кнопку ниже для оплаты.",
        "subscription_active": "✅ Ваша подписка активна до {date}.\nПочасовые обновления включены!",
        "subscription_expiring": "⚠️ Ваша подписка заканчивается завтра!\nПродлите, чтобы не потерять почасовые обновления.\nЦена: 50 ⭐",
        "subscription_expired": "⏰ Ваша подписка закончилась.\nПочасовые обновления приостановлены.\nПродлить за 50 ⭐?",
        "payment_success": "✅ Оплата прошла успешно! Подписка активна до {date}.\n\nТеперь вы будете получать почасовые обновления погоды!",
        "payment_error": "❌ Произошла ошибка при оплате. Попробуйте ещё раз.",
        "refund_info": "Для вопросов по возврату звёзд обратитесь к администратору: @{support}",

        # Buttons
        "btn_share_contact": "Поделиться контактом",
        "btn_skip_contact": "Пропустить",
        "btn_retry_contact": "Попробовать снова",
        "btn_continue_without_contact": "Продолжить без контакта",
        "btn_settings": "⚙️ Настройки",
        "btn_subscribe": "💎 Купить подписку (50 ⭐)",
        "btn_renew_subscription": "💎 Продлить подписку (50 ⭐)",
        "btn_buy_subscription": "💎 Купить подписку",
        "btn_support": "🙋 Поддержка",
        "btn_help": "📖 Помощь",
        "btn_forecast": "🌤 Погода сейчас",
        "btn_other_time": "✏️ Другое время",
        "btn_time_7": "7:00",
        "btn_time_8": "8:00",
        "btn_time_9": "9:00",
        "btn_time_10": "10:00",
        "btn_time_12": "12:00",
        "btn_time_18": "18:00",
        "btn_time_21": "21:00",
        "btn_back": "🔙 Назад",

        # Help
        "help_text": "📖 Помощь\n\nДоступные команды:\n/start — начать заново\n/settings — изменить настройки\n/forecast — погода сейчас\n/subscribe — купить подписку\n/help — это сообщение\n\nПо всем вопросам: @{support}",
    },

    "uz": {
        # Onboarding
        "welcome": "👋 «Ob-havo» botiga xush kelibsiz!\n\nMen sizga kunlik ob-havo prognozini yuboraman. Botni sozlaymiz!\n\nMavjud buyruqlar:\n/start — qaytadan boshlash\n/settings — sozlamalarni o\'zgartirish\n/forecast — hozirgi ob-havo\n/subscribe — obuna sotib olish\n/help — yordam",
        "choose_language": "Interfeys tilini tanlang:",
        "privacy_policy": "⚠️ Kelajakdagi analitika paneli uchun telefon raqamingizni so\'raymiz. Ma\'lumotlaringiz himoyalangan va uchinchi shaxslarga berilmaydi.\n\nQuyidagi tugmani bosing va kontakt ulashing.",
        "privacy_policy_reask": "🙏 Iltimos, kontakt ulashing — bu bizga xizmatni rivojlantirishga yordam beradi. Ammo buni o\'tkazib yuborishingiz ham mumkin.\n\nQuyidagi tugmani bosing yoki bu qadamni o\'tkazib yuboring.",
        "contact_received": "✅ Kontakt olindi! Rahmat.\n\nEndi shahringizni kiriting. Shahar nomini matn sifatida yozing.",
        "contact_skipped": "Siz bu qadamni o\'tkazib yubordingiz. Muammo emas!\n\nEndi shahringizni kiriting. Shahar nomini matn sifatida yozing.",
        "city_found_multiple": "Bir xil nomli bir nechta shahar topildi. Keraklisini tanlang:",
        "city_not_found": "Shahar topilmadi. Iltimos, nomni qayta kiriting yoki aniqlang (masalan, «Toshkent, O\'zbekiston»).",
        "city_selected": "✅ Shahar tanlandi: {city}\n\nEndi kunlik ob-havo yuborish vaqtini tanlang.",
        "choose_dispatch_time": "⏰ Kunlik yuborish vaqtini tanlang:",
        "dispatch_time_custom": "✏️ Vaqtni ЧЧ:ММ formatida kiriting (masalan, 08:00):",
        "dispatch_time_saved": "✅ Yuborish vaqti o\'rnatildi: {time}\n\nEndi men sizga har kuni {time}da mahalliy vaqt ({timezone}) bo\'yicha ob-havo yuboraman.",
        "onboarding_complete": "🎉 Tayyor!\n\nBot sozlandi:\n📍 Shahar: {city}\n🕐 Yuborish: {time}\n🌐 Til: {lang}\n\nMavjud buyruqlar:\n/settings — sozlamalarni o\'zgartirish\n/forecast — hozirgi ob-havo\n/help — yordam",
        "subscribe_hourly": "\n💎 Obuna (50 ⭐): 7 kun davomida soatlik yangilanishlar.\nSotib olish: /subscribe",

        # Main
        "current_weather": "🌤 Hozirgi ob-havo {city}da:\n\n🌡 Harorat: {temp}°C\n💨 Shamol: {wind} m/s\n💧 Yog\'in: {precip} mm\n📝 {description}",
        "weather_error": "Kechirasiz, hozir texnik xatolik bor. Hal qilinishi bilan sizga xabar beramiz.",
        "settings_title": "⚙️ Sozlamalar\n\nHarakatni tanlang:",
        "change_city": "📍 Shaharni o\'zgartirish",
        "change_time": "⏰ Yuborish vaqtini o\'zgartirish",
        "change_contact": "📞 Kontaktni o\'zgartirish",
        "change_language": "🌐 Tilni o\'zgartirish",
        "new_city_prompt": "Yangi shahar nomini kiriting:",
        "new_time_prompt": "Yangi vaqtni ЧЧ:ММ formatida kiriting:",
        "new_contact_prompt": "🙏 Iltimos, quyidagi tugmani bosib kontakt ulashing.",
        "settings_updated": "✅ Sozlama yangilandi: {info}",
        "not_configured": "Siz hali botni sozlamadingiz. /start buyrug\'idan foydalaning.",

        # Subscription
        "subscription_title": "💎 Soatlik ob-havo yangilanishlari\n\n7 kun davomida har soat prognozni oling!\nNarxi: 50 ⭐ (Telegram Stars)\n\nTo\'lov uchun quyidagi tugmani bosing.",
        "subscription_active": "✅ Obunangiz {date}gacha faol.\nSoatlik yangilanishlar yoqilgan!",
        "subscription_expiring": "⚠️ Obunangiz ertaga tugaydi!\nSoatlik yangilanishlarni yo\'qotmaslik uchun uzaytiring.\nNarxi: 50 ⭐",
        "subscription_expired": "⏰ Obunangiz tugadi.\nSoatlik yangilanishlar to\'xtatildi.\n50 ⭐ga uzaytirasizmi?",
        "payment_success": "✅ To\'lov muvaffaqiyatli! Obuna {date}gacha faol.\n\nEndi siz soatlik ob-havo yangilanishlarini olasiz!",
        "payment_error": "❌ To\'lovda xatolik yuz berdi. Qayta urinib ko\'ring.",
        "refund_info": "Yulduzlarni qaytarish bo\'yicha savollar uchun administratorga murojaat qiling: @{support}",

        # Buttons
        "btn_share_contact": "Kontakt ulashish",
        "btn_skip_contact": "O\'tkazib yuborish",
        "btn_retry_contact": "Qayta urinish",
        "btn_continue_without_contact": "Kontaktsiz davom etish",
        "btn_settings": "⚙️ Sozlamalar",
        "btn_subscribe": "💎 Obuna sotib olish (50 ⭐)",
        "btn_renew_subscription": "💎 Obunani uzaytirish (50 ⭐)",
        "btn_buy_subscription": "💎 Obuna sotib olish",
        "btn_support": "🙋 Yordam",
        "btn_help": "📖 Yordam",
        "btn_forecast": "🌤 Hozirgi ob-havo",
        "btn_other_time": "✏️ Boshqa vaqt",
        "btn_time_7": "7:00",
        "btn_time_8": "8:00",
        "btn_time_9": "9:00",
        "btn_time_10": "10:00",
        "btn_time_12": "12:00",
        "btn_time_18": "18:00",
        "btn_time_21": "21:00",
        "btn_back": "🔙 Orqaga",

        # Help
        "help_text": "📖 Yordam\n\nMavjud buyruqlar:\n/start — qaytadan boshlash\n/settings — sozlamalarni o\'zgartirish\n/forecast — hozirgi ob-havo\n/subscribe — obuna sotib olish\n/help — bu xabar\n\nSavollar uchun: @{support}",
    },

    "en": {
        # Onboarding
        "welcome": "👋 Welcome to the Weather Bot!\n\nI will send you a daily weather forecast. Let's set up your bot!\n\nAvailable commands:\n/start — start over\n/settings — change settings\n/forecast — current weather\n/subscribe — buy subscription\n/help — help",
        "choose_language": "Choose interface language:",
        "privacy_policy": "⚠️ We ask for your phone number for a future analytics dashboard. Your data is protected and not shared with third parties.\n\nPlease tap the button below to share your contact.",
        "privacy_policy_reask": "🙏 Please share your contact — it helps us improve the service. But you can continue without it.\n\nTap the button below or skip this step.",
        "contact_received": "✅ Contact received! Thank you.\n\nNow enter your city. Type the city name.",
        "contact_skipped": "You skipped this step. That's okay!\n\nNow enter your city. Type the city name.",
        "city_found_multiple": "I found several cities with this name. Choose the right one:",
        "city_not_found": "City not found. Please try again or be more specific (e.g., «Tashkent, Uzbekistan»).",
        "city_selected": "✅ City selected: {city}\n\nNow choose the time for daily weather dispatch.",
        "choose_dispatch_time": "⏰ Choose daily dispatch time:",
        "dispatch_time_custom": "✏️ Enter time in HH:MM format (e.g., 08:00):",
        "dispatch_time_saved": "✅ Dispatch time set: {time}\n\nI will now send you weather every day at {time} local time ({timezone}).",
        "onboarding_complete": "🎉 All set!\n\nYour bot is configured:\n📍 City: {city}\n🕐 Dispatch: {time}\n🌐 Language: {lang}\n\nAvailable commands:\n/settings — change settings\n/forecast — current weather\n/help — help",
        "subscribe_hourly": "\n💎 Subscription (50 ⭐): hourly updates for 7 days.\nBuy: /subscribe",

        # Main
        "current_weather": "🌤 Current weather in {city}:\n\n🌡 Temperature: {temp}°C\n💨 Wind: {wind} m/s\n💧 Precipitation: {precip} mm\n📝 {description}",
        "weather_error": "Sorry, we have a technical issue right now. We'll notify you once it's resolved.",
        "settings_title": "⚙️ Settings\n\nChoose an action:",
        "change_city": "📍 Change city",
        "change_time": "⏰ Change dispatch time",
        "change_contact": "📞 Change contact",
        "change_language": "🌐 Change language",
        "new_city_prompt": "Enter the name of the new city:",
        "new_time_prompt": "Enter the new time in HH:MM format:",
        "new_contact_prompt": "🙏 Please share your contact by tapping the button below.",
        "settings_updated": "✅ Setting updated: {info}",
        "not_configured": "You haven't finished setting up the bot. Use /start.",

        # Subscription
        "subscription_title": "💎 Hourly weather updates\n\nGet a forecast every hour for 7 days!\nPrice: 50 ⭐ (Telegram Stars)\n\nTap the button below to pay.",
        "subscription_active": "✅ Your subscription is active until {date}.\nHourly updates are enabled!",
        "subscription_expiring": "⚠️ Your subscription ends tomorrow!\nRenew to keep hourly updates.\nPrice: 50 ⭐",
        "subscription_expired": "⏰ Your subscription has expired.\nHourly updates are paused.\nRenew for 50 ⭐?",
        "payment_success": "✅ Payment successful! Subscription active until {date}.\n\nYou will now receive hourly weather updates!",
        "payment_error": "❌ Payment error. Please try again.",
        "refund_info": "For Star refund questions, contact the admin: @{support}",

        # Buttons
        "btn_share_contact": "Share Contact",
        "btn_skip_contact": "Skip",
        "btn_retry_contact": "Try Again",
        "btn_continue_without_contact": "Continue Without Contact",
        "btn_settings": "⚙️ Settings",
        "btn_subscribe": "💎 Buy Subscription (50 ⭐)",
        "btn_renew_subscription": "💎 Renew Subscription (50 ⭐)",
        "btn_buy_subscription": "💎 Buy Subscription",
        "btn_support": "🙋 Support",
        "btn_help": "📖 Help",
        "btn_forecast": "🌤 Current Weather",
        "btn_other_time": "✏️ Other Time",
        "btn_time_7": "7:00",
        "btn_time_8": "8:00",
        "btn_time_9": "9:00",
        "btn_time_10": "10:00",
        "btn_time_12": "12:00",
        "btn_time_18": "18:00",
        "btn_time_21": "21:00",
        "btn_back": "🔙 Back",

        # Help
        "help_text": "📖 Help\n\nAvailable commands:\n/start — start over\n/settings — change settings\n/forecast — current weather\n/subscribe — buy subscription\n/help — this message\n\nFor questions: @{support}",
    },
}


def get_text(lang: str, key: str, **kwargs) -> str:
    """Получить перевод по ключу."""
    text = TRANSLATIONS.get(lang, TRANSLATIONS["ru"]).get(key, key)
    if kwargs:
        text = text.format(**kwargs)
    return text


def get_all_languages() -> list:
    """Получить список всех языков."""
    return [
        {"code": "ru", "label": "🇷🇺 Русский"},
        {"code": "uz", "label": "🇺🇿 O'zbek"},
        {"code": "en", "label": "🇬🇧 English"},
    ]
