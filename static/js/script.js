// =========================================
// ARIES - Astronomical Archival System
// script.js
// =========================================

// Welcome message
console.log("Welcome to ARIES - Astronomical Archival System");

// Confirmation before submitting the upload form
document.addEventListener("DOMContentLoaded", function () {

    const form = document.querySelector("form");

    if (form) {

        form.addEventListener("submit", function () {

            alert("Observation submitted successfully!");

        });

    }

});

// Highlight active navigation link
document.addEventListener("DOMContentLoaded", function () {

    const links = document.querySelectorAll("nav a");

    links.forEach(link => {

        if (link.href === window.location.href) {

            link.style.color = "#00d4ff";

        }

    });

});