# Library Management System

Desktop application for managing library operations.

## Technology Stack
- Python 3.x
- CustomTkinter (GUI)
- MySQL (database)
- mysql-connector-python
- reportlab (PDF report export)
- Pillow (images / icons)

## Features
- Secure login with role-based access (Administrator / Librarian)
- Online and offline-aware UI (windows still open when MySQL is down)
- Book inventory management (Add / Edit / Delete / Search)
- Student management
- Issue & Return books (with loan limits)
- Automatic fine calculation on return
- Reports (Inventory, Overdue, Transactions, Student Activity) with PDF export
- User management (Administrator)
- Immutable audit logging (Administrator)
- Database backup (SQL dump)
- Server status indicator and Refresh Status

## Offline / Server-Down Behavior
When the MySQL server is not running:
- The app still starts and allows offline login flow where supported
- Dashboard shows a red **SERVER OFFLINE** banner and status cards show `-`
- **Books, Students, Users, Audit Logs, Return Book, Reports, Issue Book, Settings** still open with full UI
- Data areas show a clear message such as: *Server not running — MySQL is offline. Data cannot be loaded.*
- Action buttons (Add, Edit, Delete, Issue, Return, Export, Backup, etc.) show a **Server Offline** warning when clicked
- After starting MySQL, use **Refresh Status** (Administrator) on the Dashboard, then reopen a section to load live data

## Setup

### 1. Create the MySQL database
Run the script:
```
database/schema_mysql.sql
```
in MySQL Workbench / phpMyAdmin.

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure database connection
Open `config.py` and set your MySQL connection details (`DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`).  
Do not commit real passwords into shared repositories.

### 4. Run the application
```bash
python main.py
```
Or use:
```bash
python start.py
```
Or double-click `Start Library System.bat` on Windows.

## Login
Use the Administrator account created during first setup.  
Change the account password after first login for security.  
Passwords are not documented here.

## Project Structure
```
LibraryManagementSystem/
├── main.py
├── start.py
├── config.py
├── database.py
├── database/
│   └── schema_mysql.sql
├── gui/
│   ├── login.py
│   ├── dashboard.py
│   ├── books.py
│   ├── students.py
│   ├── issue_book.py
│   ├── return_book.py
│   ├── reports.py
│   ├── settings.py
│   ├── users.py
│   ├── audit_logs.py
│   └── window_utils.py
├── services/
│   ├── auth_service.py
│   ├── book_service.py
│   ├── student_service.py
│   ├── transaction_service.py
│   ├── fine_service.py
│   ├── report_service.py
│   ├── user_service.py
│   └── audit_service.py
├── utils/
│   ├── hash_utils.py
│   ├── date_utils.py
│   └── validators.py
├── reports/
├── backups/
├── logs/
├── assets/
├── requirements.txt
├── README.md
└── User_Manual.docx
```

## User Roles
| Feature                | Administrator | Librarian |
|------------------------|---------------|-----------|
| Login                  | Yes           | Yes       |
| Manage Books           | Yes           | Yes       |
| Manage Students        | Yes           | Yes       |
| Issue / Return Books   | Yes           | Yes       |
| View Reports           | Yes           | Yes       |
| Settings & Backup      | Yes           | No        |
| User Management        | Yes           | No        |
| Audit Logs             | Yes           | No        |
| Refresh Server Status  | Yes           | No        |

## Configuration Defaults (config.py)
| Setting              | Default value                          |
|----------------------|----------------------------------------|
| Database name        | library_management                     |
| Loan period          | 30 days                                |
| Daily fine rate      | Rs. 2 per day                          |
| Max books / student  | 6                                      |
| Reports folder       | reports/                               |
| Backups folder       | backups/                               |

Edit `config.py` and restart the app to change permanent settings (fine rate, loan days, etc.).

## Recent Updates
- Offline-safe windows: all main modules open even when MySQL is offline
- Clear “Server not running” messages in data tables / report panels
- Action buttons warn instead of crashing when the server is offline
- Administrator **Users** and **Audit Logs** modules
- PDF export for reports and audit logs (reportlab)
- Dashboard server status card and **Refresh Status**
- Hardened imports so Reports / Audit Logs still open if PDF export is temporarily unavailable

## Troubleshooting
| Problem | Solution |
|---------|----------|
| Server Offline / no data | Start MySQL, then click **Refresh Status** on the Dashboard |
| Cannot import modules | Run `pip install -r requirements.txt` from the project folder |
| Reports / Audit Logs import error | Ensure `services/report_service.py` includes `export_report_to_pdf` |
| Cannot delete book or student | Return all active issues for that record first |
| Issue fails — no copies | Available quantity is 0; return copies or increase quantity |
| `.bat` blocked on Windows | Right-click → Properties → Unblock, or run `python start.py` |

## Documentation
- This README — setup, structure, offline behavior
- `User_Manual.docx` — end-user guide for Administrator and Librarian
