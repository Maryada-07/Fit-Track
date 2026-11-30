<?php include 'includes/header.php'; ?>
<h2 style="text-align:center; color:#d63384;">Workout Optimizer</h2>
<form id="gaForm">
    <label>Weight (kg)</label>
    <input type="number" name="weight" placeholder="e.g. 70" required>
    
    <label>Height (m)</label>
    <input type="number" name="height" step="0.01" placeholder="e.g. 1.75" required>

    <label>Goal</label>
    <select name="goal" required>
        <option value="weight_loss">Lose Weight</option>
        <option value="muscle_gain">Gain Muscle</option>
        <option value="flexibility">Flexibility</option>
    </select>

    <label>Equipment</label>
    <select name="equipment" required>
        <option value="none">No Equipment</option>
        <option value="dumbbells">Dumbbells</option>
        <option value="gym">Full Gym</option>
    </select>

    <label>Intensity</label>
    <select name="intensity" required>
        <option value="low">Low</option>
        <option value="medium">Medium</option>
        <option value="high">High</option>
    </select>

    <label>Minutes per Day</label>
    <input type="number" name="duration" required>

    <label>Rest Days</label>
    <input type="number" name="rest_days" min="0" max="7" required>

    <button type="submit" id="gaBtn" class="btn-pink">Generate My Plan</button>
</form>

<div id="gaStatus" style="text-align:center; font-weight:bold; color:#d63384; margin-top:20px;"></div>
<div id="gaResults"></div>

<script>
document.getElementById('gaForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    const btn = document.getElementById('gaBtn');
    const status = document.getElementById('gaStatus');
    const results = document.getElementById('gaResults');

    btn.disabled = true;
    status.innerText = "The Genetic Algorithm is evolving your plan... 🧬";
    results.innerHTML = "";

    const formData = new FormData(this);

    try {
        const response = await fetch('api/generate.php', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();
        status.innerText = "Weekly Plan Generated:";

        data.forEach((day, i) => {
            const div = document.createElement('div');
            div.className = 'day-card';
            if (!day || day.length === 0) {
                div.innerHTML = `<strong>Day ${i+1}:</strong> <span style="color:#d63384">REST DAY</span>`;
            } else {
                let list = day.map(ex => `<li>${ex.name} (${ex.duration} min)</li>`).join('');
                div.innerHTML = `<strong>Day ${i+1}:</strong> <ul>${list}</ul>`;
            }
            results.appendChild(div);
        });
    } catch (err) {
        status.innerHTML = "<span style='color:red;'>Error connecting to Engine.</span>";
    } finally {
        btn.disabled = false;
    }
});
</script>
<?php include 'includes/footer.php'; ?>