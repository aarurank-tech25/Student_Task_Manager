# Student Task Manager

## About the Project

Student Task Manager is a web application developed to help students manage their daily tasks easily. Students can create an account, log in, add their tasks, and keep track of their work in one place.

The main idea behind this project is to make task management simple and help students stay organized with their academic activities.

## Features

- User registration and login.
- Add new tasks.
- View all created tasks.
- Edit existing tasks.
- Delete unwanted tasks.
- Mark tasks as Pending or Completed.
- Filter tasks based on their status.
- Separate task details for each user.

## Technologies Used

- Python
- Flask
- SQLite
- HTML
- CSS
- JavaScript
- Docker

## Project Structure

```text
Student-Task-Manager/
│
├── app.py
├── requirements.txt
├── Dockerfile
│
├── database/
│   ├── database.py
│   └── test_database.py
│
├── templates/
│   ├── login.html
│   ├── register.html
│   └── dashboard.html
│
└── static/
    ├── css/
    └── js/
```

## How to Run the Project

**1. Clone the repository**

```bash
git clone https://github.com/aarurank-tech25/sample.git
```

**2. Open the project folder**

```bash
cd sample
```

**3. Install the required packages**

```bash
python -m pip install -r requirements.txt
```

**4. Run the application**

```bash
python app.py
```

**5. Open the application in your browser**

```text
http://127.0.0.1:5000
```

## Run Using Docker

Build the Docker image:

```bash
docker build -t student-task-manager .
```

Run the container:

```bash
docker run -d -p 5000:5000 --name student-task-manager student-task-manager
```

Open `http://localhost:5000` in your browser.

## What I Learned

While working on this project, I learned how to connect a Flask application with an SQLite database, perform CRUD operations, manage user login, and organize a full-stack project. I also got practical experience with GitHub and Docker.

## Future Improvements

In the future, we would like to add task deadlines, reminders, priority settings, and a calendar feature to make the application more useful.

## Project Type

Academic Team Project
