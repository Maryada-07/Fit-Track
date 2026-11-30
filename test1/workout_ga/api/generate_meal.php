<?php
session_start();
require_once '../includes/db.php';

if (!isset($_SESSION['user_id'])) {
    die(json_encode(["error" => "Login required"]));
}

$age = $_POST['age'];
$gen = $_POST['gender'];
$w = $_POST['weight'];
$h = $_POST['height'];
$g = $_POST['goal'];

// Pass parameters to f.py
$cmd = "python ../scripts/f.py " . escapeshellarg($w) . " " . escapeshellarg($h) . " " . escapeshellarg($age) . " " . escapeshellarg($gen) . " " . escapeshellarg($g);
$output = shell_exec($cmd);

// Save to the new saved_meals table
$stmt = $conn->prepare("INSERT INTO saved_meals (user_id, meal_plan_data) VALUES (?, ?)");
$stmt->bind_param("is", $_SESSION['user_id'], $output);
$stmt->execute();

echo $output;
?>