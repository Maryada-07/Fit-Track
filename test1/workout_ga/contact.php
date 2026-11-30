<?php include 'includes/header.php'; ?>

<div style="text-align: center; margin-bottom: 30px;">
    <h2 style="color: #d63384;">Contact Us</h2>
    <p>Have questions about the Genetic Algorithm or your plan? Write to us!</p>
</div>

<form action="api/send_contact.php" method="POST">
    <label>Full Name*</label>
    <input type="text" name="name" placeholder="Your Name" required>

    <label>Email Address*</label>
    <input type="email" name="email" placeholder="email@example.com" required>

    <label>Subject</label>
    <select name="subject">
        <option value="support">Technical Support</option>
        <option value="feedback">Plan Feedback</option>
        <option value="other">Other</option>
    </select>

    <label>Message</label>
    <textarea name="message" rows="5" placeholder="How can we help you today?" style="width: 100%; padding: 12px; margin-top: 5px; border: 1px solid #ccc; border-radius: 8px; font-family: Arial;"></textarea>

    <button type="submit" class="btn-pink">Send Message</button>
</form>

<div style="text-align: center; margin-top: 40px; color: #555;">
    <p>📍 Location: Engineering Department, University Campus</p>
    <p>📧 Email: support@fittrack.com</p>
</div>

<?php include 'includes/footer.php'; ?>