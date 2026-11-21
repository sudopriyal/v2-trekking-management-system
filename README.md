# Trekking Management System

A role-based web application built using Flask and Vue.js that allows administrators, staff, and trekkers to efficiently manage treks, bookings, and participant records.

# Live Demo
Link: [Priyal Patel - Trekking Management System © 2026](https://v2-trekking-management-system.netlify.app/)
(Celery Worker not integrated)

## Technologies Used

- Flask
- Flask-SQLAlchemy
- SQLite
- HTML
- CSS
- Bootstrap
- JavaScript
- Vue.js
- Redis
- Celery
- Flask-Mail
- python-dotenv

## Installation

1. Clone the repository.

```bash
git clone https://github.com/24f2005691/v2-trekking-management-system
cd v2-trekking-management-system
```

2. Install the required packages.

```bash
pip install -r requirements.txt
```

3. Start Redis (WSL).

```bash
sudo service redis-server start
```

4. Check Redis. (WSL)

```bash
redis-cli ping
```

5. Start the backend server.

```bash
cd backend
python app.py
```

6. Start the frontend server in a separate terminal.

```bash
cd frontend
npm install
npm run dev
```

7. Start the Celery worker in a separate terminal.

```bash
cd backend
celery -A celery_app:celery worker --pool=solo --loglevel=info
```

8. Open the frontend URL displayed by Vite in your browser.

## Project Structure

```text
├── backend/
│   ├── models/
│   ├── routes/
│   ├── tasks/
│   ├── utils/
│   ├── app.py
│   ├── celery_app.py
│   ├── config.py
│   └── requirements.txt
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├─ assets/
│   │   ├─ components/
│   │   ├─ router/ index.js
│   │   └── views/ {Auth, Admin, Staff, Trekker}
│   ├── package.json
│   ├── index.html
│   └── vite.config.js
├── README.md
└── LICENSE.md
```

**Priyal**
