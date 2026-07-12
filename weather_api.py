"""
Модуль работы с погодным API (Open-Meteo).
Бесплатный API без ключа, с почасовыми данными.
"""

import aiohttp
from typing import Optional

# Open-Meteo Geocoding API
GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
# Open-Meteo Weather API
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"

# Weather code descriptions
WEATHER_CODES = {
    0: "Ясно",
    1: "Преимущественно ясно",
    2: "Переменная облачность",
    3: "Пасмурно",
    45: "Туман",
    48: "Иней",
    51: "Лёгкая морось",
    53: "Морось",
    55: "Сильная морось",
    56: "Ледяная морось",
    57: "Сильная ледяная морось",
    61: "Слабый дождь",
    63: "Дождь",
    65: "Сильный дождь",
    66: "Ледяной дождь",
    67: "Сильный ледяной дождь",
    71: "Слабый снег",
    73: "Снег",
    75: "Сильный снег",
    77: "Снежные зёрна",
    80: "Слабый ливень",
    81: "Ливень",
    82: "Сильный ливень",
    85: "Слабый снегопад",
    86: "Сильный снегопад",
    95: "Гроза",
    96: "Гроза с градом",
    99: "Гроза с сильным градом",
}


async def search_city(name: str) -> list:
    """Поиск города через Open-Meteo Geocoding API."""
    async with aiohttp.ClientSession() as session:
        params = {
            "name": name,
            "count": 5,
            "language": "ru",
        }
        async with session.get(GEOCODING_URL, params=params) as resp:
            if resp.status != 200:
                return []
            data = await resp.json()
            return data.get("results", [])


async def get_current_weather(
    latitude: float,
    longitude: float,
    timezone: str
) -> Optional[dict]:
    """Получить текущую погоду и краткий прогноз."""
    async with aiohttp.ClientSession() as session:
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,weather_code,wind_speed_10m,precipitation",
            "hourly": "temperature_2m,weather_code,wind_speed_10m,precipitation",
            "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,wind_speed_10m_max",
            "timezone": timezone,
            "forecast_days": 1,
        }
        try:
            async with session.get(WEATHER_URL, params=params, timeout=aiohttp.ClientTimeout(total=15)) as resp:
                if resp.status != 200:
                    return None
                data = await resp.json()
                return data
        except Exception:
            return None


async def get_hourly_forecast(
    latitude: float,
    longitude: float,
    timezone: str
) -> Optional[dict]:
    """Получить почасовой прогноз на 24 часа."""
    async with aiohttp.ClientSession() as session:
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "hourly": "temperature_2m,weather_code,wind_speed_10m,precipitation",
            "timezone": timezone,
            "forecast_days": 1,
        }
        try:
            async with session.get(WEATHER_URL, params=params, timeout=aiohttp.ClientTimeout(total=15)) as resp:
                if resp.status != 200:
                    return None
                data = await resp.json()
                return data
        except Exception:
            return None


def format_weather_message(data: dict, city_name: str, is_hourly: bool = False) -> str:
    """Сформатировать сообщение с погодой."""
    current = data.get("current", {})
    hourly = data.get("hourly", {})

    if not current and not hourly:
        return None

    if is_hourly and hourly.get("time"):
        # Найти текущий час в данных
        from datetime import datetime
        now = datetime.now().isoformat()[:13]  # YYYY-MM-DDTHH
        
        times = hourly.get("time", [])
        temps = hourly.get("temperature_2m", [])
        winds = hourly.get("wind_speed_10m", [])
        precip = hourly.get("precipitation", [])
        codes = hourly.get("weather_code", [])
        
        # Найти ближайший час
        hour_idx = 0
        for i, t in enumerate(times):
            if t >= now:
                hour_idx = i
                break
        
        temp = temps[hour_idx] if hour_idx < len(temps) else temps[-1]
        wind = winds[hour_idx] if hour_idx < len(winds) else winds[-1]
        precip_val = precip[hour_idx] if hour_idx < len(precip) else precip[-1]
        code = codes[hour_idx] if hour_idx < len(codes) else codes[-1]
        
        description = WEATHER_CODES.get(code, "Неизвестно")
        
        return (
            f"🌤 Погода в {city_name}:\n\n"
            f"🌡 Температура: {temp}°C\n"
            f"💨 Ветер: {wind} м/с\n"
            f"💧 Осадки: {precip_val} мм\n"
            f"📝 {description}"
        )
    
    # Ежедневная рассылка — текущая погода
    temp = current.get("temperature_2m", "—")
    wind = current.get("wind_speed_10m", "—")
    precip = current.get("precipitation", "—")
    code = current.get("weather_code", 0)
    description = WEATHER_CODES.get(code, "Неизвестно")
    
    # Добавить прогноз на день
    daily = data.get("daily", {})
    day_msg = ""
    if daily.get("temperature_2m_max"):
        temp_max = daily["temperature_2m_max"][0]
        temp_min = daily["temperature_2m_min"][0]
        precip_sum = daily.get("precipitation_sum", [0])[0]
        day_msg = (
            f"\n\n📅 Прогноз на сегодня:\n"
            f"🌡 {temp_min}°C ... {temp_max}°C\n"
            f"💧 Осадки: {precip_sum} мм\n"
        )
    
    return (
        f"🌤 Погода в {city_name}:\n\n"
        f"🌡 Температура: {temp}°C\n"
        f"💨 Ветер: {wind} м/с\n"
        f"💧 Осадки: {precip} мм\n"
        f"📝 {description}"
        f"{day_msg}"
    )
