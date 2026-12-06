import sqlite3

def init_db():
    conn = sqlite3.connect('complaints.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS tickets
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                  complaint TEXT, 
                  department TEXT, 
                  priority TEXT, 
                  sentiment TEXT, 
                  status TEXT)''')
    conn.commit()
    conn.close()

def add_ticket(complaint, dept, priority, sentiment):
    conn = sqlite3.connect('complaints.db')
    c = conn.cursor()
    c.execute("INSERT INTO tickets (complaint, department, priority, sentiment, status) VALUES (?, ?, ?, ?, ?)",
              (complaint, dept, priority, sentiment, "Pending"))
    ticket_id = c.lastrowid
    conn.commit()
    conn.close()
    return ticket_id

def get_tickets(department=None):
    conn = sqlite3.connect('complaints.db')
    c = conn.cursor()
    if department and department != "All Departments":
        c.execute("SELECT * FROM tickets WHERE department=?", (department,))
    else:
        c.execute("SELECT * FROM tickets")
    rows = c.fetchall()
    conn.close()
    return rows

def resolve_ticket(ticket_id):
    conn = sqlite3.connect('complaints.db')
    c = conn.cursor()
    c.execute("UPDATE tickets SET status='Resolved' WHERE id=?", (ticket_id,))
    conn.commit()
    conn.close()