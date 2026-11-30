<?php
session_start();
require_once '../includes/db.php';

$email = $_POST['email'];
$pass = $_POST['password'];

$stmt = $conn->prepare("SELECT id, password FROM users WHERE email = ?");
$stmt->bind_param("s", $email);
$stmt->execute();
$result = $stmt->get_result();
$user = $result->fetch_assoc();

if ($user && password_verify($pass, $user['password'])) {
    $_SESSION['user_id'] = $user['id'];
    header("Location: ../index.php");
} else {
    echo "Invalid email or password. <a href='../login.php'>Try again</a>";
}
?>