<?php 
include 'includes/header.php'; 
require_once 'includes/db.php';

// Redirect to login if user tries to access profile without being logged in
if (!isset($_SESSION['user_id'])) {
    header("Location: login.php");
    exit();
}

$user_id = $_SESSION['user_id'];

// 1. Fetch the LATEST meal plan
$meal_query = $conn->prepare("SELECT meal_plan_data, created_at FROM saved_meals WHERE user_id = ? ORDER BY created_at DESC LIMIT 1");
$meal_query->bind_param("i", $user_id);
$meal_query->execute();
$meal_result = $meal_query->get_result();
$meal_row = $meal_result->fetch_assoc();

// 2. Fetch ALL saved workout plans
$stmt = $conn->prepare("SELECT user_goal, plan_data, created_at FROM saved_plans WHERE user_id = ? ORDER BY created_at DESC");
$stmt->bind_param("i", $user_id);
$stmt->execute();
$result = $stmt->get_result();
?>

<div class="container" style="max-width: 100%; margin: auto; padding: 30px 40px;">
    
    <div style="text-align: center; margin-bottom: 30px;">
        <h2 style="color: #ec4899;">My Latest Meal Plan</h2>
        <p style="color: #b0b8d8;">Your current 7-day nutritional evolution.</p>
    </div>

    <?php if ($meal_row): ?>
        <?php $meals = json_decode($meal_row['meal_plan_data'], true);
              if (!is_array($meals)) $meals = []; ?>
        <div class="day-card" style="margin-bottom: 50px; border-left: 5px solid #ec4899; background: #151829; border-radius: 14px; padding: 0;">
            <div style="padding: 15px; border-bottom: 1px solid #353870; margin-bottom: 15px; display: flex; justify-content: space-between;">
                <strong style="color: #ec4899;"><i class="fas fa-utensils"></i> WEEKLY NUTRITION</strong>
                <span style="font-size: 12px; color: #6670aa;">Updated: <?php echo date('M d, Y', strtotime($meal_row['created_at'])); ?></span>
            </div>
            
            <div style="display: flex; flex-direction: row; gap: 15px; overflow-x: auto; padding: 0 10px 10px 10px;">
                <?php foreach ($meals as $day => $mealTypes): ?>
                    <div style="background: #1d2040; padding: 12px; border-radius: 8px; border: 1px solid #353870; min-width: 200px; flex-shrink: 0;">
                        <h5 style="color: #ec4899; margin-top: 0; border-bottom: 1px solid #353870; padding-bottom: 5px;"><?php echo $day; ?></h5>
                        <?php foreach ($mealTypes as $type => $items): ?>
                            <div style="margin-bottom: 8px;">
                                <small style="display: block; text-transform: uppercase; color: #b87af8; font-weight: bold; font-size: 10px;"><?php echo $type; ?></small>
                                <span style="font-size: 13px; color: #edf0fa; line-height: 1.4;">
                                    <?php echo is_array($items) ? implode(", ", $items) : $items; ?>
                                </span>
                            </div>
                        <?php endforeach; ?>
                    </div>
                <?php endforeach; ?>
            </div>
        </div>
    <?php else: ?>
        <div style="text-align: center; padding: 30px; background: #151829; border-radius: 12px; margin-bottom: 50px; border: 1px dashed #ec4899;">
            <p style="color: #b0b8d8;">No meal plans generated yet.</p>
            <a href="meals.php" style="color: #ec4899; text-decoration: underline;">Generate your first meal plan</a>
        </div>
    <?php endif; ?>


    <div style="text-align: center; margin-bottom: 30px;">
        <h2 style="color: #ec4899;">My Workout History</h2>
        <p style="color: #b0b8d8;">View all the workout plans our GA has evolved for you.</p>
    </div>

    <?php if ($result->num_rows > 0): ?>
        <div>
            <?php while($row = $result->fetch_assoc()): ?>
                <div class="day-card" style="margin-bottom: 25px; padding: 20px; background: #151829; border-radius: 14px; border: 1px solid #353870;">
                    <div style="display: flex; justify-content: space-between; border-bottom: 1px solid #353870; padding-bottom: 10px; margin-bottom: 10px;">
                        <strong style="color: #ec4899; text-transform: uppercase;">
                            Goal: <?php echo str_replace('_', ' ', $row['user_goal']); ?>
                        </strong>
                        <span style="font-size: 12px; color: #6670aa;">
                            Generated: <?php echo date('M d, Y - H:i', strtotime($row['created_at'])); ?>
                        </span>
                    </div>
                    
                    <div style="display: flex; flex-direction: row; gap: 15px; overflow-x: auto; padding-bottom: 10px;">
                        <?php 
                            $plan = json_decode($row['plan_data'], true);
                            if ($plan) {
                                foreach($plan as $dayNum => $exercises) {
                                    echo "<div style='background: #1d2040; padding: 10px; border-radius: 8px; border: 1px solid #353870; height: 100%; min-width: 180px; flex-shrink: 0;'>";
                                    echo "<h4 style='margin-top:0; color:#ec4899;'>Day ".($dayNum + 1)."</h4>";
                                    if (empty($exercises)) {
                                        echo "<p style='font-size: 13px; color: #6670aa;'>Rest Day</p>";
                                    } else {
                                        echo "<ul style='padding-left: 15px; margin: 0; font-size: 13px; color: #edf0fa;'>";
                                        foreach($exercises as $ex) {
                                            echo "<li style='color: #edf0fa; margin-bottom: 4px;'>" . htmlspecialchars($ex['name']) . "</li>";
                                        }
                                        echo "</ul>";
                                    }
                                    echo "</div>";
                                }
                            }
                        ?>
                    </div>
                </div>
            <?php endwhile; ?>
        </div>
    <?php else: ?>
        <div style="text-align: center; padding: 50px; background: #151829; border-radius: 12px; border: 1px solid #353870;">
            <p style="color: #b0b8d8;">You haven't generated any workout plans yet!</p>
            <a href="workout.php" class="btn-pink" style="display: inline-block; width: auto; padding: 10px 30px; text-decoration: none;">Create My First Plan</a>
        </div>
    <?php endif; ?>

</div>

<?php include 'includes/footer.php'; ?>