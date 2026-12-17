async function loadProfile() {

    try {

        const response = await fetch("/api/profile");

        if (!response.ok) {
            throw new Error("Unable to fetch profile");
        }

        const profile = await response.json();

        // Personal Details

        document.getElementById("name").textContent =
            profile.name;

        document.getElementById("card-name").textContent =
            profile.name;

        document.getElementById("role").textContent =
            profile.role;

        document.getElementById("department").textContent =
            profile.department;

        document.getElementById("location").textContent =
            profile.location;

        // About Me

        document.getElementById("about-text").textContent =
            profile.about;

        document.getElementById("about-detail").textContent =
            profile.about;

        // Interests

        displayCards("interests", profile.interests);

        // Strengths

        displayCards("strengths", profile.strengths);

        // Technical Skills

        displayCards("skills-container", profile.skills);

        // Education

        const educationContainer =
            document.getElementById("education-details");

        educationContainer.innerHTML = "";

        profile.education.forEach(item => {

            const card = document.createElement("div");

            card.className = "education-item";

            const degree = document.createElement("h3");
            degree.textContent = item.degree;

            const specialization = document.createElement("p");
            specialization.textContent = item.specialization;

            const college = document.createElement("p");
            college.textContent = item.college;

            card.append(degree, specialization, college);

            educationContainer.appendChild(card);

        });

        // Learning Goals

        const goalsContainer =
            document.getElementById("goals-container");

        goalsContainer.innerHTML = "";

        profile.learning_goals.forEach((goal, index) => {

            const card = document.createElement("div");

            card.className = "goal-card";

            const number = document.createElement("span");
            number.textContent = "0" + (index + 1);

            const description = document.createElement("p");
            description.textContent = goal;

            card.append(number, description);

            goalsContainer.appendChild(card);

        });

        // Career Objective

        document.getElementById("career-goal").textContent =
            profile.career_goal;

        console.log("Profile loaded successfully!");

    }

    catch (error) {

        console.error("Profile Error:", error);

        document.getElementById("name").textContent =
            "Unable to load profile";

        document.getElementById("about-text").textContent =
            "Please check the Flask server.";

    }

}


// Reusable function to display cards

function displayCards(containerId, items) {

    const container = document.getElementById(containerId);

    container.innerHTML = "";

    items.forEach(item => {

        const card = document.createElement("div");

        card.className = "skill-card";

        card.textContent = item;

        container.appendChild(card);

    });

}


document.addEventListener("DOMContentLoaded", loadProfile);