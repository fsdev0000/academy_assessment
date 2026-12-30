import sqlite3


def create_database():
    db = sqlite3.connect(":memory:", check_same_thread=False)
    db.row_factory = sqlite3.Row
    db.executescript("""
        PRAGMA foreign_keys = ON;
        CREATE TABLE teams(id INTEGER PRIMARY KEY, name TEXT NOT NULL);
        CREATE TABLE people(id INTEGER PRIMARY KEY, name TEXT NOT NULL,
            role TEXT NOT NULL, team_id INTEGER NOT NULL REFERENCES teams);
        CREATE TABLE assessments(employee_id INTEGER NOT NULL REFERENCES people,
            name TEXT NOT NULL, completed_on TEXT, status TEXT NOT NULL);
        INSERT INTO teams VALUES (1,'Product Design'), (2,'Engineering');
        INSERT INTO people VALUES
            (1,'Alex Morgan','manager',1), (2,'Sam Chen','manager',2),
            (3,'Maya Patel','employee',1), (4,'James Wilson','employee',1),
            (5,'Sofia Garcia','employee',1), (6,'Noah Brooks','employee',1),
            (7,'Hannah Lee','employee',1), (8,'Ethan Clark','employee',1),
            (9,'Amelia Ross','employee',1), (10,'Leo Park','employee',2);
        INSERT INTO assessments VALUES
            (3,'Accessibility Fundamentals','2026-12-18','Completed'),
            (4,'Data Privacy Essentials','2026-12-17','Completed'),
            (5,'Design Systems','2026-12-16','Completed'),
            (6,'Information Security','2026-12-15','Completed'),
            (7,'User Research Methods','2026-12-12','Completed'),
            (8,'Workplace Communication','2026-12-11','Completed'),
            (9,'Data Privacy Essentials','2026-12-10','Completed'),
            (3,'Design Systems','2026-12-08','Completed'),
            (5,'Research Ethics',NULL,'In progress'),
            (10,'Secure Coding','2026-12-19','Completed');
    """)
    return db


def overview(db, user_id):
    manager = db.execute("""
        SELECT p.name, t.name AS team FROM people p JOIN teams t ON t.id=p.team_id
        WHERE p.id=? AND p.role='manager'
    """, (user_id,)).fetchone()
    if not manager:
        return None
    rows = db.execute("""
        SELECT e.name AS employee, a.name AS assessment,
               a.completed_on AS completedOn, a.status
        FROM people m JOIN people e ON e.team_id=m.team_id
        JOIN assessments a ON a.employee_id=e.id
        WHERE m.id=? AND m.role='manager' AND e.role='employee'
          AND a.status='Completed' AND a.completed_on IS NOT NULL
        ORDER BY a.completed_on DESC, e.name, a.name
    """, (user_id,))
    return {"manager": dict(manager), "assessments": [dict(row) for row in rows]}
