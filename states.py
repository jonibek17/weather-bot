"""
Модуль состояний (FSM) для онбординга и взаимодействия с ботом.
Использует aiogram FSM (Finite State Machine).
"""

from aiogram.fsm.state import State, StatesGroup


class OnboardingStates(StatesGroup):
    """Состояния онбординга."""
    choosing_language = State()
    waiting_contact = State()
    waiting_city = State()
    choosing_city = State()  # Когда найдено несколько городов
    choosing_dispatch_time = State()
    entering_dispatch_time = State()


class SettingsStates(StatesGroup):
    """Состояния настроек."""
    waiting_new_city = State()
    choosing_new_city = State()
    entering_new_time = State()
    waiting_new_contact = State()


class SubscriptionStates(StatesGroup):
    """Состояния подписки."""
    pass  # Оплачивается через Telegram Invoice, состояние не нужно
