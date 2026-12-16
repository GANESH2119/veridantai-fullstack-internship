from flask import Flask, render_template, jsonify

app = Flask(__name__)

profile = {
    "name": "Ganesh Pudi",
    "role": "Aspiring Full Stack Developer",
    "department": "B.Tech - Computer Science and Engineering (AI & DS)",
    "college": "SITAM",
    "location": "Andhra Pradesh, India",

    "about": (
        "I am a B.Tech student specializing in Artificial Intelligence "
        "and Data Science, with a strong interest in software development "
        "and modern web technologies. I enjoy learning new technologies "
        "and building practical applications that solve real-world problems. "
        "I have experience working with Python, web development technologies "
        "and database concepts. I am continuously improving my technical "
        "knowledge through hands-on projects and practical learning. "
        "My goal is to become a skilled full-stack developer and contribute "
        "to innovative software solutions."
    ),

    "education": [
        {
            "degree": "Bachelor of Technology",
            "specialization": "Computer Science and Engineering - AI & DS",
            "college": "Satya institute of technology and management, Vizianagaram"
        }
    ],

    "skills": [
        "Python",
        "HTML5",
        "CSS3",
        "JavaScript",
        "Flask",
        "SQL",
        "Git & GitHub",
        "REST APIs",
        "Web Development"
    ],

    "interests": [
        "Full Stack Web Development",
        "Artificial Intelligence",
        "Machine Learning",
        "Software Engineering",
        "Problem Solving"
    ],

    "strengths": [
        "Quick Learning",
        "Problem Solving",
        "Adaptability",
        "Team Collaboration",
        "Continuous Learning"
    ],

    "learning_goals": [
        "Improve advanced JavaScript and React.js skills.",
        "Develop strong backend development skills using Python and Flask.",
        "Learn database management and build scalable web applications.",
        "Gain practical experience in real-world software development."
    ],

    "career_goal": (
        "To become a professional software developer, build impactful "
        "applications and continuously grow in the technology industry."
    )
}


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/profile")
def get_profile():
    return jsonify(profile)


if __name__ == "__main__":
    app.run(debug=True)