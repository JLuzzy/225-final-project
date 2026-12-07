"use strict";

document.querySelectorAll("[data-example]").forEach((button) => {
  button.addEventListener("click", () => {
    document.getElementById("cidr").value = button.dataset.example;
    document.getElementById("subnet-form").requestSubmit();
  });
});
