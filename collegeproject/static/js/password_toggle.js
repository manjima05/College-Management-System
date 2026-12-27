document.addEventListener("DOMContentLoaded", function () {
  const password = document.querySelector("#id_password");
  const toggle = document.querySelector("#togglePassword");

  if (password && toggle) {
    toggle.addEventListener("click", function () {
      if (password.type === "password") {
        password.type = "text";
        toggle.textContent = "🙈";
      } else {
        password.type = "password";
        toggle.textContent = "👁";
      }
    });
  }
});
