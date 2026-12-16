import matplotlib.pyplot as plt

def create_reps_graph(exercise_name, stats):
    """Построение графика для упражнения"""
    workouts = []
    reps = []
    weights = []
    weight_workouts = []

    has_weight = False

    for workout_number, start_time, sets, repetitions, weight in stats:
        total_reps = sets * repetitions

        workouts.append(workout_number)
        reps.append(total_reps)

        if weight is not None:
            has_weight = True
            weights.append(weight)
            weight_workouts.append(workout_number)

    if has_weight:
        fig, ax = plt.subplots(2, 1, figsize=(10, 8))

        ax[0].plot(workouts, reps, marker="o")
        ax[0].set_title(f"Прогресс упражнения: {exercise_name}")
        ax[0].set_xlabel("Номер тренировки")
        ax[0].set_ylabel("Общее количество повторений")
        ax[0].grid(True)

        ax[1].plot(weight_workouts, weights, marker="o")
        ax[1].set_title(f"Изменение рабочего веса: {exercise_name}")
        ax[1].set_xlabel("Номер тренировки")
        ax[1].set_ylabel("Вес (кг)")
        ax[1].grid(True)

    else:
        plt.figure(figsize=(10, 5))
        plt.plot(workouts, reps, marker="o")

        plt.title(f"Прогресс упражнения: {exercise_name}")
        plt.xlabel("Номер тренировки")
        plt.ylabel("Общее количество повторений")
        plt.grid(True)

    plt.tight_layout()
    plt.savefig("reps_graph.png")
    plt.close()

    return "reps_graph.png"

def create_duration_graph(stats):
    """Создание графика для общей статистики"""
    workouts = []
    durations = []

    for workout_number, duration in stats:
        workouts.append(workout_number)

        # Переводим секунды в минуты
        duration_minutes = duration / 60
        durations.append(duration_minutes)

    plt.figure(figsize=(10, 5))

    plt.plot(workouts, durations, marker="o")

    plt.title("Продолжительность тренировок")
    plt.xlabel("Номер тренировки")
    plt.ylabel("Продолжительность (мин.)")
    plt.grid(True)

    plt.tight_layout()
    plt.savefig("duration_graph.png")
    plt.close()

    return "duration_graph.png"
