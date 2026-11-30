<?php include 'includes/header.php'; ?>

<style>
    /* Styling for the Meal Plan Grid */
    .meal-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
        gap: 20px;
        margin-top: 30px;
        padding: 10px;
    }

    .day-card {
        background: #fff;
        border: 1px solid #fce4ec;
        border-radius: 15px;
        overflow: hidden;
        box-shadow: 0 4px 15px rgba(0,0,0,0.05);
        transition: transform 0.2s;
    }

    .day-card:hover {
        transform: translateY(-5px);
    }

    .day-header {
        background: #d63384; /* Theme Pink */
        color: white;
        padding: 12px;
        text-align: center;
        font-weight: bold;
        font-size: 1.2rem;
    }

    .day-body {
        padding: 15px;
    }

    .meal-section {
        margin-bottom: 12px;
        padding-bottom: 8px;
        border-bottom: 1px dashed #f8bbd0;
    }

    .meal-section:last-child {
        border-bottom: none;
    }

    .meal-type {
        color: #ad1457;
        font-weight: bold;
        text-transform: uppercase;
        font-size: 0.85rem;
        display: block;
    }

    .food-items {
        color: #333;
        font-size: 1rem;
    }

    .loader-text {
        text-align: center;
        color: #d63384;
        font-style: italic;
        margin: 20px;
    }
</style>

<div class="container">
    <h2 style="text-align:center; color:#d63384; margin-top: 20px;">Meal Planner</h2>
    <p style="text-align:center; color:#666;">Get a 7-day nutritional plan evolved for your goals.</p>

    <form id="mealForm" class="mt-4">
        <div class="row">
            <div class="col-md-6 mb-3">
                <label>Age</label>
                <input type="number" name="age" class="form-control" placeholder="e.g. 25" required>
            </div>
            <div class="col-md-6 mb-3">
                <label>Gender</label>
                <select name="gender" class="form-control">
                    <option value="m">Male</option>
                    <option value="f">Female</option>
                </select>
            </div>
        </div>

        <div class="row">
            <div class="col-md-4 mb-3">
                <label>Current Weight (kg)</label>
                <input type="number" name="weight" step="0.1" class="form-control" placeholder="70" required>
            </div>
            <div class="col-md-4 mb-3">
                <label>Height (cm)</label>
                <input type="number" name="height" step="0.1" class="form-control" placeholder="175" required>
            </div>
            <div class="col-md-4 mb-3">
                <label>Your Goal</label>
                <select name="goal" class="form-control">
                    <option value="maintain">Maintain Weight</option>
                    <option value="gain">Weight Gain</option>
                    <option value="loss">Weight Loss</option>
                </select>
            </div>
        </div>

        <button type="submit" class="btn-pink w-100" style="padding: 12px; font-weight: bold;">
            Generate Weekly Meal Plan
        </button>
    </form>

    <div id="mealResult"></div>
</div>

<script>
document.getElementById('mealForm').onsubmit = async (e) => {
    e.preventDefault();
    const resultDiv = document.getElementById('mealResult');
    const btn = e.target.querySelector('button');
    
    resultDiv.innerHTML = "<p class='loader-text'>Evolving your diet plan using Genetic Algorithm...</p>";
    btn.disabled = true;

    try {
        const formData = new FormData(e.target);
        const response = await fetch('api/generate_meal.php', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();
        
        if (data.error) {
            resultDiv.innerHTML = `<p style="color:red; text-align:center;">Error: ${data.error}</p>`;
            return;
        }

        let html = "<h3 style='text-align:center; margin-top:40px; color:#ad1457;'>Your 7-Day Plan</h3>";
        html += "<div class='meal-grid'>";

        // Loop through each Day (Day 1, Day 2...)
        Object.entries(data).forEach(([day, mealTypes]) => {
            html += `
            <div class="day-card">
                <div class="day-header">${day}</div>
                <div class="day-body">`;
            
            // Loop through each Meal Category (Lunch, Dinner, Snack)
            Object.entries(mealTypes).forEach(([type, items]) => {
                const foodList = Array.isArray(items) ? items.join(", ") : items;
                html += `
                <div class="meal-section">
                    <span class="meal-type">${type}</span>
                    <span class="food-items">${foodList}</span>
                </div>`;
            });

            html += `</div></div>`;
        });

        html += "</div>"; // Close meal-grid
        resultDiv.innerHTML = html;

    } catch (err) {
        console.error(err);
        resultDiv.innerHTML = "<p style='color:red; text-align:center;'>Failed to parse the meal plan. Please check if Python is outputting clean JSON.</p>";
    } finally {
        btn.disabled = false;
    }
};
</script>

<?php include 'includes/footer.php'; ?>