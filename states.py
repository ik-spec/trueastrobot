from aiogram.fsm.state import StatesGroup, State
# -*- coding: utf-8 -*-

# Простой набор строковых состояний, которые мы используем в uget/set_state
class S:
    CHOOSE_LANG     = "choose_lang"
    ASK_BIRTH_NAME  = "ask_birth_name"
    ASK_CONSENT     = "ask_consent"
    ASK_MODE        = "ask_mode"
    ASK_SIGN        = "ask_sign"
    ASK_BIRTH_DATE  = "ask_birth_date"
    ASK_BIRTH_TIME  = "ask_birth_time"
    ASK_BIRTH_CITY  = "ask_birth_city"
    ASK_GENDER      = "ask_gender"
    ASK_USER_TZ     = "ask_user_tz"
    ASK_TIME_CUSTOM = "ask_time_custom"
    FINISHED        = "finished"

class S(StatesGroup):
    CHOOSE_LANG = State()
    START = State()
    ONB_NAME = State()
    ONB_BDATE = State()
    ONB_BPLACE = State()
    ONB_BTIME = State()
    ONB_GENDER = State()
    ONB_TOPICS = State()
    ONB_DELIVERY = State()
    DONE = State()
