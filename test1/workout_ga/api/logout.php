<?php
session_start();
session_unset();    // Remove all session variables
session_destroy();  // Destroy the session itself

// Redirect to home page
header("Location: ../index.php");
exit();
?>