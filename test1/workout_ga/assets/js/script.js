document.getElementById('workoutForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    const btn = document.getElementById('btn');
    const status = document.getElementById('status');
    const resultDiv = document.getElementById('result');

    btn.disabled = true;
    status.innerHTML = "<strong>The Genetic Algorithm is evolving your plan...</strong>";
    resultDiv.innerHTML = "";

    const formData = new FormData(e.target);

    try {
        const response = await fetch('api/generate.php', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();
        
        status.innerHTML = "<h3>Your Optimized Weekly Plan:</h3>";
        
        data.forEach((day, i) => {
            const card = document.createElement('div');
            card.className = 'day-card';
            if (!day || day.length === 0) {
                card.innerHTML = `<strong>Day ${i+1}:</strong> REST DAY`;
            } else {
                let exercises = day.map(ex => `<li>${ex.name} (${ex.duration} min) - ${ex.calories} cal</li>`).join('');
                card.innerHTML = `<strong>Day ${i+1}:</strong><ul>${exercises}</ul>`;
            }
            resultDiv.appendChild(card);
        });

    } catch (err) {
        status.innerHTML = "<span style='color:red;'>Error connecting to the GA Engine.</span>";
        console.error(err);
    } finally {
        btn.disabled = false;
    }
});