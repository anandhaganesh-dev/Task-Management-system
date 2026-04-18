# 🚀 Task Management System (FastAPI)

A full-featured backend system for managing teams, tasks, comments, and notifications with role-based access control.

---

## 🔥 Features

- 🔐 Authentication (JWT-based login/register)
- 👥 Role-Based Access Control (Admin, Manager, Member)
- 🏢 Team Management
- 📌 Task Management (with state transitions)
- 💬 Comments on Tasks
- 🔔 Notifications System
- ✅ Secure APIs with permission checks

---

## 🧠 Tech Stack

- FastAPI
- SQLAlchemy (ORM)
- PostgreSQL 
- Pydantic
- JWT (python-jose)
- Passlib (bcrypt)

---

## 📁 Project Structure
app/
├── models/
├── schemas/
├── routers/
├── services/
├── auth/
├── database.py
├── main.py
---

## ⚙️ Setup Instructions

### 1. Clone Repository

git clone https://github.com/your-username/task-management-api.git
cd task-management-api 

### 2. Create Virtual Environment
python -m venv venv
venv\Scripts\activate   # Windows

### 3. Install Dependencies
pip install -r requirements.txt

### 4. Create .env file
DATABASE_URL=postgresql://username:password@localhost:5432/dbname
SECRET_KEY=your_secret_key
ALGORITHM=HS256

### 5. Run Server
uvicorn app.main:app --reload
📡 API Docs

After running:

👉 Swagger UI:

http://127.0.0.1:8000/docs

🔐 Authentication Flow
Register user → /register
Login → /login
Get token
Use token in headers:
Authorization: Bearer <token>

🧩 Roles & Permissions
Role	Permissions
Admin	Full access
Manager	Manage team tasks
Member	Work on assigned tasks

🔄 Task States
Created → Assigned → In Progress → Completed → Approved

📌 Future Improvements
Audit Logs (task history)
Mark all notifications as read
Task attachments
pytest
Real-time notifications (WebSocket)
Frontend (React)

👨‍💻 Author

Anandhaganesh A
Final Year CSE Student

⭐ If you like this project

Give it a star ⭐ on GitHub!