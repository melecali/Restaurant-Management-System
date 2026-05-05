import sqlite3
import tkinter as tk
from tkinter import messagebox

# Conectarea la baza de date SQLite
conn = sqlite3.connect('restaurant.db')
c = conn.cursor()

# Verificarea și actualizarea tabelelor existente
c.execute("PRAGMA table_info(meniu)")
columns = [column[1] for column in c.fetchall()]
if 'tip' not in columns:
    c.execute("ALTER TABLE meniu ADD COLUMN tip TEXT")

c.execute("PRAGMA table_info(comenzi)")
columns = [column[1] for column in c.fetchall()]
if 'cantitate' not in columns:
    c.execute("ALTER TABLE comenzi ADD COLUMN cantitate INTEGER")
conn.commit()

# Crearea tabelelor pentru clienti, meniu și comenzi
c.execute('''CREATE TABLE IF NOT EXISTS clienti (id INTEGER PRIMARY KEY, nume TEXT)''')
c.execute('''CREATE TABLE IF NOT EXISTS meniu (id INTEGER PRIMARY KEY, nume TEXT, pret REAL, tip TEXT)''')
c.execute('''CREATE TABLE IF NOT EXISTS comenzi (id INTEGER PRIMARY KEY, client_id INTEGER, meniu_id INTEGER, cantitate INTEGER)''')
conn.commit()

# Functii pentru interfata grafica
def adauga_client():
    nume = client_entry.get()
    if nume:
        c.execute("INSERT INTO clienti (nume) VALUES (?)", (nume,))
        conn.commit()
        messagebox.showinfo("Succes", "Client adaugat!")
    else:
        messagebox.showerror("Eroare", "Numele clientului nu poate fi gol!")

def adauga_meniu():
    nume = meniu_entry.get()
    pret = pret_entry.get()
    tip = tip_var.get()
    if nume and pret and tip:
        try:
            pret = float(pret)
            c.execute("INSERT INTO meniu (nume, pret, tip) VALUES (?, ?, ?)", (nume, pret, tip))
            conn.commit()
            messagebox.showinfo("Succes", "Element adaugat in meniu!")
        except ValueError:
            messagebox.showerror("Eroare", "Pretul trebuie sa fie un numar!")
    else:
        messagebox.showerror("Eroare", "Completati toate campurile!")

def adauga_comanda():
    client_nume = client_nume_entry.get()
    c.execute("SELECT id FROM clienti WHERE nume=?", (client_nume,))
    client_id = c.fetchone()
    if client_id:
        for item, var in selected_items.items():
            if var.get() == 1:
                cantitate = cantitate_entries[item].get()
                if not cantitate:
                    cantitate = 1
                else:
                    cantitate = int(cantitate)
                c.execute("SELECT id FROM meniu WHERE nume=?", (item,))
                meniu_id = c.fetchone()
                if meniu_id:
                    c.execute("INSERT INTO comenzi (client_id, meniu_id, cantitate) VALUES (?, ?, ?)", (client_id[0], meniu_id[0], cantitate))
        conn.commit()
        afisare_bon(client_id[0])
    else:
        messagebox.showerror("Eroare", "Numele clientului este invalid!")

def afisare_bon(client_id):
    c.execute('''
        SELECT meniu.nume, meniu.pret, comenzi.cantitate
        FROM comenzi 
        JOIN meniu ON comenzi.meniu_id = meniu.id 
        WHERE comenzi.client_id = ?
    ''', (client_id,))
    items = c.fetchall()
    total = sum(item[1] * item[2] for item in items)
    
    bon_text = "Bon pentru client:\n\n"
    for item in items:
        bon_text += f"{item[0]} (x{item[2]}): {item[1] * item[2]} RON\n"
    bon_text += f"\nTotal: {total} RON"
    
    bon_label.config(text=bon_text)

# Crearea ferestrei principale
root = tk.Tk()
root.title("Sistem de Gestionare a Restaurantului")
root.geometry("600x600")

# Crearea interfetei pentru clienti
client_frame = tk.Frame(root)
client_frame.pack(pady=10)

client_label = tk.Label(client_frame, text="Nume Client")
client_label.grid(row=0, column=0)
client_entry = tk.Entry(client_frame)
client_entry.grid(row=0, column=1)
client_button = tk.Button(client_frame, text="Adauga Client", command=adauga_client)
client_button.grid(row=0, column=2)

# Crearea interfetei pentru meniu
meniu_frame = tk.Frame(root)
meniu_frame.pack(pady=10)

meniu_label = tk.Label(meniu_frame, text="Produs")
meniu_label.grid(row=0, column=0)
meniu_entry = tk.Entry(meniu_frame)
meniu_entry.grid(row=0, column=1)
pret_label = tk.Label(meniu_frame, text="Pret")
pret_label.grid(row=1, column=0)
pret_entry = tk.Entry(meniu_frame)
pret_entry.grid(row=1, column=1)
tip_var = tk.StringVar()
tk.Radiobutton(meniu_frame, text="Mancare", variable=tip_var, value="mancare").grid(row=2, column=0)
tk.Radiobutton(meniu_frame, text="Bautura", variable=tip_var, value="bautura").grid(row=2, column=1)
meniu_button = tk.Button(meniu_frame, text="Adauga in Meniu", command=adauga_meniu)
meniu_button.grid(row=3, columnspan=2)

# Crearea interfetei pentru comenzi
comanda_frame = tk.Frame(root)
comanda_frame.pack(pady=10)

client_nume_label = tk.Label(comanda_frame, text="Nume Client")
client_nume_label.grid(row=0, column=0)
client_nume_entry = tk.Entry(comanda_frame)
client_nume_entry.grid(row=0, column=1)

mancare_label = tk.Label(comanda_frame, text="Mancare")
mancare_label.grid(row=1, column=0)
bautura_label = tk.Label(comanda_frame, text="Bautura")
bautura_label.grid(row=1, column=1)

mancare_items = ["Burger", "Pizza", "Sandwich", "Pasta", "Fries", "Nachos", "Soup", "Salad"]
bautura_items = ["Coffee", "Tea", "Mojito", "Shake", "Lemonade", "Coke", "Soda", "Juice"]
selected_items = {}

mancare_vars = [tk.IntVar() for _ in mancare_items]
bautura_vars = [tk.IntVar() for _ in bautura_items]
cantitate_entries = {}

for i, item in enumerate(mancare_items):
    var = tk.IntVar()
    tk.Checkbutton(comanda_frame, text=item, variable=var).grid(row=i+2, column=0, sticky="w")
    cant_entry = tk.Entry(comanda_frame, width=5)
    cant_entry.grid(row=i+2, column=1)
    selected_items[item] = var
    cantitate_entries[item] = cant_entry

for i, item in enumerate(bautura_items):
    var = tk.IntVar()
    tk.Checkbutton(comanda_frame, text=item, variable=var).grid(row=i+2, column=2, sticky="w")
    cant_entry = tk.Entry(comanda_frame, width=5)
    cant_entry.grid(row=i+2, column=3)
    selected_items[item] = var
    cantitate_entries[item] = cant_entry

def adauga_comanda():
    client_nume = client_nume_entry.get()
    c.execute("SELECT id FROM clienti WHERE nume=?", (client_nume,))
    client_id = c.fetchone()
    if client_id:
        for item, var in selected_items.items():
            if var.get() == 1:
                cantitate = cantitate_entries[item].get()
                if not cantitate:
                    cantitate = 1
                else:
                    cantitate = int(cantitate)
                c.execute("SELECT id FROM meniu WHERE nume=?", (item,))
                meniu_id = c.fetchone()
                if meniu_id:
                    c.execute("INSERT INTO comenzi (client_id, meniu_id, cantitate) VALUES (?, ?, ?)", (client_id[0], meniu_id[0], cantitate))
        conn.commit()
        afisare_bon(client_id[0])
    else:
        messagebox.showerror("Eroare", "Numele clientului este invalid!")

comanda_button = tk.Button(comanda_frame, text="Adauga Comanda", command=adauga_comanda)
comanda_button.grid(row=len(mancare_items)+2, columnspan=4)

# Afișarea bonului
bon_frame = tk.Frame(root)
bon_frame.pack(pady=10)
bon_label = tk.Label(bon_frame, text="", justify="left")
bon_label.pack()

# Rulare interfata grafica
root.mainloop()

# Inchiderea conexiunii la baza de date
conn.close()
