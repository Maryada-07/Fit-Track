<?php include 'includes/header.php'; ?>
<h2 style="text-align:center; color:#d63384;">Create an Account</h2>
<form action="api/process_register.php" method="POST">
    <label>Full Name</label>
    <input type="text" name="full_name" placeholder="Enter your name" required>

    <label>Email Address</label>
    <input type="email" name="email" placeholder="Enter your email" required>

    <label>Password</label>
    <input type="password" name="password" placeholder="Create a password" required>

    <button type="submit" class="btn-pink">Register Now</button>
    <p style="text-align:center; margin-top:15px; font-size:14px;">
        Already have an account? <a href="login.php" style="color:#d63384;">Login here</a>
    </p>
</form>
<?php include 'includes/footer.php'; ?>