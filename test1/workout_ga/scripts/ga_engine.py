import csv
import random
import json
import sys

def normalize_intensity(value):
    
    value = str(value).strip().lower()
    mapping = {
        '1': 'low', '2': 'low', 
        '3': 'medium', 
        '4': 'high', '5': 'high',
        'low': 'low', 'medium': 'medium', 'high': 'high'
    }
    return mapping.get(value, 'medium')

def load_exercises_from_csv(file_path):
    exercises = []
    try:
        with open(file_path, newline='', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            reader.fieldnames = [f.lower() for f in reader.fieldnames]

            for row in reader:
                exercises.append({
                    "name": row.get("name", "").strip(),
                    "category": row.get("category", "unknown").lower().strip(),
                    "intensity": normalize_intensity(row.get("intensity", "medium")),
                    "duration": int(row.get("duration", 10)),
                    "bmi_range": (
                        float(row.get("bmi_min", 0)),
                        float(row.get("bmi_max", 100))
                    ),
                    "equipment": row.get("equipment", "none").lower().strip(),
                    "muscle_group": row.get("muscle_group", "unknown").lower().strip(),
                    "calories": int(row.get("calories_burned", 0))
                })
    except FileNotFoundError:
        print(f"Error: {file_path} not found.")
    return exercises

goal_categories = {
    "weight_loss": ["cardio", "hiit", "strength", "core", "flexibility"],
    "muscle_gain": ["strength", "powerlifting", "core", "flexibility"],
    "flexibility": ["flexibility", "core", "cardio"]
}

def filter_exercises(exercises, bmi, user_equipment, goal, preferred_intensity):
    filtered = []
    allowed_categories = goal_categories.get(goal, [])

    intensity_order = ['low', 'medium', 'high']
    pref_idx = intensity_order.index(preferred_intensity) if preferred_intensity in intensity_order else 1

    for ex in exercises:
        bmi_min, bmi_max = ex['bmi_range']
        if not (bmi_min - 3 <= bmi <= bmi_max + 3):
            continue

        ex_equipment = [e.strip() for e in ex['equipment'].split(",")]
        if user_equipment == "none":
            if "none" not in ex_equipment:
                continue
        else:
            if "none" not in ex_equipment and user_equipment not in ex_equipment:
                continue

        if ex['category'] not in allowed_categories:
            continue

        if preferred_intensity != "any" and goal != "flexibility":
            try:
                ex_idx = intensity_order.index(ex['intensity'])
                if abs(pref_idx - ex_idx) > 1:
                    continue
            except ValueError:
                continue

        filtered.append(ex)

    if len(filtered) < 20:
        # print("Expanding search space by relaxing intensity filter...")
        filtered = [ex for ex in exercises if ex['category'] in allowed_categories]

    if len(filtered) < 15:
        # print("Using full dataset for diversity.")
        filtered = exercises[:]

    # print(f"Filtered exercises: {len(filtered)}")
    return filtered

def pick_day_workout(exercises, daily_duration):
    day_plan = []
    remaining = daily_duration
    used = set()
    shuffled = exercises[:]
    random.shuffle(shuffled)

    while remaining >= 5:
        candidates = [ex for ex in shuffled if ex['duration'] <= remaining]
        if not candidates:
            break
        ex = random.choice(candidates)
        day_plan.append(ex)
        remaining -= ex['duration']
        used.add(ex['name'])

    small_exercises = [ex for ex in exercises if ex['duration'] <= remaining]
    random.shuffle(small_exercises)
    while remaining >= 5 and small_exercises:
        ex = small_exercises.pop()
        day_plan.append(ex)
        remaining -= ex['duration']

    if len(day_plan) < 2:
        extras = [ex for ex in exercises if ex['name'] not in used]
        random.shuffle(extras)
        while len(day_plan) < 2 and extras:
            ex = extras.pop()
            day_plan.append(ex)

    return day_plan

def enforce_rest_days(individual, rest_days):
    current_rest = [i for i, d in enumerate(individual) if d is None]

    while len(current_rest) > rest_days:
        idx = random.choice(current_rest)
        individual[idx] = [] 
        current_rest.remove(idx)

    workout_days = [i for i, d in enumerate(individual) if d is not None]

    while len(current_rest) < rest_days:
        idx = random.choice(workout_days)
        individual[idx] = None
        workout_days.remove(idx)
        current_rest.append(idx)

    return individual

def fitness_function(plan, goal=None, preferred_intensity=None):
    raw_score = 0
    muscle_groups = set()
    total_calories = 0
    rest_days_count = 0
    freq = {}
    workout_days = 0

    for day in plan:
        if day is None:
            rest_days_count += 1
            raw_score += 10 
            continue

        workout_days += 1
        day_duration = sum(ex['duration'] for ex in day)
        raw_score += day_duration * 0.5 

        for ex in day:
            name = ex['name']
            freq[name] = freq.get(name, 0) + 1
            muscle_groups.add(ex['muscle_group'])
            total_calories += ex['calories']
            
            goal_bonus = 1.6 if (
                (goal == "weight_loss" and ex['category'] in ["cardio", "hiit"]) or
                (goal == "muscle_gain" and ex['category'] in ["strength", "powerlifting"]) or
                (goal == "flexibility" and ex['category'] == "flexibility")
            ) else 1.0

            intensity_score = 1.2 if (preferred_intensity != "any" and ex['intensity'] == preferred_intensity) else 1.0
            raw_score += 10 * goal_bonus * intensity_score

    raw_score += len(muscle_groups) * 20
    raw_score += len(freq) * 5
    raw_score += min(total_calories, 6000) / 50 

    for count in freq.values():
        if count > 2:
            raw_score -= (count - 2) * 40
    
    theoretical_max = 2000.0 
    
    normalized_score = raw_score / theoretical_max
    
    return round(max(0.0, min(1.0, normalized_score)), 4)

def generate_initial_population(exercises, daily_duration, rest_days, population_size=300):
    population = []
    for _ in range(population_size):
        individual = []
        rest_indices = set(random.sample(range(7), rest_days))
        for d in range(7):
            if d in rest_indices:
                individual.append(None)
            else:
                individual.append(pick_day_workout(exercises, daily_duration))
        population.append(individual)
    return population

def tournament_selection(population, goal, intensity, k=3):
    contenders = random.sample(population, k)
    return max(contenders, key=lambda x: fitness_function(x, goal, intensity))

def crossover(p1, p2, max_duration):
    child = []
    for i in range(7):
        if p1[i] is None or p2[i] is None:
            child.append(p1[i] if random.random() < 0.5 else p2[i])
        else:
            combined_pool = p1[i] + p2[i]
            random.shuffle(combined_pool)
            
            new_day = []
            current_time = 0
            seen = set()
            
            for ex in combined_pool:
                if ex['name'] not in seen and (current_time + ex['duration'] <= max_duration):
                    new_day.append(ex)
                    current_time += ex['duration']
                    seen.add(ex['name'])
            child.append(new_day)
    return child

def mutate(individual, exercises, daily_duration, mutation_rate):
    for i in range(7):
        if individual[i] is None: 
            continue
        if random.random() < mutation_rate:
            individual[i] = pick_day_workout(exercises, daily_duration)
    return individual

def evolve(population, exercises, daily_duration, rest_days, goal, intensity, generation, max_generations):
    new_pop = []
    mutation_rate = 0.4 - (generation / max_generations) * 0.3
    sorted_pop = sorted(population, key=lambda x: fitness_function(x, goal, intensity), reverse=True)

    elite_count = max(2, int(0.05 * len(population)))
    new_pop.extend([enforce_rest_days(ind.copy(), rest_days) for ind in sorted_pop[:elite_count]])

    while len(new_pop) < len(population):
        p1 = tournament_selection(population, goal, intensity)
        p2 = tournament_selection(population, goal, intensity)
        
        crossed_child = crossover(p1, p2, daily_duration)
        child = mutate(crossed_child, exercises, daily_duration, mutation_rate)
        child = enforce_rest_days(child, rest_days)

        for i in range(7):
            if child[i] is not None:
                if sum(ex['duration'] for ex in child[i]) < daily_duration - 10:
                    child[i] = pick_day_workout(exercises, daily_duration)
                    
        new_pop.append(child)
    return new_pop

def display_workout(plan):
    for i, day in enumerate(plan):
        print(f"Day {i+1}: {'REST DAY' if day is None else ''}")
        if day:
            total_cal = sum(ex['calories'] for ex in day)
            total_min = sum(ex['duration'] for ex in day)
            for ex in day:
                print(f"  - {ex['name']} | {ex['category'].upper()} | {ex['intensity'].upper()} | {ex['duration']} min | {ex['calories']} cal")
            print(f"  >> Total: {total_min} min | {total_cal} cal")
        print("-" * 50)

if __name__ == "__main__":
    # 1. Capture arguments from PHP
    try:
        weight = float(sys.argv[1])
        height = float(sys.argv[2])
        goal = sys.argv[3]
        equipment = sys.argv[4]
        intensity = sys.argv[5]
        daily_duration = int(sys.argv[6])
        rest_days = int(sys.argv[7])
        bmi = weight / (height**2)
    except:
        # Defaults if something goes wrong
        bmi, goal, equipment, intensity, daily_duration, rest_days = 22, "weight_loss", "none", "medium", 30, 2

    # 2. Run your existing functions
    # Important: Change the path to the CSV to be absolute or relative to the script
    exercises = load_exercises_from_csv("../scripts/Massive_Workout_Dataset.csv")
    
    filtered = filter_exercises(exercises, bmi, equipment, goal, intensity)
    
    # We use 50 population and 100 generations for a faster web response
    population = generate_initial_population(filtered, daily_duration, rest_days, 50)
    
    for gen in range(1, 101):
        population = evolve(population, filtered, daily_duration, rest_days, goal, intensity, gen, 100)

    best_plan = max(population, key=lambda x: fitness_function(x, goal, intensity))

    # 3. Output as JSON for PHP to capture
    print(json.dumps(best_plan))