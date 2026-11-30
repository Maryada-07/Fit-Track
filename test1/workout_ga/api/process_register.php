<?php
require_once '../includes/db.php';

$name = $_POST['full_name'];
$email = $_POST['email'];
$pass = password_hash($_POST['password'], PASSWORD_DEFAULT); // Secure password hashing

$stmt = $conn->prepare("INSERT INTO users (full_name, email, password) VALUES (?, ?, ?)");
$stmt->bind_param("sss", $name, $email, $pass);

if ($stmt->execute()) {
    header("Location: ../login.php?msg=registered");
} else {
    echo "Error: Email might already be in use.";
}
?>