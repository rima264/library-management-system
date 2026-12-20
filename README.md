# Library Management System

A desktop application (Python + Tkinter + MySQL) for managing a small library: books, members and loans.
Built as a Software Engineering project to practise **Data Structures, OOP, MVC architecture, Design Patterns,
UML, clean code and Git**.

## Features

- **Full CRUD** for books, members and loans (add / view / update / delete)
- **Borrow & return** books - stock is updated automatically, **late fines** are calculated (5 per late day)
- **Search** (live filter), **sort** (click a column heading), **CSV export**
- **Undo** the last change (stack-based, works for books, members and loans)
- **Validation** of every input (empty title, negative quantity, bad e-mail, wrong date format...)
- Friendly error messages instead of crashes (duplicate ISBN, deleting a book that is on loan, DB down...)
- 19 automated tests (models, repositories, controller)

## Screenshots

| Books | Loans |
|---|---|
| ![Books](docs/screenshots/01_books_tab.png) | ![Loans](docs/screenshots/05_loans_tab.png) |
| ![Select & edit](docs/screenshots/02_books_select_edit.png) | ![Members](docs/screenshots/04_members_tab.png) |

## Architecture

**MVC (Model - View - Controller)** with a data-access layer:

```
views/         (View)        Tkinter windows - NO SQL, NO business rules
controllers/   (Controller)  business logic, validation flow, caches, undo stack
models/        (Model)       Book, Member, Loan - data + their own rules
repositories/  (Data access) ALL SQL lives here (Repository pattern)
database/      connection (Singleton) + schema.sql
utils/         validators, undo stack, custom exceptions
```

### Design patterns used (in the real code)

| Pattern | Where | Why |
|---|---|---|
| **Repository** | `repositories/` | Controller never sees SQL; MySQL could be replaced by changing only this layer |
| **Singleton** | `database/connection.py` | One shared database connection for the whole app |
| **Observer** | `LibraryController.subscribe()` / `MainWindow.refresh_all()` | Every tab refreshes automatically when data changes |

### Data structures

| Structure | Where | Why |
|---|---|---|
| **List** | repository results, table rows, `UndoStack` storage | ordered collection of records |
| **Dictionary** | `LibraryController._books / _members`, combobox choices | O(1) lookup by id |
| **Stack (LIFO)** | `utils/undo_stack.py` | the last change must be undone first |

### OOP

- **Encapsulation** - private attributes (`_title`) + validating `@property` setters
- **Abstraction** - `BaseRepository` and `CrudTab` are abstract classes (`ABC`)
- **Inheritance** - `Book/Member/Loan(BaseModel)`, `Book/Member/LoanRepository(BaseRepository)`, `BooksTab/MembersTab(CrudTab)`
- **Polymorphism** - the controller treats every repository through the same 5-method interface

## UML

All diagrams are in [`docs/uml`](docs/uml):

- Use case diagram - `use_case_diagram.png`
- Class diagram - `class_diagram.png` (source: `class_diagram.dot`)
- Sequence diagram (Add Book) - `sequence_add_book.png`

## How to run

**Requirements:** Python 3.10+ (with Tkinter) and MySQL 8 (or MariaDB).

```bash
# 1. get the code
git clone <your-repository-url>
cd library_system

# 2. create a virtual environment and install packages
python -m venv venv
venv\Scripts\activate            # Windows   (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt

# 3. configure the database connection
copy .env.example .env           # Mac/Linux: cp .env.example .env
#    then open .env and write your MySQL password

# 4. create the database and tables
python -m database.setup         # or: mysql -u root -p < database/schema.sql

# 5. start the application
python main.py
```

## Database

Three tables (3rd normal form): `books`, `members`, `loans` (loans reference books and members with foreign keys,
`ON DELETE RESTRICT`). Full script: [`database/schema.sql`](database/schema.sql).

```
books(book_id PK, title, author, isbn UNIQUE, year, quantity)
members(member_id PK, name, email, phone, member_type)
loans(loan_id PK, book_id FK, member_id FK, date_borrowed, date_due, returned, date_returned)
```

## Tests

Tests use a separate database (`library_test`, created automatically) so your real data is never touched:

```bash
python -m unittest discover -s tests -t . -v
```

## Project structure

```
library_system/
├── main.py
├── controllers/library_controller.py
├── models/            base_model.py, book.py, member.py, loan.py
├── repositories/      base_repository.py, book_/member_/loan_repository.py
├── views/             main_window.py, crud_tab.py, loans_tab.py, widgets.py
├── database/          connection.py, setup.py, schema.sql
├── utils/             validators.py, undo_stack.py, exceptions.py
├── tests/             test_library.py
├── docs/              uml/, screenshots/, report
├── .env.example  requirements.txt  .gitignore
└── README.md
```
