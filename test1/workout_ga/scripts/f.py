import os
import json
import random
from datetime import datetime
import copy
import numpy as np
import pandas as pd

# ----------------------------- CONFIG -----------------------------
CSV_PATH = r"C:\xampp\htdocs\workout_ga\scripts\Cleaned_Food_Dataset.csv"
POP_SIZE = 60
GENERATIONS = 80
BASE_MUTATION = 0.2
ELITE_RATIO = 0.2
RANDOM_SEED = 42
MODEL_DIR = "meal_plans"

# per-goal model filenames
MODEL_FILES = {
    'gain': os.path.join(MODEL_DIR, "best_gain_model.json"),
    'loss': os.path.join(MODEL_DIR, "best_loss_model.json"),
    'maintain': os.path.join(MODEL_DIR, "best_maintain_model.json")
}

SWEET_KEYWORDS = [
    'cookie','cookies','cake','milkshake','chocolate','sugar','ice cream',
    'sweet','donut','pastry','soda','juice'
]

random.seed(RANDOM_SEED)
np.random.seed(RANDOM_SEED)

# ----------------------------- UTIL: load & group -----------------------------
def load_and_group(csv_path=CSV_PATH):
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"{csv_path} not found. Update CSV_PATH or place file there.")
    df = pd.read_csv(csv_path)
    # normalize
    df.columns = df.columns.str.strip().str.lower()
    for col in ['calories','protein','carbs','fat']:
        df[col] = pd.to_numeric(df.get(col, 0.0), errors='coerce').fillna(0.0)
    df['name'] = df['name'].astype(str).str.strip()
    df['category'] = df['category'].astype(str).str.strip().str.lower()

    mapping = {
        'grains': ['grain','grains','rice','oats','bread','pasta','quinoa'],
        'meats': ['meat','chicken','fish','beef','pork','salmon','egg','eggs','steak'],
        'vegetables': ['vegetable','vegetables','veg','broccoli','spinach','carrot','tomato','potato'],
        'fruits': ['fruit','fruits','apple','banana','orange','grape','grapes','strawberry'],
        'dairy': ['dairy','milk','yogurt','cheese','paneer'],
        'nuts': ['nut','nuts','almond','peanut','seeds'],
        'other': ['popcorn','water','green tea','coffee','butter','paneer','chips']
    }

    groups = {}
    for _, r in df.iterrows():
        cat = str(r['category'])
        key = None
        for k, keys in mapping.items():
            if any(word in cat for word in keys):
                key = k
                break
        if key is None:
            key = cat
        groups.setdefault(key, []).append({
            'name': r['name'],
            'calories': float(r['calories']),
            'protein': float(r['protein']),
            'carbs': float(r['carbs']),
            'fat': float(r['fat']),
            'raw_category': r['category']
        })
    return groups

FOODS = load_and_group(CSV_PATH)
FOOD_BY_NAME = {item['name']: item for grp in FOODS.values() for item in grp}

# Precomputed fast-access tuples: name -> (calories, protein, carbs, fat)
FOOD_NUTRITION = {
    nm: (f['calories'], f['protein'], f['carbs'], f['fat'])
    for nm, f in FOOD_BY_NAME.items()
}

# Precomputed category flags per food name for rule checks
_MEAL_REQ_KEYWORDS = ['meat', 'grain', 'vegetable', 'fruit']
FOOD_CAT_FLAGS = {}
for nm, f in FOOD_BY_NAME.items():
    cat = f['raw_category'].lower()
    FOOD_CAT_FLAGS[nm] = {kw: (kw in cat) for kw in _MEAL_REQ_KEYWORDS}

# warn if big groups missing
# for required in ('grains','meats','vegetables','fruits'):
#     if required not in FOODS:
        # print(f"WARNING: dataset has no '{required}' group — generation may be limited.")

# ----------------------------- USER & TARGET -----------------------------
def get_user_input_cli():
    u = {}
    u['username'] = input("Enter your username: ").strip()
    u['age'] = int(input("Age (years): "))
    u['gender'] = input("Gender (male/female): ").strip().lower()
    u['height'] = float(input("Height (cm): "))
    u['weight'] = float(input("Weight (kg): "))
    u['goal'] = input("Goal (loss/maintain/gain): ").strip().lower()
    if u['goal'] not in ('loss','maintain','gain'):
        u['goal'] = 'maintain'
    return u

def calc_bmr(u):
    if u['gender'] in ('male','m'):
        return 5 + 10*u['weight'] + 6.25*u['height'] - 5*u['age']
    else:
        return  10*u['weight'] + 6.25*u['height'] - 5*u['age']-161

# ----------------------------- COMBOS & RULES -----------------------------
GOAL_COMBOS = {
    'loss': [
        ('Lunch','Dinner'),
        ('Breakfast','Lunch','Snack')
    ],
    'maintain': [
        ('Lunch','Dinner','Snack'),
        ('Breakfast','Lunch','Snack'),
        ('Breakfast','Dinner','Snack')
    ],
    'gain': [
        ('Breakfast','Lunch','Dinner','Snack'),
        ('Lunch','Snack','Dinner'),
        ('Lunch','Dinner','Snack')  # also allowed for gain as requested
    ]
}

MEAL_CAT_RULES = {
    'Breakfast': ['other','fruits','dairy','nuts'],
    'Snack': ['other','fruits','dairy','nuts'],
    'Lunch': ['meats','grains','vegetables','fruits'],
    'Dinner': ['meats','grains','vegetables','fruits']
}

# ----------------------------- HELPERS -----------------------------
def is_sugary(name):
    return any(k in name.lower() for k in SWEET_KEYWORDS)

def sample_from_pool(pools, group, exclude=None, meal_name=None, avoid_in_meal=None):
    exclude = exclude or set()
    avoid_in_meal = avoid_in_meal or set()
    pool = pools.get(group, [])
    if not pool:
        return None
    # prefer unique and not excluded
    candidates = [x for x in pool if x['name'] not in exclude and x['name'] not in avoid_in_meal]
    if meal_name in ('Breakfast','Snack') and CURRENT_USER['goal'] != 'gain':
        candidates = [c for c in candidates if not is_sugary(c['name'])]
    if candidates:
        return random.choice(candidates)['name']
    # relax exclude
    candidates = [x for x in pool if x['name'] not in avoid_in_meal]
    if meal_name in ('Breakfast','Snack') and CURRENT_USER['goal'] != 'gain':
        candidates = [c for c in candidates if not is_sugary(c['name'])]
    if candidates:
        return random.choice(candidates)['name']
    # fallback
    return random.choice(pool)['name']

# random meal generator used in mutation and when replacing a meal
def random_meal(pools, meal_name):
    """
    Returns a list of food item names appropriate for meal_name.
    - Lunch/Dinner: 4 items: meat, grain, vegetable, fruit (if available)
    - Breakfast/Snack: 1-3 items from allowed groups (non-meat/non-grain)
    """
    items = []
    if meal_name in ('Lunch','Dinner'):
        for cat in ['meats','grains','vegetables','fruits']:
            candidate = sample_from_pool(pools, cat, exclude=set(), meal_name=meal_name, avoid_in_meal=set())
            if candidate:
                items.append(candidate)
    else:
        allowed = [c for c in MEAL_CAT_RULES.get(meal_name,[]) if c in pools]
        if not allowed:
            return []
        k = random.randint(1, min(3, len(allowed)))
        chosen_cats = random.sample(allowed, k)
        avoid = set()
        for cat in chosen_cats:
            candidate = sample_from_pool(pools, cat, exclude=set(), meal_name=meal_name, avoid_in_meal=avoid)
            if candidate:
                items.append(candidate)
                avoid.add(candidate)
    return items

def meals_equal(meal1, meal2):
    """Check if two meals have the same food items (order-independent)."""
    return set(meal1) == set(meal2)

# ----------------------------- DAY & WEEK GENERATION -----------------------------
def create_day_plan(combo_tuple, pools, used_prev_day=set(), used_week=set()):
    day_plan = {}
    used_today = set()
    lunch_items = set()  # track lunch to avoid exact lunch->dinner duplication
    for meal_name in combo_tuple:
        items = []
        if meal_name in ('Lunch','Dinner'):
            avoid_in_meal = set()
            for cat in ['meats','grains','vegetables','fruits']:
                exclude = used_today | used_prev_day | used_week
                if meal_name == 'Dinner':
                    exclude |= lunch_items
                name = sample_from_pool(pools, cat, exclude=exclude, meal_name=meal_name, avoid_in_meal=avoid_in_meal)
                if name:
                    items.append(name)
                    avoid_in_meal.add(name)
                    used_today.add(name)
            if meal_name == 'Lunch':
                lunch_items = set(items)
        else:
            allowed = [c for c in MEAL_CAT_RULES[meal_name] if c in pools]
            if allowed:
                k = random.randint(1, min(3, len(allowed)))
                chosen = random.sample(allowed, k)
            else:
                chosen = []
            avoid_in_meal = set()
            for cat in chosen:
                name = sample_from_pool(pools, cat, exclude=used_today | used_prev_day | used_week, meal_name=meal_name, avoid_in_meal=avoid_in_meal)
                if name:
                    items.append(name)
                    avoid_in_meal.add(name)
                    used_today.add(name)
        day_plan[meal_name] = items
            # after building all meals
            # avoid identical Lunch/Dinner in same day
        if 'Lunch' in day_plan and 'Dinner' in day_plan:
            if meals_equal(day_plan['Lunch'], day_plan['Dinner']):
                # re-sample dinner until it differs
                tries = 0
                while meals_equal(day_plan['Lunch'], day_plan['Dinner']) and tries < 5:
                    day_plan['Dinner'] = random_meal(pools, 'Dinner')
                    tries += 1

    return day_plan, used_today

def create_week_individual(goal_combos, pools):
    week = {}
    used_week = set()
    prev_day_used = set()
    prev_combo = None
    for d in range(1,8):
        # choose combo while avoiding same exact combo as previous day (try a few times)
        combo = random.choice(goal_combos)
        tries = 0
        while combo == prev_combo and tries < 10:
            combo = random.choice(goal_combos)
            tries += 1
        prev_combo = combo
        day_plan, used_today = create_day_plan(combo, pools, used_prev_day=prev_day_used, used_week=used_week)
        # quick validation: ensure lunch/dinner contain required components
        attempts = 0
        while attempts < 6:
            ok = True
            for meal in combo:
                if meal in ('Lunch', 'Dinner'):
                    flags = {kw: False for kw in _MEAL_REQ_KEYWORDS}
                    for nm in day_plan.get(meal, []):
                        f = FOOD_CAT_FLAGS.get(nm)
                        if f:
                            for kw in _MEAL_REQ_KEYWORDS:
                                if f[kw]: flags[kw] = True
                    if not all(flags.values()):
                        ok = False
                else:
                    for nm in day_plan.get(meal, []):
                        f = FOOD_CAT_FLAGS.get(nm)
                        if f and (f['meat'] or f['grain']):
                            ok = False
                            break
                if not ok:
                    break
            if ok:
                break
            day_plan, used_today = create_day_plan(combo, pools, used_prev_day=prev_day_used, used_week=used_week)
            attempts += 1
        week[f"Day {d}"] = day_plan
        used_week.update(used_today)
        prev_day_used = used_today
    return week

# ----------------------------- FITNESS -----------------------------
TARGET_RATIOS = {'protein': 0.20, 'carbs': 0.50, 'fat': 0.30}

def totals_for_day(plan):
    cal = protein = carbs = fat = 0.0
    for items in plan.values():
        for nm in items:
            n = FOOD_NUTRITION.get(nm)
            if n:
                cal += n[0]; protein += n[1]; carbs += n[2]; fat += n[3]
    return {'cal': cal, 'protein': protein, 'carbs': carbs, 'fat': fat}

def macro_balance_score(totals):
    cal = max(totals['cal'], 1.0)
    ratios = {
        'protein': (totals['protein'] * 4) / cal,
        'carbs': (totals['carbs'] * 4) / cal,
        'fat': (totals['fat'] * 9) / cal
    }
    diffs = sum(abs(ratios[k] - TARGET_RATIOS[k]) for k in TARGET_RATIOS)
    return max(0.0, 1.0 - diffs)

def daily_rule_penalty(plan):
    pen = 0.0
    for meal, items in plan.items():
        if meal in ('Lunch', 'Dinner'):
            flags = {kw: False for kw in _MEAL_REQ_KEYWORDS}
            for nm in items:
                f = FOOD_CAT_FLAGS.get(nm)
                if f:
                    for kw in _MEAL_REQ_KEYWORDS:
                        if f[kw]:
                            flags[kw] = True
            pen += sum(1.0 for v in flags.values() if not v)
        else:
            for nm in items:
                f = FOOD_CAT_FLAGS.get(nm)
                if f and (f['meat'] or f['grain']):
                    pen += 0.75
    return pen

def repetition_penalty(week):
    prev_meals = set()
    penalty = 0.0
    for d in range(1, 8):
        today_meals = set(tuple(sorted(items)) for meal, items in week[f"Day {d}"].items())
        # penalize repeating an identical meal across the week
        overlap = len(today_meals & prev_meals)
        penalty += overlap * 1.0
        prev_meals |= today_meals
        # bonus penalty if Lunch == Dinner same day (should be handled but just in case)
        day = week[f"Day {d}"]
        if 'Lunch' in day and 'Dinner' in day and meals_equal(day['Lunch'], day['Dinner']):
            penalty += 1.5
    return penalty


def daily_fitness(plan, cal_target):
    totals = totals_for_day(plan)
    cal_err = (totals['cal'] - cal_target) / max(1.0, cal_target)
    cal_score = 1.0 / (1.0 + (cal_err**2) * 6.0)
    macro_score = macro_balance_score(totals)
    rule_pen = daily_rule_penalty(plan)
    sugary_pen = 0.0
    if CURRENT_USER['goal'] != 'gain':
        for meal in ('Breakfast','Snack'):
            for nm in plan.get(meal, []):
                if is_sugary(nm):
                    sugary_pen += 0.35
    base = 0.7 * cal_score + 0.3 * macro_score
    final = base - 0.35 * rule_pen - 0.2 * sugary_pen
    return max(final, 0.0)

def weekly_fitness(week, cal_target):
    # ---- average daily fitness ----
    daily_scores = []
    for d in range(1, 8):
        daily_scores.append(
            daily_fitness(week[f"Day {d}"], cal_target)
        )
    avg_daily = sum(daily_scores) / 7.0  # ∈ [0,1]

    # ---- repetition penalty (normalized) ----
    rep_pen = repetition_penalty(week)
    rep_pen_norm = min(1.0, rep_pen / 10.0)  # scale penalty

    # ---- variety normalization ----
    variety = len({i for d in week.values() for m in d.values() for i in m})
    variety_norm = min(1.0, variety / 50.0)

    # ---- final normalized fitness ----
    fitness = (
        0.75 * avg_daily +
        0.25 * variety_norm
    ) * (1.0 - 0.3 * rep_pen_norm)

    return max(0.0, min(1.0, fitness))


# ----------------------------- GA OPERATORS -----------------------------
def copy_week(week):
    return {d: {m: v[:] for m, v in day.items()} for d, day in week.items()}

def crossover_week(w1, w2):
    child = {}
    cut = random.randint(1, 6)
    for i in range(1, 8):
        k = f"Day {i}"
        src = w1 if i <= cut else w2
        child[k] = {m: v[:] for m, v in src[k].items()}
    return child

def mutate_week(week, pools, mutation_rate):
    # mutate by replacing random meal or replacing a single item in a meal
    new_week = copy_week(week)
    for i in range(1,8):
        if random.random() < mutation_rate:
            dk = f"Day {i}"
            day = new_week.get(dk, {})
            if not day:
                continue
            meal = random.choice(list(day.keys()))
            # with 50% chance replace whole meal with a random meal of same type
            if random.random() < 0.5:
                new_week[dk][meal] = random_meal(pools, meal)
            else:
                # or replace one item in meal (if meal has items)
                items = new_week[dk].get(meal, [])
                if items:
                    idx = random.randrange(len(items))
                    # select a category appropriate to this meal and replace
                    if meal in ('Lunch','Dinner'):
                        cat = random.choice(['meats','grains','vegetables','fruits'])
                    else:
                        allowed = [c for c in MEAL_CAT_RULES[meal] if c in pools]
                        cat = random.choice(allowed) if allowed else None
                    if cat:
                        exclude = set(it for d in new_week.values() for m in d.values() for it in m)
                        new_item = sample_from_pool(pools, cat, exclude=exclude, meal_name=meal, avoid_in_meal=set(items))
                        if new_item:
                            new_week[dk][meal][idx] = new_item
    return new_week

def select_index(pop, fits):
    minf = min(fits)
    shifted = [(f - minf) + 1e-9 for f in fits]
    total = sum(shifted)
    if total <= 0:
        probs = [1.0/len(shifted)] * len(shifted)
    else:
        probs = [s/total for s in shifted]
    return np.random.choice(range(len(pop)), p=probs)

# ----------------------------- CUMULATIVE LEARNING -----------------------------
def load_model_for_goal(goal):
    path = MODEL_FILES.get(goal)
    if path and os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data  # returns week (dict)
    return None

def save_model_for_goal(goal, week, fitness):
    os.makedirs(MODEL_DIR, exist_ok=True)
    path = MODEL_FILES.get(goal)
    if path:
        # write both week and fitness so it can be informative
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"week": week, "fitness": float(fitness)}, f, indent=2)
        # print(f"Updated {path} (fitness {fitness:.4f})")

# ----------------------------- RUN WEEKLY GA -----------------------------
def run_weekly_ga(goal, combos, pools, cal_target,
                  previous_best=None,
                  pop_size=POP_SIZE,
                  generations=GENERATIONS):

    population = [create_week_individual(combos, pools) for _ in range(pop_size)]

    if previous_best:
        seed = previous_best["week"] if isinstance(previous_best, dict) else previous_best
        population[0] = seed

    best = None
    best_fit = -1.0

    for gen in range(generations):

        # ---------- FITNESS (batch) ----------
        fits = np.array([weekly_fitness(ind, cal_target) for ind in population])

        gen_best_idx = int(np.argmax(fits))
        gen_best = fits[gen_best_idx]

        if gen_best > best_fit:
            best_fit = float(gen_best)
            best = copy_week(population[gen_best_idx])

        # ---------- SELECTION ----------
        order = np.argsort(fits)[::-1]
        selected_count = int(0.80 * pop_size)
        selected = [population[i] for i in order[:selected_count]]

        # ---------- ELITISM ----------
        elite_count = max(1, int(ELITE_RATIO * pop_size))
        new_pop = selected[:elite_count]

        # ---------- CROSSOVER POOL (vectorized sampling) ----------
        pool_size = int(0.60 * selected_count)
        crossover_pool = selected[:pool_size]

        # ---------- OFFSPRING ----------
        n_offspring = pop_size - elite_count
        idx1 = np.random.randint(0, pool_size, n_offspring)
        idx2 = np.random.randint(0, pool_size, n_offspring)
        for i1, i2 in zip(idx1, idx2):
            child = crossover_week(crossover_pool[i1], crossover_pool[i2])
            child = mutate_week(child, pools, BASE_MUTATION)
            new_pop.append(child)

        population = new_pop

        # if gen % 20 == 0 or gen == generations - 1:
        #     print(
        #         f"Gen {gen} → Best fitness: {gen_best:.4f} | "
        #         f"Avg: {gen_avg:.4f} | MutRate: {BASE_MUTATION:.3f}"
        #     )

    return best, best_fit


# ----------------------------- WRAPPER -----------------------------
def generate_weekly_plan(user, save=True):
    global CURRENT_USER
    CURRENT_USER = user
    bmr = calc_bmr(user)
    if user['goal'] == 'gain':
        cal_target = bmr + 300
    elif user['goal'] == 'loss':
        cal_target = max(800, bmr - 300)
    else:
        cal_target = bmr

    # load per-goal seed
    prev = load_model_for_goal(user['goal'])
    # if prev:
    #     print(f"Loaded existing {user['goal']} model from {MODEL_FILES.get(user['goal'])}")
    #     print("Loaded previous best for this goal — continuing evolution.")
    # else:
    #     print("Starting fresh evolution for this goal.")

    pools = build_goal_pools(user['goal'])
    combos = GOAL_COMBOS[user['goal']]

    best, score = run_weekly_ga(user['goal'], combos, pools, cal_target, previous_best=prev)

    # Save the evolved best per-goal (store week + fitness)
    if save and best:
        os.makedirs(MODEL_DIR, exist_ok=True)
        save_model_for_goal(user['goal'], best, score)

        # also save a human readable weekly plan file for this user
        fname = f"{user['username']}_weekly_plan_{user['goal']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(os.path.join(MODEL_DIR, fname), "w", encoding="utf-8") as f:
            json.dump(best, f, indent=2)
        # print(f"Saved evolved {user['goal']} plan to {fname}")

    return best, score

# ----------------------------- CLI -----------------------------
def build_goal_pools(goal):
    pools = {}
    for grp, items in FOODS.items():
        items_sorted = items.copy()
        if goal == 'loss':
            items_sorted.sort(key=lambda x: x['calories'])
        elif goal == 'gain':
            items_sorted.sort(key=lambda x: (-x['protein'], -x['calories']))
        else:
            median = np.median([it['calories'] for it in items_sorted]) if items_sorted else 0
            items_sorted.sort(key=lambda x: abs(x['calories']-median))
        pools[grp] = items_sorted
    return pools

if __name__ == "__main__":
    import sys
    import json

    # 1. Handle Input Arguments from PHP
    if len(sys.argv) > 1:
        user_data = {
            'username': 'User',
            'weight': float(sys.argv[1]),
            'height': float(sys.argv[2]),
            'age': int(sys.argv[3]),
            'gender': sys.argv[4],
            'goal': sys.argv[5]
        }
    else:
        user_data = {'username': 'User', 'weight': 70, 'height': 175, 'age': 25, 'gender': 'm', 'goal': 'maintain'}

    # 2. Calculate Calories (REMOVE THE PRINTS HERE)
    bmr = calc_bmr(user_data)
    if user_data['goal'] == 'gain':
        cal = bmr + 300
    elif user_data['goal'] == 'loss':
        cal = max(800, bmr - 300)
    else:
        cal = bmr

    # 3. Generate the Plan (REMOVE THE PRINTS HERE)
    week, score = generate_weekly_plan(user_data, save=False)

    # 4. THE ONLY PRINT ALLOWED:
    if week:
        print(json.dumps(week))
    else:
        print(json.dumps({"error": "Could not generate a valid plan"}))