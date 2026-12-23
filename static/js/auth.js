// Handles login and registration form submissions via fetch API

function showAuthMessage(message, isError = true) {
    const box = document.getElementById("authMessage");
    if (!box) return;
    box.textContent = message;
    box.className = `alert ${isError ? "alert-error" : "alert-success"}`;
}

const loginForm = document.getElementById("loginForm");
if (loginForm) {
    loginForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        const email = document.getElementById("email").value.trim();
        const password = document.getElementById("password").value;

        if (!email || !password) {
            showAuthMessage("Please enter both email and password.");
            return;
        }

        try {
            const response = await fetch("/api/login", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ email, password }),
            });
            const data = await response.json();

            if (!response.ok) {
                showAuthMessage(data.error || "Login failed.");
                return;
            }

            window.location.href = "/dashboard";
        } catch (err) {
            showAuthMessage("Network error. Please try again.");
        }
    });
}

const registerForm = document.getElementById("registerForm");
if (registerForm) {
    registerForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        const name = document.getElementById("name").value.trim();
        const email = document.getElementById("email").value.trim();
        const password = document.getElementById("password").value;
        const confirmPassword = document.getElementById("confirmPassword").value;

        if (name.length < 2) {
            showAuthMessage("Name must be at least 2 characters long.");
            return;
        }
        if (!email || !email.includes("@")) {
            showAuthMessage("Please enter a valid email address.");
            return;
        }
        if (password.length < 6) {
            showAuthMessage("Password must be at least 6 characters long.");
            return;
        }
        if (password !== confirmPassword) {
            showAuthMessage("Passwords do not match.");
            return;
        }

        try {
            const response = await fetch("/api/register", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ name, email, password }),
            });
            const data = await response.json();

            if (!response.ok) {
                showAuthMessage(data.error || "Registration failed.");
                return;
            }

            showAuthMessage("Account created! Redirecting to login...", false);
            setTimeout(() => {
                window.location.href = "/login";
            }, 1000);
        } catch (err) {
            showAuthMessage("Network error. Please try again.");
        }
    });
}
