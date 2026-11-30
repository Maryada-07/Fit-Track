<?php include 'includes/header.php'; ?>

<div style="text-align: center; margin-bottom: 30px;">
    <h2 style="color: #d63384;">Welcome Back</h2>
    <p>Login to view your evolved workout plans.</p>
</div>

<form action="api/process_login.php" method="POST">
    <label>Email Address</label>
    <input type="email" name="email" placeholder="Enter your email" required>

    <label>Password</label>
    <input type="password" name="password" placeholder="Enter your password" required>

    <div style="margin-top: 10px; font-size: 14px;">
        <input type="checkbox" id="remember" style="width: auto;"> 
        <label for="remember" style="display: inline; font-weight: normal;">Remember Me</label>
    </div>

    <button type="submit" class="btn-pink">Login</button>
    
    <p style="text-align: center; margin-top: 20px; font-size: 14px;">
        Don't have an account? <a href="index.php" style="color: #d63384; font-weight: bold;">Get Started</a>
    </p>
</form>

<?php include 'includes/footer.php'; ?>