<?php session_start(); ?>
<!DOCTYPE html>
<html lang="en">
<link rel="stylesheet" href="/workout_ga/assets/css/style.css">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>FitTrack Optimizer</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 0; padding: 0; background: #fff0f5; }
        header { background: #ffb6c1; color: white; padding: 15px; text-align: center; }
        nav a { margin: 0 15px; color: white; text-decoration: none; font-weight: bold; cursor: pointer; }
        
        .container { padding: 40px; max-width: 1000px; margin: auto; }
        
        /* HOME PAGE BOXES */
        .hero { text-align: center; padding: 60px 20px; background: linear-gradient(to right, #ffc0cb, #fff); border-radius: 10px; }
        .hero h2 { font-size: 36px; color: #d63384; }
        .features { display: flex; justify-content: center; gap: 20px; margin-top: 40px; flex-wrap: wrap; }
        .card { background: white; padding: 20px; border-radius: 10px; width: 250px; box-shadow: 0 4px 10px rgba(0,0,0,0.1); text-align: center; transition: 0.3s; text-decoration: none; color: inherit; display: block; }
        .card:hover { transform: translateY(-10px); background: #ffe4ec; }

        /* ABOUT US - SIDE BY SIDE IMAGES */
        .team-container { display: flex; flex-direction: row; justify-content: center; gap: 30px; flex-wrap: wrap; margin-top: 30px; }
        .team-card { width: 200px; text-align: center; }
        .img-box { width: 140px; height: 140px; margin: 0 auto 10px auto; border: 2px solid #ff69b4; border-radius: 15px; overflow: hidden; transition: 0.3s; }
        .img-box img { width: 100%; height: 100%; object-fit: cover; }
        .img-box:hover { transform: scale(1.1); box-shadow: 0 8px 20px rgba(255,105,180,0.6); }

        /* FORMS */
        form { background: white; padding: 30px; border-radius: 12px; max-width: 450px; margin: 20px auto; box-shadow: 0 6px 15px rgba(0,0,0,0.1); }
        label { display: block; margin-top: 10px; font-weight: bold; color: #333; }
        input, select { width: 100%; padding: 12px; margin-top: 5px; border: 1px solid #ccc; border-radius: 8px; box-sizing: border-box; }
        .btn-pink { width: 100%; padding: 12px; margin-top: 20px; background: #ff69b4; color: white; border: none; border-radius: 25px; font-size: 16px; cursor: pointer; font-weight: bold; }
        .btn-pink:hover { background: #d63384; }
    </style>
</head>
<body>
<header>
    <h1>FitTrack</h1>
    <nav>
        <a href="index.php">Home</a>
        <a href="workout.php">Workout Planner</a>
        <a href="meals.php">Diet Planner</a>
        <?php if (isset($_SESSION['user_id'])): ?>
            <a href="profile.php">My Plans</a>
            <a href="api/logout.php">Logout</a>
        <?php else: ?>
            <a href="login.php">Login</a>
            <a href="register.php">Register</a>
        <?php endif; ?>
        <a href="about.php">About Us</a>
        
    </nav>
</header>
<div class="container">