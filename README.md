# Pharma Link 💊

Pharma Link is a robust Django-based web application designed to streamline operations between pharmaceutical dealers, customers (pharmacies/clinics), and delivery personnel. It serves as a centralized platform to manage medical inventory, process orders, and handle deliveries efficiently.

## 🌟 Key Features

- **Multi-Role Authentication**: Secure login and registration for Dealers, Customers, and Delivery Personnel.
- **Account Approval System**: Admin approval mechanism for specific roles to ensure platform security and authenticity.
- **Inventory Management (`inventory`)**: Comprehensive tools for dealers to manage their pharmaceutical stock and products.
- **Order Processing (`orders`)**: Customers can easily browse medicines, manage their cart, and place orders.
- **Delivery System (`delivery`)**: 
  - **Delivery Dashboard**: Centralized dashboard for delivery agents to view pending and completed deliveries.
  - **Status Updates**: Real-time status updates (Out for Delivery, Delivered) for orders.
  - **Delivery Details**: Dedicated views to see order specifics and customer addresses.
- **Shop Front (`shop`)**: Intuitive interface for customers to explore available products.
- **Role-Based Profiles (`accounts`)**: Distinct profiles tailored for dealers, customers, and delivery agents with relevant details like shop name and contact info.

## 🏗️ Project Structure

The project is modularized into several Django apps to maintain a clean architecture:
- `accounts`: Handles user authentication, registration, and role-based profile management.
- `inventory`: Manages product listings and stock levels.
- `orders`: Manages customer orders and checkout processes.
- `shop`: The storefront for browsing available medicines.
- `dealer`: Specialized portal for dealers to manage their business operations.
- `delivery`: Portal for delivery agents to handle logistics.

## 🚀 Installation & Setup

### Prerequisites
- Python (3.8 or higher recommended)
- pip (Python package manager)

### Step-by-Step Guide

1. **Navigate to the Project Directory**
   ```bash
   cd pharma_link
   ```

2. **Create a Virtual Environment**
   ```bash
   python -m venv venv
   ```

3. **Activate the Virtual Environment**
   - **Windows:**
     ```bash
     venv\Scripts\activate
     ```
   - **Mac/Linux:**
     ```bash
     source venv/bin/activate
     ```

4. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Apply Database Migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

6. **Create a Superuser (Admin)**
   ```bash
   python manage.py createsuperuser
   ```
   *Follow the prompts to set up your admin credentials. You will need admin access to approve pending dealer or delivery accounts.*

7. **Run the Development Server**
   ```bash
   python manage.py runserver
   ```

8. **Access the Application**
   - **Main Web App / Customer Shop**: `http://127.0.0.1:8000/`
   - **Dealer Portal**: `http://127.0.0.1:8000/dealer/`
   - **Delivery Portal**: `http://127.0.0.1:8000/delivery/`
   - **Admin Panel**: `http://127.0.0.1:8000/admin/`

## 🛠️ Technology Stack
- **Backend:** Django (Python)
- **Database:** SQLite3 (Default for development)
- **Frontend:** HTML, CSS, JavaScript (Django Templates)
