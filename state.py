from aiogram.fsm.state import State, StatesGroup


class PersonalData(StatesGroup):
    name = State()
    age = State()
    gender = State()


class HealthForm(StatesGroup):
    generral_condition = State()
    symptoms = State()
    duration = State()


class LocationForm(StatesGroup):
    city = State()
    query = State()
    corusel = State()
