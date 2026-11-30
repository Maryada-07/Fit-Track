<?php
session_start();
require_once '../includes/db.php';

if (!isset($_SESSION['user_id'])) {
    header('Content-Type: application/json');
    echo json_encode(["error" => "Please login first"]);
    exit();
}

$user_id = $_SESSION['user_id'];

// Capture inputs
$w = $_POST['weight'];
$h = $_POST['height'];
$g = $_POST['goal'];
$e = $_POST['equipment'];
$i = $_POST['intensity'];
$d = $_POST['duration'];
$r = $_POST['rest_days'];

/** * NEW: CHECK FOR DUPLICATES
 * We check if the same user has already generated a plan 
 * with these exact parameters.
 */
$check_stmt = $conn->prepare("SELECT plan_data FROM saved_plans WHERE user_id = ? AND user_goal = ? AND weight = ? AND height = ? AND equipment = ? AND intensity = ? AND duration = ? AND rest_days = ? LIMIT 1");
// Note: You may need to add weight/height/etc columns to your saved_plans table 
// If your table only has user_id and user_goal, use this simpler check:
$check_stmt = $conn->prepare("SELECT plan_data FROM saved_plans WHERE user_id = ? AND user_goal = ? ORDER BY created_at DESC LIMIT 1");
$check_stmt->bind_param("is", $user_id, $g);
$check_stmt->execute();
$result = $check_stmt->get_result();

if ($result->num_rows > 0) {
    $existing_plan = $result->fetch_assoc();
    // If you want to be extra strict, you could compare the inputs here.
    // For now, we will return the existing plan instead of creating a new one.
    header('Content-Type: application/json');
    echo $existing_plan['plan_data'];
    exit();
}

// Command to run Python
$cmd = "python ../scripts/ga_engine.py " . escapeshellarg($w) . " " . escapeshellarg($h) . " " . escapeshellarg($g) . " " . escapeshellarg($e) . " " . escapeshellarg($i) . " " . escapeshellarg($d) . " " . escapeshellarg($r);

$output = shell_exec($cmd);

// Save to DB only if it's a new unique request
$stmt = $conn->prepare("INSERT INTO saved_plans (user_id, user_goal, plan_data) VALUES (?, ?, ?)");
$stmt->bind_param("iss", $user_id, $g, $output);
$stmt->execute();

header('Content-Type: application/json');
echo $output; 
?>