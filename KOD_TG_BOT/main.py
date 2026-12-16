from telegram.ext import Application, MessageHandler, CommandHandler, filters 
from telegram import ReplyKeyboardMarkup
from PERSONAL_DATA import TOKEN # тут находится токен для бота (Его не выложил)
from database import * # SQlite3 запросы к БД
from exercise_types import EXERCISES # Словари с упражнениями
from statistic import * # генерация графиков
from keyboard import * # клавиатуры для пользователя
import os

# ------------------------- словари для работы бота -------------

workouts = {}               # Активна ли тренировка
workout_exercises = {}      # Упражнения текущей тренировки
time_workout = {}           # Время начала тренировки

keyboard_status = {}        # Текущее меню пользователя
current_muscle = {}         # Текущее группа мышц в статистике
current_exercise = {}       # Текущее упражнение
exercise_status = {}        # Этап заполнения упражнения

# ------------------------- Клавиатуры -------------------------

markup_start = ReplyKeyboardMarkup(keyboard_start, resize_keyboard=True)
markup_workout = ReplyKeyboardMarkup(keyboard_workout_true, resize_keyboard=True)
markup_muscles = ReplyKeyboardMarkup(keyboard_muscles, resize_keyboard=True)
markup_stats = ReplyKeyboardMarkup(keyboard_stats, resize_keyboard=True)
markup_chest = ReplyKeyboardMarkup(keyboard_chest, resize_keyboard=True)
markup_back = ReplyKeyboardMarkup(keyboard_back, resize_keyboard=True)
markup_shoulders = ReplyKeyboardMarkup(keyboard_shoulders, resize_keyboard=True)
markup_biceps = ReplyKeyboardMarkup(keyboard_biceps, resize_keyboard=True)
markup_triceps = ReplyKeyboardMarkup(keyboard_triceps, resize_keyboard=True)
markup_abs = ReplyKeyboardMarkup(keyboard_abs, resize_keyboard=True)
markup_legs = ReplyKeyboardMarkup(keyboard_legs, resize_keyboard=True)
markup_history = ReplyKeyboardMarkup(keyboard_history, resize_keyboard=True)

MUSCLES = {
    "Грудь": markup_chest,
    "Спина": markup_back,
    "Плечи": markup_shoulders,
    "Бицепс": markup_biceps,
    "Трицепс": markup_triceps,
    "Пресс": markup_abs,
    "Ноги": markup_legs
}

# ------------------------ Вспомогательный функции ------------------

def format_duration(second):
    hours = second // 3600
    minutes = (second % 3600) // 60
    second = second % 60

    if hours > 0:
        return f"{hours} ч. {minutes} мин."
    return f"{minutes} мин. {second} сек."

def reset_exercise(user_id):
    current_exercise[user_id] = None
    exercise_status[user_id] = None

# ------------------------- Команда -------------------------------
async def start(update, context):
    user_id = update.message.from_user.id
    username = update.message.from_user.username
    first_name = update.message.from_user.first_name

    add_user(user_id, username)

    if user_id not in workouts:
        workouts[user_id] = False

    if user_id not in time_workout:
        time_workout[user_id] = None

    if user_id not in workout_exercises:
        workout_exercises[user_id] = []

    if workouts[user_id] == True:
        await update.message.reply_text("Тренировка еще не окончена!", reply_markup=markup_workout)
        return

    keyboard_status[user_id] = "start"

    await update.message.reply_text(f"Привет, {first_name}! Начнём тренировку?", reply_markup=markup_start)

async def help(update, context):
    await update.message.reply_text(
        "Я помогу вести дневник тренировок!\n\n"
        "Ты можешь:\n"
        "• Начинать и заканчивать тренировки\n"
        "• Добавлять упражнения\n"
        "• Записывать подходы, повторения и вес\n"
        "• Смотреть историю тренировок\n"
        "• Анализировать статистику",
        reply_markup=markup_start
    )

async def button(update, context):
    """Все кнопки (старался распределить по пунктам)"""
    user_id = update.message.from_user.id
    text = update.message.text

    if user_id not in keyboard_status:
        keyboard_status[user_id] = "start"

    if user_id not in workouts:
        workouts[user_id] = False
        time_workout[user_id] = None

    if user_id not in workout_exercises:
        workout_exercises[user_id] = []

    if user_id not in current_exercise:
        current_exercise[user_id] = None

    if user_id not in exercise_status:
        exercise_status[user_id] = None

# ------------------------- Статистика ----------------------------

    if text == "Статистика":
        keyboard_status[user_id] = "stats"
        await update.message.reply_text("Выбери тип статистики:", reply_markup=markup_stats)


    elif text == "Общая статистика" and keyboard_status.get(user_id) == "stats":
        total_workouts = get_total_workouts(user_id)
        total_duration = get_total_duration(user_id)

        average_duration = 0

        if total_workouts > 0:
            average_duration = total_duration // total_workouts

        if total_workouts > 0:
            stats = get_workout_durations(user_id)
            graph = create_duration_graph(stats)

            with open(graph, "rb") as photo:
                await update.message.reply_photo(photo=photo)

            os.remove(graph)
        message = (
            "Общая статистика\n\n"
            f"Всего тренировок: {total_workouts}\n"
            f"Общее время тренировок: {format_duration(total_duration)}\n"
            f"Средняя продолжительность: {format_duration(average_duration)}"
        )

        await update.message.reply_text(message)

# -------------------------- кнопка назад --------------------------
# ------- проверяются статусы, для корректного перехода назад ------
    elif text == "Назад":
        if keyboard_status[user_id] == "stats":
            keyboard_status[user_id] = "start"
            await update.message.reply_text("Главное меню:", reply_markup=markup_start)


        elif keyboard_status[user_id] == "stats_muscles":
            keyboard_status[user_id] = "stats"
            await update.message.reply_text("Выбери тип статистики:", reply_markup=markup_stats)


        elif keyboard_status[user_id] == "stats_exercises":
            keyboard_status[user_id] = "stats_muscles"
            await update.message.reply_text("Выбери группу мышц:", reply_markup=markup_muscles)

        elif keyboard_status[user_id] == "muscles":
            keyboard_status[user_id] = "workout"
            await update.message.reply_text("Меню тренировки:", reply_markup=markup_workout)

        elif keyboard_status[user_id] == "muscles_exercises":
            keyboard_status[user_id] = "muscles"
            await update.message.reply_text("Выбери группу мышц:", reply_markup=markup_muscles)

        elif keyboard_status[user_id] == "history_count":
            keyboard_status[user_id] = "history"
            await update.message.reply_text("Выбери, какую историю посмотреть:", reply_markup=markup_history)

        elif keyboard_status[user_id] == "history":
            keyboard_status[user_id] = "start"
            await update.message.reply_text("Главное меню:", reply_markup=markup_start)

        elif keyboard_status[user_id] == "muscles_exercises_turn_on":
            reset_exercise(user_id)
            keyboard_status[user_id] = "muscles"
            await update.message.reply_text("Выбери группу мышц:", reply_markup=markup_muscles)
        return

# -------------------- начало и конец тренировки --------------------------
  
    elif text == "Начать тренировку": # Начало тренировки
        if workouts[user_id]:
            await update.message.reply_text("Тренировка уже началась!")
            return

        workouts[user_id] = True
        keyboard_status[user_id] = "workout"

        time_workout[user_id] = update.message.date
        workout_exercises[user_id] = []

        await update.message.reply_text("Тренировка началась! Выбирай упражнения.", reply_markup=markup_workout)

    elif text == "Закончить тренировку":
        if workouts[user_id]:
            start_time = time_workout[user_id]
            end_time = update.message.date

            duration = end_time - start_time
            second = int(duration.total_seconds())

            workout_id = add_workout(user_id, str(start_time), second)

            for exercise in workout_exercises[user_id]:
                add_exercise(
                    workout_id,
                    exercise["name"],
                    exercise["muscle_group"],
                    exercise["sets"],
                    exercise["reps"],
                    exercise["weight"]
                )

            workout_exercises[user_id] = []
            workouts[user_id] = False
            time_workout[user_id] = None

            keyboard_status[user_id] = "start"

            await update.message.reply_text(f"Тренировка завершена!\nПродолжительность {format_duration(second)}", reply_markup=markup_start)
        else:
            await update.message.reply_text("У тебя нету активной тренировки!", reply_markup=markup_start)

# -------------- Выбор группы мышц и упражнения для статистики --------------

    elif text == "Выбрать группу мышц" and keyboard_status.get(user_id) == "stats":
        keyboard_status[user_id] = "stats_muscles"
        await update.message.reply_text("Выбери группу мышц:", reply_markup=markup_muscles)
  
    elif text in MUSCLES and keyboard_status.get(user_id) == "stats_muscles":
        muscle_group = text
        current_muscle[user_id] = muscle_group

        exercises = get_user_exercises(user_id, muscle_group)

        if not exercises:
            await update.message.reply_text("Ты ещё не выполнял упражнения для этой группы мышц.", reply_markup=markup_muscles)
            return

        keyboard = [[exercise[0]] for exercise in exercises]
        keyboard.append(["Назад"])
        markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
        keyboard_status[user_id] = "stats_exercises"

        await update.message.reply_text(f"Выбери упражнение для просмотра статистики ({muscle_group}):", reply_markup=markup)

    elif text in EXERCISES and keyboard_status.get(user_id) == "stats_exercises":
        current_exercise[user_id] = text
        stats = get_exercise_stats(user_id, text)

        if not stats:
            await update.message.reply_text("Пока нет данных для этого упражнения.")
            return

        reps_graph = (create_reps_graph(text, stats))

        with open(reps_graph, "rb") as photo:
            await update.message.reply_photo(photo=photo)

        os.remove(reps_graph)

        message = f"📊 Статистика упражнения: {text}\n\n"

        for workout_number, start_time, sets, reps, weight in stats:

            message += f"Тренировка №{workout_number}\n"
            message += f"Дата: {start_time}\n"
            message += f"Подходы: {sets}\n"
            message += f"Повторения: {reps}\n"

            if weight is not None:
                message += f"Вес: {weight} кг\n"

            message += "\n"

        keyboard = [[exercise[0]] for exercise in get_user_exercises(user_id, current_muscle[user_id])]
        keyboard.append(["Назад"])

        markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
        keyboard_status[user_id] = "stats_exercises"

        await update.message.reply_text(message, reply_markup=markup)

# ------------------- Ввод тренировки пользователем -------------------
    elif text == "Выбрать группу мышц":
        if not workouts[user_id]:
            await update.message.reply_text("Сначала начни тренировку!")
            return

        keyboard_status[user_id] = "muscles"
        await update.message.reply_text("Выбери группу мышц:", reply_markup=markup_muscles)

    elif text in MUSCLES and keyboard_status.get(user_id) == "muscles":
        current_muscle[user_id] = text
        keyboard_status[user_id] = "muscles_exercises"
        await update.message.reply_text(f"Выберите упражнение ты выбрал <<{text}>>", reply_markup=MUSCLES[text])

    elif text in EXERCISES and keyboard_status.get(user_id) == "muscles_exercises":

        keyboard_status[user_id] = "muscles_exercises_turn_on"
        current_exercise[user_id] = text
        exercise_status[user_id] = "sets"

        await update.message.reply_text(
            f"Ты выбрал упражнение: {text}\n\n"
            "Сколько подходов ты выполнил?"
        )
    elif exercise_status.get(user_id) == "sets":

        if not text.isdigit() or int(text) <= 0:
            await update.message.reply_text("Введите количество подходов целым положительным числом")
            return

        workout_exercises[user_id].append({
            "name": current_exercise[user_id],
            "muscle_group": EXERCISES[current_exercise[user_id]].muscle_group,
            "sets": int(text),
            "reps": None,
            "weight": None
        })

        exercise_status[user_id] = "reps"

        await update.message.reply_text("Сколько повторений ты выполнил в каждом подходе?")

    elif exercise_status.get(user_id) == "reps":

        if not text.isdigit() or int(text) <= 0:
            await update.message.reply_text("Введите количество повторений целым положительным числом")
            return

        workout_exercises[user_id][-1]["reps"] = int(text)

        if EXERCISES[current_exercise[user_id]].has_weight:
            exercise_status[user_id] = "weight"
            await update.message.reply_text("Какой вес использовался (в кг)?")
        else:
            exercise_status[user_id] = None
            await update.message.reply_text("Упражнение добавлено! Можешь выбрать следующее.", reply_markup=markup_workout)
            keyboard_status[user_id] = "workout"
            reset_exercise(user_id)

    elif exercise_status.get(user_id) == "weight":

        try:
            weight = float(text.replace(",", "."))

            if weight <= 0:
                raise ValueError

        except ValueError:
            await update.message.reply_text("Введи корректный вес в кг.")
            return

        workout_exercises[user_id][-1]["weight"] = weight

        exercise_status[user_id] = None
        keyboard_status[user_id] = "workout"

        await update.message.reply_text(
            "Упражнение добавлено! Можешь выбрать следующее.",
            reply_markup=markup_workout
        )

        reset_exercise(user_id)

# ------------------- История -----------------------------

    elif text == "История":
        keyboard_status[user_id] = "history"

        await update.message.reply_text("Выбери, какую историю посмотреть", reply_markup=markup_history)

    elif text == "Посмотреть несколько последних тренировок" and keyboard_status.get(user_id) == "history":
        keyboard_status[user_id] = "history_count"

        await update.message.reply_text("Сколько последних тренировок показать?\nВведите число.")

    elif keyboard_status.get(user_id) == "history_count":
        if not text.isdigit() or int(text) <= 0:
            await update.message.reply_text("Введите положительное целое число")
            return
        count = int(text)
        keyboard_status[user_id] = "history"

        workouts_list = get_workout(user_id)

        if len(workouts_list) == 0:
            await update.message.reply_text("У тебя нет пока сохранённых тренировок")
            return

        if count > len(workouts_list):
            count = len(workouts_list)
        select_workouts =workouts_list[:count]

        for workout in select_workouts:
            workout_id, workout_numbers, start_time, duration = workout

            exercises = get_exercises(workout_id)

            message = f"Тренировка №{workout_numbers}\n"
            message += f"Дата: {start_time}\n"
            message += f"Продолжительность: {format_duration(duration)}\n"

            if exercises:
                message += "\nУПРАЖНЕНИЯ:\n"

                for name, muscle_group, sets, reps, weight in exercises:
                    message += f"• {name}\n"
                    message += f"  Группа мышц: {muscle_group}\n"
                    message += f"  Подходы: {sets}\n"
                    message += f"  Повторения: {reps}\n"

                    if weight is not None:
                        message += f" Вес: {weight} кг\n"
            else:
                message += "\nУпражнения не записаны.\n"

            await update.message.reply_text(message)

    elif text == "Последняя тренировка" and keyboard_status.get(user_id) == "history":

        workouts_list = get_workout(user_id)

        if len(workouts_list) == 0:
            await update.message.reply_text("У тебя нет пока сохранённых тренировок")
            return

        workout = workouts_list[0]

        workout_id, workout_numbers, start_time, duration = workout

        exercises = get_exercises(workout_id)

        message = f"Тренировка №{workout_numbers}\n"
        message += f"Дата: {start_time}\n"
        message += f"Продолжительность: {format_duration(duration)}\n"

        if exercises:
            message += "\nУПРАЖНЕНИЯ:\n"

            for name, muscle_group, sets, reps, weight in exercises:
                message += f"• {name}\n"
                message += f"  Группа мышц: {muscle_group}\n"
                message += f"  Подходы: {sets}\n"
                message += f"  Повторения: {reps}\n"

                if weight is not None:
                    message += f"  Вес: {weight} кг\n"
        else:
            message += "\nУпражнения не записаны.\n"

        await update.message.reply_text(message)

    elif text == "Все тренировки" and keyboard_status.get(user_id) == "history":
        workouts_list = get_workout(user_id)

        if len(workouts_list) == 0:
            await update.message.reply_text("У вас пока нет сохранённых тренировок")
            return

        for workout in workouts_list:
            workout_id, workout_numbers, start_time, duration = workout

            exercises = get_exercises(workout_id)

            message = f"Тренировка №{workout_numbers}\n"
            message += f"Дата: {start_time}\n"
            message += f"Продолжительность: {format_duration(duration)}\n"

            if exercises:
                message += "\nУПРАЖНЕНИЯ:\n"

                for name, muscle_group, sets, reps, weight in exercises:
                    message += f"• {name}\n"
                    message += f"  Группа мышц: {muscle_group}\n"
                    message += f"  Подходы: {sets}\n"
                    message += f"  Повторения: {reps}\n"

                    if weight is not None:
                        message += f"  Вес: {weight} кг\n"
            else:
                message += "\nУпражнения не записаны.\n"

            await update.message.reply_text(message)
    elif text == "Помощь":
        await update.message.reply_text(help, reply_markup=markup_start)

    else:
        await update.message.reply_text(
            "Неизвестная команда.\n"
            "Используй кнопки меню или введи /start, чтобы вернуться в главное меню."
        )

def main():
    init_db()

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, button))

    app.run_polling()

if __name__ == "__main__":
    main()
