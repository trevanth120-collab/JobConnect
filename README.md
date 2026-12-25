# JobConnect – Job Portal Web Application

A full-stack job portal web application built with **Django** that connects job seekers with recruiters. Candidates can explore job opportunities, manage their profiles, upload resumes, and apply for jobs. Recruiters can post job openings and manage applications.

**Live Demo:** https://jobconnect-1tqf.onrender.com

**GitHub Repository:** https://github.com/trevanth120-collab/JobConnect

---

## Screenshots

### 1. Homepage
![JobConnect Homepage](screenshots/homepage.png)

### 2. Candidate Profile
![Candidate Profile](screenshots/candidate-profile.png)

### 3. Recruiter Dashboard
![Recruiter Dashboard](screenshots/recruiter-dashboard.png)

### 4. Applicants Management
![Applicants Management](screenshots/applicants.png)

---

## Features

### Candidate Features
- User registration and login.
- Browse and search job opportunities.
- View job details.
- Apply for jobs.
- Save jobs.
- Manage candidate profile.
- Upload resumes.
- Download and manage uploaded resumes through protected access.
- Password reset functionality.

### Recruiter Features
- Recruiter authentication and role-based access.
- Post new job opportunities.
- Manage posted jobs.
- View applicants for posted jobs.
- Update application statuses:
  - Pending
  - Shortlisted
  - Rejected
  - Selected
- Access applicant resumes through protected download functionality.

### Additional Features
- Role-based permissions.
- Form validation.
- Duplicate application prevention.
- Cloud-based resume storage.
- Production database integration.

---

## Technology Stack

| Category | Technologies |
|---|---|
| Backend | Python, Django |
| Frontend | HTML, CSS, JavaScript |
| Database | TiDB (MySQL compatible) |
| File Storage | Cloudinary |
| Deployment | Render |
| Version Control | Git, GitHub |
| Static Files | WhiteNoise |

---

## Application Architecture

1. Users interact with the frontend through their browser.
2. Django handles authentication, business logic, and application requests.
3. TiDB stores user, job, profile, and application information.
4. Cloudinary stores uploaded resume files.
5. Render hosts the production application.

---

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/trevanth120-collab/JobConnect.git
cd JobConnect
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root and configure the required Django, database, Cloudinary, and email settings.

Never commit your `.env` file or API credentials to GitHub.

### 5. Run database migrations

```bash
python manage.py migrate
```

### 6. Start the development server

```bash
python manage.py runserver
```

Open:

http://127.0.0.1:8000/

---

## Deployment

The application is deployed using Render.

- Application hosting: Render
- Production database: TiDB
- Resume storage: Cloudinary
- Static file handling: WhiteNoise

---

## Future Improvements

- Advanced job filtering and recommendations.
- Email notifications for application updates.
- Improved recruiter analytics dashboard.
- Automated testing.
- Enhanced UI and mobile responsiveness.

---

## Author

**Revanth**

B.Tech – Information Technology

GitHub: https://github.com/trevanth120-collab

---

*JobConnect is a portfolio project developed to demonstrate full-stack web development, database integration, authentication, cloud file storage, and application deployment.*