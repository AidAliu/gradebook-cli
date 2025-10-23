# Gradebook (CLI)

A tiny JSON-backed gradebook with a friendly CLI for adding students/courses, enrolling, grading, listing, and computing averages/GPA.

## Requirements
- Python 3.12+
- Windows PowerShell (commands below use PS syntax)

## Project structure
```
project/
├─ gradebook/
│  ├─ __init__.py
│  ├─ models.py
│  ├─ service.py
│  ├─ storage.py
│  ├─ validators.py
│  └─ logging_config.py
├─ scripts/
│  └─ seed.py
├─ tests/
│  └─ test_service.py
└─ main.py
```

## Setup

```powershell
# from project root
py -3.12 -m venv .venv
.\.venv\Scripts\Activate
python -m pip install --upgrade pip
```

## Seed sample data

```powershell
python -m scripts.seed --reset
# or custom location
python -m scripts.seed --reset --path .\data\gradebook.json
```

Expected:
```
✅ Seed complete.
 Students:    3
 Courses:     2
 Enrollments: 4
```

## CLI usage

```powershell
python main.py -h
```

### Add a student
```powershell
python main.py add-student --name "Alice"
# ✅ Student Alice added
```

### Add a course
```powershell
python main.py add-course --code CS101 --title "Intro to CS"
# ✅ Course CS101 - Intro to CS added
```

### Enroll
```powershell
python main.py enroll --student-id 1 --course CS101
# ✅ Student with ID 1 added to CS101
```

### Add a grade
```powershell
python main.py add-grade --student-id 1 --course CS101 --grade 95
# ✅ Student with ID 1 was graded 95 on the course CS101
```

### List
```powershell
python main.py list students --sort name
python main.py list courses  --sort code
python main.py list enrollments --sort student
```

### Average & GPA
```powershell
python main.py avg --student-id 1 --course CS101
# 📊 Student 1 average in CS101: 92.50

python main.py gpa --student-id 1
# 🎓 Student 1 GPA: 90.75
```

## Input validation

User inputs are validated via `gradebook/validators.py` (e.g., grade 0–100, course code format, non-empty names). Errors are shown as friendly messages:
```
❌ Grade must be an integer between 0 and 100.
```

## Logging

Logs go to `logs/app.log` (INFO/ERROR).  
- CLI logs command usage, success, errors.  
- Storage logs load/save events.

## Tests

```powershell
python -m unittest -v
# or
python -m unittest discover -s tests -p "test_*.py" -v
```

Expected:
```
Ran 4 tests ... OK
```

## Design decisions & limitations

- **JSON storage**: simple and human-readable; not safe for concurrent writes; not for large data.
- **Service layer**: business logic lives in `service.py`; CLI is thin.
- **Validation at the edge**: small helpers for clear errors.
- **Unweighted GPA**: average of course averages; no credits/weights.
- **Missing features**: no updates/deletes; no auth; single-user/single-file model.
