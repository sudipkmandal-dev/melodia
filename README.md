# 🎵 Melodia – Online Music Streaming Platform

**Melodia** is a modern web-based music streaming platform developed using Python and Django. It allows users to explore music, discover trending songs, manage playlists, and enjoy their favourite music through an interactive interface.

## 🚀 Project Overview

Melodia provides a music streaming experience with a user-friendly interface, customer authentication, music library, playlists, notifications, and personalized music sections.

## ✨ Key Features

- **User Authentication** – Secure customer login and registration.
- **Email OTP Verification** – Email-based OTP authentication.
- **Music Library** – Browse and explore available songs.
- **Music Player** – Listen to available music.
- **Search System** – Find songs and music content.
- **Playlists** – Create and manage personal playlists.
- **Favourite Songs** – Save favourite tracks.
- **Recently Played** – Access recently played music.
- **Trending Music** – Discover popular songs.
- **New Releases** – Explore newly added songs.
- **Top Charts** – Discover popular music.
- **Notifications** – Receive updates and clear notifications.
- **Special Offers** – Explore available offers.
- **Admin Dashboard** – Manage music, customers, offers, and platform content.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend Programming |
| Django | Web Framework |
| HTML5 | Website Structure |
| CSS3 | Website Styling |
| JavaScript | Frontend Interactivity |
| SQLite | Database |
| Bootstrap | Responsive UI |
| Pillow | Image Processing |

## 📂 Project Structure

```text
melodia/
│
├── accounts/
├── admin/
├── analytics/
├── content/
├── music/
├── notifications/
├── offers/
├── playlists/
│
├── templates/
├── static/
├── media/
├── manage.py
└── db.sqlite3
```

*Note: The directory structure may vary depending on the current project version.*

## ⚙️ Installation & Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Navigate to the Project

```bash
cd melodia
```

### 3. Install Dependencies

```bash
pip install django pillow
```

Install any additional dependencies listed in your requirements file.

### 4. Apply Database Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Create Superuser

```bash
python manage.py createsuperuser
```

### 6. Run Development Server

```bash
python manage.py runserver
```

Open your browser:

```text
http://127.0.0.1:8000/
```

## 🔐 Security

- Email OTP verification.
- Django authentication and session management.
- Password protection.
- Admin-controlled content management.

## 🎯 Project Objective

The main objective of Melodia is to develop a modern and interactive online music streaming platform that provides users with an organized music discovery and listening experience.

## 👨‍💻 Developer

**Sudip Kumar Mandal**

- GitHub: https://github.com/sudipkmandal-dev
- LinkedIn: https://linkedin.com/in/sudipmandal1234

## 📄 License

This project is developed for educational and portfolio purposes.

---

**Melodia – Your World of Latest Music. 🎧**