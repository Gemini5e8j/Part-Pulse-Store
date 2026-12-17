# Online PartPulse System — Full-Stack Automotive Parts Platform

Developed by **Abdul Hadi (BSEE26094)**  
Contact: `Bsee260@gmail.com` | `+92 3366599813`

## Project Structure
```text
partpulse-fullstack/
├── app.py              # Flask backend, SQLite DB, Auth, REST APIs & Email Alerts
├── requirements.txt    # Python packages for local & Render deployment
├── .env.example        # Environment variable template (never commit real passwords)
├── .gitignore          # Keeps database & secrets off GitHub
├── Procfile            # Tells Render how to start the server
├── README.md           # Project Planning, System Design, API Docs & Viva Guide
└── public/
    └── index.html      # Your PartPulse frontend (connected to /api)
```

## 1. Project Planning (20%)
- **Problem:** Vehicle owners struggle to find verified 70cc–1300cc+ OEM spare parts across fragmented markets.
- **Solution:** Centralized 2-Wheeler & 4-Wheeler e-commerce platform with specs, cart, checkout, branch pickup, live order alerts (`ah3627082@gmail.com`), and role-protected admin price/inventory management.

## 2. System Design (10%)
- **Frontend:** Responsive Monochrome HTML/CSS/JS SPA (`public/index.html`)
- **Backend:** Python Flask REST API (`app.py`)
- **Database:** SQLite (`users`, `products`, `orders`, `order_items`, `notifications`)
- **Auth & Security:** Werkzeug password hashing + session-based `member` and `admin` authorization.

## 3. REST API Endpoints
| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/products` | Public | Fetch full automotive parts catalog |
| `POST` | `/api/auth/signup` | Public | Register a new customer account |
| `POST` | `/api/auth/login` | Public | Authenticate customer session |
| `POST` | `/api/orders` | Member | Create order, deduct stock & notify authenticator |
| `GET` | `/api/orders/mine` | Member | View logged-in customer's orders |
| `POST` | `/api/admin/login` | Owner | Authenticate administrator session |
| `PATCH` | `/api/admin/products/:id/price` | Admin | Update product price in database |
| `POST` | `/api/admin/products` | Admin | Add new product to database |
| `DELETE` | `/api/admin/products/:id` | Admin | Delete product from database |

## 4. Run Locally
```bash
pip install -r requirements.txt
python app.py
# Open http://localhost:5000
```

## 5. Deploy Live on Render
1. Push this folder to GitHub.
2. Go to https://render.com → **New Web Service** → connect your GitHub repo.
3. Build Command: `pip install -r requirements.txt`
4. Start Command: `gunicorn app:app`
5. Add Environment Variables from `.env.example`.
