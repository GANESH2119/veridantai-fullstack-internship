document.addEventListener("DOMContentLoaded", function () {

    // Highlight active navigation item
    const currentHash = window.location.hash;

    document.querySelectorAll(".nav-item").forEach(link => {
        link.addEventListener("click", function () {
            document.querySelectorAll(".nav-item").forEach(item => {
                item.classList.remove("active");
            });

            this.classList.add("active");
        });
    });

    // Smooth scrolling for dashboard navigation
    document.querySelectorAll('a[href*="#"]').forEach(link => {
        link.addEventListener("click", function (event) {
            const targetId = this.getAttribute("href").split("#")[1];
            const target = document.getElementById(targetId);

            if (target) {
                event.preventDefault();
                target.scrollIntoView({
                    behavior: "smooth",
                    block: "start"
                });

                history.replaceState(null, "", "#" + targetId);
            }
        });
    });

    // Confirm logout
    document.querySelectorAll(".logout-form").forEach(form => {
        form.addEventListener("submit", function (event) {
            const confirmed = confirm("Are you sure you want to logout?");

            if (!confirmed) {
                event.preventDefault();
            }
        });
    });

    // Confirm student deletion
    document.querySelectorAll('form[action*="delete"]').forEach(form => {
        form.addEventListener("submit", function (event) {
            const confirmed = confirm("Are you sure you want to delete this student?");

            if (!confirmed) {
                event.preventDefault();
            }
        });
    });

    // Current date display
    const dateElements = document.querySelectorAll(".date-display");

    dateElements.forEach(element => {
        if (!element.textContent.trim()) {
            element.textContent = new Date().toLocaleDateString("en-IN", {
                day: "2-digit",
                month: "short",
                year: "numeric"
            });
        }
    });

});