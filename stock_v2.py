import sqlite3
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox

# Conexión a la base de datos
conn = sqlite3.connect("stock.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS articulos (
    codigo TEXT PRIMARY KEY,
    nombre TEXT,
    precio_compra REAL,
    precio_venta REAL,
    cantidad INTEGER
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS ventas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    codigo_articulo TEXT,
    cantidad_vendida INTEGER,
    fecha TEXT,
    precio_unitario REAL,
    total REAL,
    FOREIGN KEY (codigo_articulo) REFERENCES articulos(codigo)
)
""")
conn.commit()

# --- Funciones CRUD Artículos ---
def agregar_articulo():
    codigo = entry_codigo.get()
    nombre = entry_nombre.get()
    precio_compra = float(entry_precio_compra.get())
    precio_venta = float(entry_precio_venta.get())
    cantidad = int(entry_cantidad.get())
    try:
        cursor.execute("INSERT INTO articulos VALUES (?, ?, ?, ?, ?)",
                       (codigo, nombre, precio_compra, precio_venta, cantidad))
        conn.commit()
        messagebox.showinfo("Éxito", "Artículo agregado correctamente.")
        listar_articulos()
    except sqlite3.IntegrityError:
        messagebox.showerror("Error", "El código ya existe.")

def modificar_articulo():
    codigo = entry_codigo.get()
    nombre = entry_nombre.get()
    precio_compra = float(entry_precio_compra.get())
    precio_venta = float(entry_precio_venta.get())
    cantidad = int(entry_cantidad.get())
    cursor.execute("UPDATE articulos SET nombre=?, precio_compra=?, precio_venta=?, cantidad=? WHERE codigo=?",
                   (nombre, precio_compra, precio_venta, cantidad, codigo))
    conn.commit()
    if cursor.rowcount == 0:
        messagebox.showerror("Error", "Artículo no encontrado.")
    else:
        messagebox.showinfo("Éxito", "Artículo modificado correctamente.")
        listar_articulos()

def eliminar_articulo():
    codigo = entry_codigo.get()
    cursor.execute("DELETE FROM articulos WHERE codigo=?", (codigo,))
    conn.commit()
    if cursor.rowcount == 0:
        messagebox.showerror("Error", "Artículo no encontrado.")
    else:
        messagebox.showinfo("Éxito", "Artículo eliminado correctamente.")
        listar_articulos()

def listar_articulos():
    for row in tree_articulos.get_children():
        tree_articulos.delete(row)
    cursor.execute("SELECT * FROM articulos")
    for fila in cursor.fetchall():
        tree_articulos.insert("", tk.END, values=fila)

# --- Funciones Ventas ---
def registrar_venta():
    codigo = entry_codigo_venta.get()
    cantidad_vendida = int(entry_cantidad_venta.get())
    cursor.execute("SELECT cantidad, precio_venta FROM articulos WHERE codigo=?", (codigo,))
    articulo = cursor.fetchone()
    if articulo is None:
        messagebox.showerror("Error", "Artículo no encontrado.")
        return
    stock_actual, precio_unitario = articulo
    if cantidad_vendida > stock_actual:
        messagebox.showerror("Error", "Stock insuficiente.")
        return
    nuevo_stock = stock_actual - cantidad_vendida
    cursor.execute("UPDATE articulos SET cantidad=? WHERE codigo=?", (nuevo_stock, codigo))
    fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    total = cantidad_vendida * precio_unitario
    cursor.execute("INSERT INTO ventas (codigo_articulo, cantidad_vendida, fecha, precio_unitario, total) VALUES (?, ?, ?, ?, ?)",
                   (codigo, cantidad_vendida, fecha, precio_unitario, total))
    conn.commit()
    messagebox.showinfo("Éxito", f"Venta registrada: {cantidad_vendida} unidades, total ${total:.2f}")
    listar_ventas()
    listar_articulos()

def listar_ventas():
    for row in tree_ventas.get_children():
        tree_ventas.delete(row)
    cursor.execute("SELECT * FROM ventas")
    for fila in cursor.fetchall():
        tree_ventas.insert("", tk.END, values=fila)

def eliminar_venta():
    selected = tree_ventas.selection()
    if not selected:
        messagebox.showerror("Error", "Seleccioná una venta para eliminar.")
        return
    venta_id = tree_ventas.item(selected[0])['values'][0]
    cursor.execute("DELETE FROM ventas WHERE id=?", (venta_id,))
    conn.commit()
    messagebox.showinfo("Éxito", "Venta eliminada correctamente.")
    listar_ventas()


# --- Interfaz principal ---
root = tk.Tk()
root.title("Gestión de Stock")

notebook = ttk.Notebook(root)
notebook.pack(fill="both", expand=True)

# --- Pestaña Artículos ---
frame_articulos = ttk.Frame(notebook)
notebook.add(frame_articulos, text="Artículos")

tk.Label(frame_articulos, text="Código").grid(row=0, column=0)
entry_codigo = tk.Entry(frame_articulos)
entry_codigo.grid(row=0, column=1)

tk.Label(frame_articulos, text="Nombre").grid(row=1, column=0)
entry_nombre = tk.Entry(frame_articulos)
entry_nombre.grid(row=1, column=1)

tk.Label(frame_articulos, text="Precio compra").grid(row=2, column=0)
entry_precio_compra = tk.Entry(frame_articulos)
entry_precio_compra.grid(row=2, column=1)

tk.Label(frame_articulos, text="Precio venta").grid(row=3, column=0)
entry_precio_venta = tk.Entry(frame_articulos)
entry_precio_venta.grid(row=3, column=1)

tk.Label(frame_articulos, text="Cantidad").grid(row=4, column=0)
entry_cantidad = tk.Entry(frame_articulos)
entry_cantidad.grid(row=4, column=1)

tk.Button(frame_articulos, text="Agregar", command=agregar_articulo).grid(row=5, column=0, pady=5)
tk.Button(frame_articulos, text="Modificar", command=modificar_articulo).grid(row=5, column=1, pady=5)
tk.Button(frame_articulos, text="Eliminar", command=eliminar_articulo).grid(row=5, column=2, pady=5)
tk.Button(frame_articulos, text="Listar", command=listar_articulos).grid(row=5, column=3, pady=5)

columns_art = ("Código", "Nombre", "Precio compra", "Precio venta", "Cantidad")
tree_articulos = ttk.Treeview(frame_articulos, columns=columns_art, show="headings")
for col in columns_art:
    tree_articulos.heading(col, text=col)
tree_articulos.grid(row=6, column=0, columnspan=4)

# --- Pestaña Ventas ---
frame_ventas = ttk.Frame(notebook)
notebook.add(frame_ventas, text="Ventas")

tk.Label(frame_ventas, text="Código artículo").grid(row=0, column=0)
entry_codigo_venta = tk.Entry(frame_ventas)
entry_codigo_venta.grid(row=0, column=1)

tk.Label(frame_ventas, text="Cantidad vendida").grid(row=1, column=0)
entry_cantidad_venta = tk.Entry(frame_ventas)
entry_cantidad_venta.grid(row=1, column=1)

tk.Button(frame_ventas, text="Registrar venta", command=registrar_venta).grid(row=2, column=0, columnspan=2, pady=5)
tk.Button(frame_ventas, text="Listar ventas", command=listar_ventas).grid(row=3, column=0, columnspan=2, pady=5)
tk.Button(frame_ventas, text="Eliminar venta", command=eliminar_venta).grid(row=4, column=0, columnspan=2, pady=5)

columns_ventas = ("ID", "Código artículo", "Cantidad", "Fecha", "Precio unitario", "Total")
tree_ventas = ttk.Treeview(frame_ventas, columns=columns_ventas, show="headings")
for col in columns_ventas:
    tree_ventas.heading(col, text=col)
tree_ventas.grid(row=5, column=0, columnspan=2)

root.mainloop()
