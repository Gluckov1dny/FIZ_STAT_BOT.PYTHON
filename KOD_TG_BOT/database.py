import sqlite3

def init_db():
    connect = sqlite3.connect("workout.db")
    cur = connect.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS workouts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            workout_number INTEGER NOT NULL,
            start_time TEXT NOT NULL,
            duration INTEGER NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS exercises (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            workout_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            muscle_group TEXT NOT NULL,
            sets INTEGER,
            reps INTEGER,
            weight REAL,
            FOREIGN KEY (workout_id) REFERENCES workouts(id)
        )
    """)

    connect.commit()
    connect.close()

def add_user(user_id, username):
    """Добавление пользователя"""
    connect = sqlite3.connect("workout.db")
    cur = connect.cursor()

    cur.execute("""
        INSERT OR IGNORE INTO users (user_id, username)
        VALUES (?, ?)
    """, (user_id, username))

    connect.commit()
    connect.close()

def add_workout(user_id, start_time, duration):
    """Добавляет новую тренировку для пользователя"""
    connect = sqlite3.connect("workout.db")
    cur = connect.cursor()

    cur.execute("""
        SELECT COUNT(*)
        FROM workouts
        WHERE user_id = ?
    """, (user_id,))

    workout_number = cur.fetchone()[0] + 1

    cur.execute("""
        INSERT INTO workouts (user_id, workout_number, start_time, duration)
        VALUES (?, ?, ?, ?)
    """, (user_id, workout_number, start_time, duration))

    workout_id = cur.lastrowid
    connect.commit()
    connect.close()
    return workout_id

def add_exercise(workout_id, name, muscle_group, sets, reps, weight=None):
    """Добавляет упражнение в таблицу exercises"""
    connect = sqlite3.connect("workout.db")
    cur = connect.cursor()

    cur.execute("""
        INSERT INTO exercises (workout_id, name, muscle_group, sets, reps, weight)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (workout_id, name, muscle_group, sets, reps, weight))

    connect.commit()
    connect.close()

# ---------------------- Получение информации --------------------
def get_workout(user_id):
    """Возвращает списком всех тренировок пользователю"""
    connect = sqlite3.connect("workout.db")
    cur = connect.cursor()

    cur.execute("""
        SELECT id, workout_number, start_time, duration
        FROM workouts
        WHERE user_id = ?
        ORDER BY id DESC
    """, (user_id,))

    workouts = cur.fetchall()
    connect.close()
    return workouts

def get_exercises(workout_id):
    """Возвращает список всех упражнений тренировки"""
    connect = sqlite3.connect("workout.db")
    cur = connect.cursor()

    cur.execute("""
        SELECT name, muscle_group, sets, reps, weight
        FROM exercises
        WHERE workout_id = ?
    """, (workout_id,))

    exercises = cur.fetchall()
    connect.close()
    return exercises

def get_total_workouts(user_id):
    """Возвращает общее количество тренировок"""
    connect = sqlite3.connect("workout.db")
    cur = connect.cursor()

    cur.execute("""
        SELECT COUNT(*)
        FROM workouts
        WHERE user_id = ?
    """, (user_id,))

    total = cur.fetchone()[0]
    connect.close()
    return total

def get_total_duration(user_id):
    """Возвращает суммарную длительность всех тренировок пользователя"""
    connect = sqlite3.connect("workout.db")
    cur = connect.cursor()

    cur.execute("""
        SELECT SUM(duration)
        FROM workouts
        WHERE user_id = ?
    """, (user_id,))

    total = cur.fetchone()[0]
    connect.close()
    return total if total is not None else 0

def get_workout_stats(user_id, start_date, end_date):
    """Возвращает данные для статистики"""
    connect = sqlite3.connect("workout.db")
    cur = connect.cursor()

    cur.execute("""
        SELECT
            COUNT(*),
            COALESCE(SUM(duration), 0),
            COALESCE(AVG(duration), 0)
        FROM workouts
        WHERE user_id = ?
        AND date(start_time) BETWEEN date(?) AND date(?)
    """, (user_id, start_date, end_date))

    stats = cur.fetchone()
    connect.close()
    return stats

def get_user_exercises(user_id, muscle_group):
    """Возвращает какие упражнения выполнял пользователь в конкретной группе мышц"""
    connect = sqlite3.connect("workout.db")
    cur = connect.cursor()

    cur.execute("""
        SELECT DISTINCT exercises.name
        FROM exercises
        JOIN workouts ON exercises.workout_id = workouts.id
        WHERE workouts.user_id = ? AND exercises.muscle_group = ?
    """, (user_id, muscle_group))

    result = cur.fetchall()
    connect.close()
    return result

def get_exercise_stats(user_id, exercise_name):
    """Возвращает историю выполнения конкретного упражнения"""
    connect = sqlite3.connect("workout.db")
    cur = connect.cursor()

    cur.execute("""
        SELECT workouts.workout_number,
               workouts.start_time,
               exercises.sets,
               exercises.reps,
               exercises.weight
        FROM exercises
        JOIN workouts ON exercises.workout_id = workouts.id
        WHERE workouts.user_id = ?
        AND exercises.name = ?
        ORDER BY workouts.id ASC
    """, (user_id, exercise_name))

    result = cur.fetchall()
    connect.close()
    return result

def get_workout_durations(user_id):
    """возвращает данные для графиков по длительности тренировки"""
    connect = sqlite3.connect("workout.db")
    cur = connect.cursor()

    cur.execute("""
        SELECT workout_number, duration
        FROM workouts
        WHERE user_id = ?
        ORDER BY workout_number ASC
    """, (user_id,))

    result = cur.fetchall()
    connect.close()
    return result
