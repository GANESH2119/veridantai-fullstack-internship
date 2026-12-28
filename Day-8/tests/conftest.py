import os

# Configure test database before importing the Flask application.
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["SECRET_KEY"] = "test-secret-key"
os.environ["TESTING"] = "true"