# Task Management System

A RESTful Task Management API built with Django REST Framework and MongoDB.

This project helps users organize tasks, manage projects, and collaborate with other users through project membership and task assignment.

## Features

### User Accounts
- User registration
- User login with JWT authentication
- View user profile
- Secure password hashing

### Task Management
- Create, view, update, and delete tasks
- Set task status: `todo`, `in-progress`, or `done`
- Set task priority: `low`, `medium`, or `high`
- Set task due dates
- Filter tasks by status and priority
- Sort tasks by creation date or priority
- Assign tasks to project members

### Project Management
- Create, view, update, and delete projects
- Add members to projects
- View projects shared with you
- Access project tasks

### API Documentation
- Interactive API documentation with Swagger UI
- OpenAPI schema

## Technologies Used

- Python
- Django
- Django REST Framework
- MongoDB
- PyMongo
- JWT Authentication
- drf-spectacular

## API Endpoints

### Accounts

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/accounts/register/` | Register a new user |
| POST | `/api/accounts/login/` | Login and receive JWT tokens |
| GET | `/api/accounts/profile/` | View user profile |

### Tasks

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/tasks/` | List tasks |
| POST | `/api/tasks/` | Create a task |
| GET | `/api/tasks/<task_id>/` | Retrieve a task |
| PUT | `/api/tasks/<task_id>/` | Update a task |
| DELETE | `/api/tasks/<task_id>/` | Delete a task |
| GET | `/api/tasks/project/<project_id>/` | List project tasks |

### Projects

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/projects/` | List accessible projects |
| POST | `/api/projects/` | Create a project |
| GET | `/api/projects/<project_id>/` | Retrieve a project |
| PUT | `/api/projects/<project_id>/` | Update a project |
| DELETE | `/api/projects/<project_id>/` | Delete a project |
| POST | `/api/projects/<project_id>/members/` | Add a project member |

## Authentication

Most API endpoints require JWT authentication.

Include the access token in the request header:

`Authorization: Bearer <access_token>`

## Installation & Setup

### 1. Clone the Repository

```bash
git clone <repository-url>
cd TaskManagement
```

### 2. Create a Virtual Environment

```bash
python3 -m venv venv
```

### 3. Activate the Virtual Environment

```bash
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Install and Start MongoDB

Make sure MongoDB is installed and running on your system.

The application connects to MongoDB using:

- Host: `localhost`
- Port: `27017`
- Database: `task_management`

### 6. Run the Development Server

```bash
python manage.py runserver
```

The API will be available at:

`http://127.0.0.1:8000/`

## API Documentation

Swagger UI:

`http://127.0.0.1:8000/api/docs/`

OpenAPI Schema:

`http://127.0.0.1:8000/api/schema/`