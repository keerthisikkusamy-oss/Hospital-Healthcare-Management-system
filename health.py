import mysql.connector

try:
    con = mysql.connector.connect(
        host="localhost",
        user="root",
        password="keerthi07",
        database="hospital_management"
    )

    if con.is_connected():
        print("Hospital Database Connected Successfully!")

except mysql.connector.Error as e:
    print("Connection Error:", e)

finally:
    if 'con' in locals() and con.is_connected():
        con.close()

        import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector


con = mysql.connector.connect(
    host="localhost",
    user="root",
    password="keerthi07",
    database="hospital_management"
)

COLS = ("patient_id", "patient_name", "age", "gender", "dob", "contact_number", "email", "address", "blood_group", "disease", "doctor_name")
        


root = tk.Tk()
root.title("Hospital Healthcare Management System")
root.geometry("1200x700")
root.configure(bg="#EAF2F8")


heading = tk.Label(
    root,
    text="HOSPITAL HEALTHCARE MANAGEMENT SYSTEM",
    font=("Arial", 22, "bold"),
    bg="#17653E",
    fg="purple",
    pady=20
)
heading.pack(fill="x")

welcome = tk.Label(
    root,
    text="Patient Management System",
    font=("Arial", 16, "bold"),
    bg="#0C0D0E",
    fg="#A7B2BF"
)
welcome.pack(pady=30)


def view_patients():
    try:
        con.commit()
        cursor = con.cursor()
        cursor.execute("SELECT * FROM patients order by patient_id + 0 asc")
        cols = [c[0] for c in cursor.description]
        rows = cursor.fetchall()
        cursor.close()
    except mysql.connector.Error as e:
        messagebox.showerror("Database Error", str(e))
        return

    win = tk.Toplevel(root)
    win.title("Patient Records")
    win.geometry("1100x400")

    table_frame = tk.Frame(win)
    table_frame.pack(fill="both", expand=True)

    table = ttk.Treeview(table_frame, columns=cols, show="headings")
    for c in cols:
        table.heading(c, text=c)
        table.column(c, width=100)
    for r in rows:
        table.insert("", "end", values=[str(v) for v in r])

    v_scroll = ttk.Scrollbar(table_frame, orient="vertical", command=table.yview)
    h_scroll = ttk.Scrollbar(win, orient="horizontal", command=table.xview)
    table.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)
    table.grid(row=0, column=0, sticky="nsew")
    v_scroll.grid(row=0, column=1, sticky="ns")
    h_scroll.pack(side="bottom", fill="x")
    table_frame.grid_rowconfigure(0, weight=1)
    table_frame.grid_columnconfigure(0, weight=1)

    if not rows:
        tk.Label(win, text="No patient records found.", fg="red").pack(pady=5)

def form_fields():
    return [name_entry, age_entry, gender_combo, dob_entry, contact_entry,
            email_entry, address_entry, blood_combo, disease_entry, doctor_entry]

def find_patient():
    pid = id_entry.get().strip()
    if not pid:
        messagebox.showerror("Error", "Enter a valid Patient ID")
        return None, None
    try:
        con.commit()
        cur = con.cursor(buffered=True)
        cur.execute(f"SELECT {COLS} FROM patients WHERE patient_id=%s", (pid,))
        row = cur.fetchone()
        cur.close()
    except mysql.connector.Error as e:
        messagebox.showerror("Database Error", str(e))
        return None, None
    if row is None:
        messagebox.showerror("Error", "Patient not found")
    return pid, row

def load_patient():
    pid, row = find_patient()
    if row:
        for w, v in zip(form_fields(), row):
            w.delete(0, "end")
            w.insert(0, "" if v is None else str(v))

def change_db(query, values, msg):
    try:
        cur = con.cursor()
        cur.execute(query, values)
        con.commit()
        cur.close()
        messagebox.showinfo("Success", msg)
        return True
    except mysql.connector.Error as e:
        messagebox.showerror("Database Error", str(e))
        return False

def update_patient():
    pid, row = find_patient()
    if not row:
        return
    values = [w.get().strip() for w in form_fields()]
    if not all(values) or not values[1].isdigit() or int(values[1]) <= 0:
        messagebox.showerror("Error", "Fill all fields with a valid age")
        return
    sets = ", ".join(c + "=%s" for c in COLS.split(", "))
    change_db(f"UPDATE patients SET {sets} WHERE patient_id=%s",
              values + [pid], "Patient Updated")

def delete_patient():
    pid, row = find_patient()
    if row and messagebox.askyesno("Confirm", "Delete this patient?"):
        if change_db("DELETE FROM patients WHERE patient_id=%s", (pid,), "Patient Deleted"):
            clear_form()

def clear_form():
    for w in form_fields() + [id_entry]:
        w.delete(0, "end")
        


def add_patient():
   # patient_id = patient_id_entry.get().strip()
    name = name_entry.get().strip()
    age = age_entry.get().strip()
    gender = gender_combo.get()
    dob = dob_entry.get().strip()
    contact = contact_entry.get().strip()
    email = email_entry.get().strip()
    address = address_entry.get().strip()
    blood = blood_combo.get()
    disease = disease_entry.get().strip()
    doctor = doctor_entry.get().strip()

    if not name or not age or not gender or not dob or not contact:
        messagebox.showerror("Error", "Please fill all required fields!")
        return

    if not age.isdigit() or int(age) <= 0:
        messagebox.showerror("Error", "Enter a valid age!")
        return

    try:
        cursor = con.cursor()


        query = """
        INSERT INTO patients
        (patient_name, age, gender, dob, contact_number, email, address, blood_group, disease, doctor_name)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        values = (
             name, int(age), gender, dob, contact,
            email, address, blood, disease, doctor
        )

        cursor.execute(query, values)
        con.commit()

        messagebox.showinfo("Success", "Patient Added Successfully!")

        cursor.close()

    except mysql.connector.Error as e:
        messagebox.showerror("Database Error", str(e))


def patient_details():
    global name_entry, age_entry, gender_combo, dob_entry, contact_entry
    global email_entry, address_entry, blood_combo, disease_entry, doctor_entry
    global id_entry

    win = tk.Toplevel(root)
    win.title("Patient Details")

    def row(i, text, widget):
        tk.Label(win, text=text).grid(row=i, column=0, padx=10, pady=5, sticky="w")
        widget.grid(row=i, column=1, padx=10, pady=5)
        return widget

    name_entry = row(0, "Name", tk.Entry(win))
    age_entry = row(1, "Age", tk.Entry(win))
    gender_combo = row(2, "Gender", ttk.Combobox(win, values=["Male", "Female", "Other"]))
    dob_entry = row(3, "DOB (YYYY-MM-DD)", tk.Entry(win))
    contact_entry = row(4, "Contact", tk.Entry(win))
    email_entry = row(5, "Email_id", tk.Entry(win))
    address_entry = row(6, "Address", tk.Entry(win))
    blood_combo = row(7, "Blood Group", ttk.Combobox(win, values=["A+", "A-", "B+", "B-", "O+", "O-", "AB+", "AB-"]))
    disease_entry = row(8, "Disease", tk.Entry(win))
    doctor_entry = row(9, "Doctor", tk.Entry(win))

    tk.Button(win, text="Add Patient", command=add_patient).grid(row=10, column=1, pady=10)
    id_entry = row(11, "Patient ID", tk.Entry(win))

    buttons = [("Load", load_patient), ("Update", update_patient),
               ("Delete", delete_patient), ("Clear", clear_form)]
    for i, (text, cmd) in enumerate(buttons, start=12):
        tk.Button(win, text=text, width=12, command=cmd).grid(row=i, column=1, pady=3)
        

add_btn = tk.Button(
    root,
    text="ADD PATIENT",
    font=("Arial", 12, "bold"),
    bg="#173B65",
    fg="white",
    width=20,
    command=patient_details
);
add_btn.pack(pady=15)
tk.Button(root, text="VIEW PATIENTS", font=("Arial", 12, "bold"), bg="#173B65", fg="white", width=20, command=view_patients).pack(pady=15)
root.mainloop()

