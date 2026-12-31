# O'Clock – Discover Your Time

O'Clock is a multi-brand e-commerce website for watches, developed as a college project using Django and PostgreSQL.

The platform aims to provide customers with a simple and elegant online shopping experience where they can explore watches from different brands, browse categories, view product details, manage their shopping cart and place orders.

## Project Overview

- **Project Name:** O'Clock
- **Project Type:** E-Commerce Website
- **Domain:** Watch Retail
- **Backend:** Django
- **Frontend:** HTML, CSS, Bootstrap
- **Database:** PostgreSQL
- **Language:** Python

## Features

### Implemented

- Homepage with featured watches and brands.
- Dynamic product, brand and category data from the database.
- Shop catalogue displaying available products.
- Product filtering by brand, category and price.
- Product sorting by name, price and newest arrivals.
- Product pagination.
- Individual product detail pages.
- Product specifications.
- Customer registration.
- Customer login and logout.
- Basic customer profile page.
- Django Admin integration for managing website data.

### Planned / Under Development

- Brand-specific product catalogue pages.
- Category-specific product catalogue pages.
- Functional Add to Cart.
- Shopping cart management.
- Quantity updates and product removal.
- Checkout and order placement.
- Cash on Delivery payment.
- Khalti payment gateway integration.
- Customer order history.
- Editable customer profile.
- Functional newsletter subscription.
- About Us and Contact Us pages.
- Improved homepage search.
- Responsive design improvements.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Django 6.1.4 | Web framework |
| PostgreSQL | Relational database |
| HTML5 | Page structure |
| CSS3 | Styling |
| Bootstrap 5 | Responsive layout |
| Bootstrap Icons | Icons |
| JavaScript | Frontend interactions |
| Pillow | Image handling |
| Psycopg | PostgreSQL connectivity |
| python-dotenv | Environment variable management |
| Git and GitHub | Version control and collaboration |

## Requirements

Before running the project, install the following:

1. Python 3.12 or a compatible Python version supported by the project's Django and dependencies.
2. PostgreSQL.
3. Git.
4. Visual Studio Code or another code editor.

**Note:** The project was developed using Python 3.14.7 and Django 6.1.4. Use a compatible Python version and install the exact dependencies from `requirements.txt`.

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/purnimapant77/OClock.git
```

Move into the project directory:

```bash
cd OClock
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows PowerShell:

```powershell
.\venv\Scripts\Activate
```

### 3. Install Dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a copy of `.env.example` and rename the copy to `.env`.

Update the values according to your local PostgreSQL setup:

```env
SECRET_KEY=your-own-django-secret-key
DEBUG=True

DB_NAME=oclock_db
DB_USER=your_postgresql_username
DB_PASSWORD=your_postgresql_password
DB_HOST=localhost
DB_PORT=5432
```

**Important:** Never upload your actual `.env` file or private credentials to GitHub.

### 5. Create the PostgreSQL Database

Open PostgreSQL using pgAdmin or the PostgreSQL command-line tool.

Create a database:

```sql
CREATE DATABASE oclock_db;
```

Make sure the database name and credentials match your `.env` configuration.

### 6. Apply Database Migrations

From the project root, execute:

```bash
python manage.py migrate
```

This creates the database tables using the existing Django migrations.

### 7. Create a Superuser

```bash
python manage.py createsuperuser
```

Follow the instructions to create your own admin username and password.

### 8. Run the Development Server

```bash
python manage.py runserver
```

Open the website:

**http://127.0.0.1:8000/**

To access Django Admin:

**http://127.0.0.1:8000/admin/**

## Project Structure

```text
OClock/
│
├── config/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── store/
│   ├── migrations/
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
│
├── templates/
│   ├── base.html
│   └── store/
│       ├── home.html
│       ├── shop.html
│       ├── product_detail.html
│       ├── login.html
│       ├── register.html
│       └── profile.html
│
├── static/
│   ├── css/
│   │   ├── style.css
│   │   ├── shop.css
│   │   └── product_detail.css
│   ├── images/
│   └── js/
│
├── media/
├── .env
├── .env.example
├── .gitignore
├── manage.py
├── requirements.txt
├── seed.py
└── README.md
```

**Note:** The `media/` directory stores uploaded product and other media images. The `seed.py` file is an older sample-data script and is not currently recommended for use because the database records and project models have changed during development.

## Database Models

The project currently includes the following main models:

- **Brand:** Stores watch brand information.
- **Category:** Stores product categories.
- **Product:** Stores watch information, prices, stock, images and specifications.
- **Order:** Stores customer order details.
- **OrderItem:** Stores individual products belonging to an order.
- **Payment:** Stores payment information and payment status.
- **Cart:** Stores a customer's shopping cart.
- **CartItem:** Stores products added to a cart.
- **NewsletterSubscriber:** Stores newsletter subscriber information.

Django's built-in User model is used for customer authentication.

## Git Collaboration Guide

If multiple developers are working on this project, use separate branches to avoid directly changing the main branch.

### 1. Get the Latest Changes

```bash
git checkout main
git pull origin main
```

### 2. Create Your Own Branch

For example:

```bash
git checkout -b feature/brand-catalogue
```

### 3. Add and Commit Your Changes

```bash
git add .
git commit -m "Add brand catalogue functionality"
```

### 4. Push Your Branch

```bash
git push -u origin feature/brand-catalogue
```

### 5. Create a Pull Request

Open the repository on GitHub and create a Pull Request to merge your branch into `main`.

Review and test the changes before merging.

**Important collaboration rules:**

- Do not commit `.env` or virtual environment files.
- Pull the latest changes before starting new work.
- Use separate branches for different features.
- Do not delete or modify existing migrations without discussing it with the team.
- Coordinate database model changes with other developers.
- Each developer should configure their own local PostgreSQL database.

## Running the Project

Whenever you reopen the project, activate the virtual environment:

```powershell
.\venv\Scripts\Activate
```

Then run:

```bash
python manage.py runserver
```

## Project Status

O'Clock is currently under active development. The homepage, shop catalogue, product detail pages and basic customer authentication have been implemented. Shopping cart, checkout, payment integration and additional catalogue features are being developed.

## Contributors

Developed as a college e-commerce project.

- Purnima Pant
- Project collaborators: To be updated

---

**O'Clock – Discover Your Time.**