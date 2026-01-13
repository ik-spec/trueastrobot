#!/bin/bash
# Скрипт для очистки данных пользователя из БД

echo "🗑️ ОЧИСТКА ДАННЫХ ПОЛЬЗОВАТЕЛЯ"
echo ""

# Путь к БД
DB_PATH="astrobot.db"

# Проверяем что БД существует
if [ ! -f "$DB_PATH" ]; then
    echo "❌ База данных не найдена: $DB_PATH"
    echo "   Убедись что запускаешь скрипт из папки с ботом"
    exit 1
fi

# Спрашиваем USER_ID
echo "📝 Найди свой USER_ID в логах бота"
echo "   Например: 'user 568359' или 'tg_user_id: 568359'"
echo ""
read -p "Введи свой USER_ID: " USER_ID

if [ -z "$USER_ID" ]; then
    echo "❌ USER_ID не может быть пустым"
    exit 1
fi

echo ""
echo "⚠️  ВНИМАНИЕ!"
echo "   Все данные пользователя $USER_ID будут удалены"
echo "   Придётся пройти онбординг заново"
echo ""
read -p "Продолжить? (y/n): " CONFIRM

if [ "$CONFIRM" != "y" ] && [ "$CONFIRM" != "Y" ]; then
    echo "❌ Отменено"
    exit 0
fi

echo ""
echo "🗑️ Очищаю данные..."

# Выполняем SQL
sqlite3 "$DB_PATH" <<EOF
UPDATE users 
SET 
    language = NULL,
    birth_name = NULL,
    consent = NULL,
    profile_mode = NULL,
    zodiac_sign = NULL,
    birth_date = NULL,
    birth_time_bucket = NULL,
    birth_time_exact = NULL,
    birth_city = NULL,
    birth_lat = NULL,
    birth_lon = NULL,
    birth_tz = NULL,
    gender = NULL,
    categories = NULL,
    delivery_time = NULL,
    user_tz = NULL,
    premium_interest = NULL,
    state = NULL,
    updated_at = datetime('now')
WHERE tg_user_id = $USER_ID;

SELECT 'Данные очищены для пользователя:', tg_user_id, language, birth_name 
FROM users 
WHERE tg_user_id = $USER_ID;
EOF

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Готово!"
    echo ""
    echo "📝 Что дальше:"
    echo "   1. Перезапусти бота"
    echo "   2. Отправь /start"
    echo "   3. Пройди онбординг заново"
    echo "   4. Выбери ОДИН язык и не меняй его"
else
    echo ""
    echo "❌ Ошибка при очистке"
    echo "   Попробуй вручную через SQL (см. clear_user.sql)"
fi
