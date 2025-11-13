#  JobPortal – Easy Setup Guide

This is a **Job Portal Website** made using **Python (Django)**.  
It helps **Job Seekers** find jobs and **Employers** post job openings.

---

##  What This Website Can Do

Two types of users:
- **Job Seekers** – can register, create a profile, and apply for jobs.  
- **Employers** – can register, post jobs, and view applicants.

Other features:
- Login and Logout system  
- Profile editing  
- Add company logos, resumes, and skills  
- Save and apply for jobs  
- Admin panel for total control

---

## Files Included

| File Type | Example File | What It Does |
|------------|---------------|--------------|
| Python (.py) | `views.py`, `models.py`, `urls.py` | Main logic of the website |
| HTML (.html) | `home.html`, `login.html`, `jobs/list.html` | Frontend pages users see |
| Database | `settings.py` | Uses **MySQL** to store all data |
| Media | `/media/` | Stores uploaded resumes and company logos |
| Static | `/static/` | Stores CSS, JS, and image files |

---

## Software Needed (Before You Start)

You must install these on your computer first:
- **Python 3.8 or newer**
- **pip** (Python package installer)
- **MySQL Server**

---

##  Step-by-Step Setup (With Screenshots)

###  Step 1: Get the Files
1. Download the project ZIP.
2. Unzip it into a folder (example: `jobportal_project`).

![Download and Unzip](screenshots\Unzip.png)

---

###  Step 2: Open Terminal or Command Prompt
Go to your project folder:
```bash
cd jobportal_project
```
![Open Terminal](screenshots\Terminal.png)

---

###  Step 3: Create a Virtual Environment
```bash
python -m venv venv
```
![Create Virtual Environment](screenshots\Environment.png)

---

### Step 4: Activate the Environment
- **Windows:**  
  ```bash
  venv\Scripts\activate
  ```
- **macOS/Linux:**  
  ```bash
  source venv/bin/activate
  ```

![Activate Virtual Environment](screenshots\Activate.png)

---

### Step 5: Install Required Packages
```bash
pip install -r requirements.txt
```
![Install Dependencies](screenshots\Install.png)

---

###  Step 6: Set Up MySQL Database
1. Open MySQL and log in:
   ```bash
   mysql -u root -p
   ```
2. Create a new database:
   ```sql
   CREATE DATABASE jobsite_db;
   ```
3. Exit MySQL.

💡 If your MySQL username or password is different,  
edit the `settings.py` file and update the `DATABASES` section.

![Database Setup](screenshots\Database.png)

---

##  Step 7: Run the Project

1. Run database migrations:
   ```bash
   python manage.py makemigrations core
   python manage.py migrate
   ```

2. Create an admin user:
   ```bash
   python manage.py createsuperuser
   ```

3. Start the Django development server:
   ```bash
   python manage.py runserver
   ```

4. Open your web browser and go to:
   ```
   http://127.0.0.1:8000/
   ```
5. For the admin panel:
   ```
   http://127.0.0.1:8000/admin/
   ```

![Run the Project](screenshots\Runserver.png)
