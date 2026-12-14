  const passwordInput = document.getElementById('password');
  const toggleBtn = document.getElementById('togglePassword');

togglePassword.addEventListener("click", () => {

    // Check whether the password is currently hidden
    const isPassword = password.type === "password";

    // Switch the input type between password (hidden) and text (visible)
    password.type = isPassword ? "text" : "password";

    // Change the button image depending on whether the password is visible
    togglePassword.innerHTML = `<img src="/static/images/${isPassword ? 'passwordShow' : 'passwordHide'}.svg" alt="">`;

    // Update the accessibility attribute to reflect the current visibility state
    togglePassword.setAttribute("aria-pressed", isPassword);
});