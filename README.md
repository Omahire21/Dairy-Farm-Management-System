# 🐄 Dairy Farming Management System

A comprehensive, beginner-friendly web application built with **Python (Flask)**, **HTML/CSS**, and **SQLite**. This project is designed for dairy farmers to manage their livestock, production, sales, health records, and employees in a centralized and digital manner.

---

## 🚀 Features

-   **Dashboard**: Get a quick summary of total cows, milk production, and overall revenue.
-   **Cow Management**: Register new cows, view the herd roster, and update or delete records.
-   **Milk Production**: Log daily milk collection from specific cows and track historical yields.
-   **Sales Management**: Record customer sales and automatically calculate revenue.
-   **Health Records**: Track vaccinations, diseases, and treatments for each cow.
-   **Employee Management**: Manage farm staff details, roles, and salaries.
-   **Reporting**: Visualize your farm's performance through modern, interactive charts.
-   **Authentication**: Secure login and registration system with session management.

---

## 🛠️ Technology Stack

-   **Backend**: Python Flask
-   **Database**: SQLite (SQL)
-   **Frontend**: HTML5, CSS3, JavaScript
-   **Visualization**: Chart.js
-   **Styling**: Modern, responsive layout with Google Fonts (Outfit)

---

## 📂 Project Structure

```text
dairy_project/
│
├── app.py              # Main Flask application & DB logic
├── database.db         # SQLite database file (Auto-generated)
├── requirements.txt    # Project dependencies
│
├── templates/          # HTML Templates
│   ├── layout.html     # Base template
│   ├── index.html      # Landing page
│   ├── login.html      # Authentication
│   ├── dashboard.html  # Overview
│   ├── cows.html       # Herd management
│   └── ... (other pages)
│
└── static/             # Static Assets
    └── style.css       # Custom styling
```

---

## ⚙️ How to Run

1.  **Extract/Navigate** to the project folder.
2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
3.  **Run the Application**:
    ```bash
    python app.py
    ```
4.  **Open in Browser**:
    Navigate to `http://127.0.0.1:5000`

---

## 📝 Project Summary & Conclusion

### Description
The **Dairy Farming Management System** addresses the manual record-keeping challenges faced by small to medium-sized dairy farms. By digitizing the operational data—ranging from individual animal health to financial sales—the system provides farmers with actionable insights. The integration of a user-friendly dashboard and automated reporting ensures that farm owners can make data-driven decisions to improve productivity and profitability.

### Conclusion
This project demonstrates the effective application of web technologies in the agricultural sector. During development, a strong emphasis was placed on creating a modular and scalable architecture using Flask and SQLite. The result is a robust system that simplifies complex farming operations into an intuitive digital experience. Future enhancements could include IoT integration for automated milk measurement or AI-driven health predictions based on historical data.

---
**Developed for: BCS/MCA Mini Project Submission**
