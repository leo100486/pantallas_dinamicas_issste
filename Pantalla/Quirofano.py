import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import json
import os
from screeninfo import get_monitors

class QuirofanoApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.withdraw()

        # Detectar monitores
        monitores = get_monitors()
        self.monitor_principal = monitores[0]
        self.monitor_apoyo = monitores[1] if len(monitores) > 1 else monitores[0]

       # Cargar logo una vez
        self.cargar_logo()

        # Archivos JSON
        self.json_file = "medicos.json"
        self.quirofanos_file = "quirofanos.json"
        self.especialidades_file = "especialidades_q.json"

        # Cargar datos
        self.medicos_disponibles = self.load_medicos()
        self.especialidades = self.load_especialidades()
        self.quirofanos = self.load_quirofanos()

        # Crear ventana de vistas (solo una, fija en monitor de apoyo)
        self.view_window = self.create_view_window("QUIRÓFANOS DISPONIBLES")

        # Abrir editor central
        self.open_edit_window()

        self.root.mainloop()
    
    def cargar_logo(self):
        try:
            ruta_base = os.path.dirname(os.path.abspath(__file__))
            ruta_imagen = os.path.join(ruta_base, "Images", "issste-seeklogo.png")

            if not os.path.exists(ruta_imagen):
               print("⚠️ No se encontró la imagen en:", ruta_imagen)
               self.logo_photo = None
               return

            imagen = Image.open(ruta_imagen)
            imagen = imagen.resize((100, 100))
            self.logo_photo = ImageTk.PhotoImage(imagen)
            print("✅ Imagen cargada correctamente:", ruta_imagen)

        except Exception as e:
            print("❌ Error al cargar la imagen:", e)
            self.logo_photo = None
    

    # =========================
    # MÉDICOS JSON
    # =========================
    def load_medicos(self):
        if os.path.exists(self.json_file):
            with open(self.json_file, "r", encoding="utf-8") as f:
                return json.load(f)
        else:
            lista_inicial = [
                "Dr. Pérez", "Dra. Morales", "Dr. Hernández",
                "Dra. Torres", "Dr. Castillo", "Dra. Ramírez"
            ]
            self.save_medicos(lista_inicial)
            return lista_inicial

    def save_medicos(self, medicos):
        with open(self.json_file, "w", encoding="utf-8") as f:
            json.dump(medicos, f, indent=4, ensure_ascii=False)

    # =========================
    # ESPECIALIDADES JSON
    # =========================
    def load_especialidades(self):
        if os.path.exists(self.especialidades_file):
            with open(self.especialidades_file, "r", encoding="utf-8") as f:
                return json.load(f)
        else:
            lista_inicial = ["Cirugía General", "Traumatología", "Ginecología"]
            self.save_especialidades(lista_inicial)
            return lista_inicial

    def save_especialidades(self, especialidades):
        with open(self.especialidades_file, "w", encoding="utf-8") as f:
            json.dump(especialidades, f, indent=4, ensure_ascii=False)

    # =========================
    # QUIRÓFANOS JSON
    # =========================
    def load_quirofanos(self):
        if os.path.exists(self.quirofanos_file):
            with open(self.quirofanos_file, "r", encoding="utf-8") as f:
                return json.load(f)
        else:
            quirofanos = []
            for i in range(1, 7):  # Solo 6 quirófanos
                quirofanos.append({
                    "número": i,
                    "médico": self.medicos_disponibles[i % len(self.medicos_disponibles)],
                    "especialidad": self.especialidades[i % len(self.especialidades)],
                    "estado": "En Cirugía" if i % 2 == 0 else "Cirugia Supendida"
                })
            self.save_quirofanos(quirofanos)
            return quirofanos

    def save_quirofanos(self, quirofanos):
        with open(self.quirofanos_file, "w", encoding="utf-8") as f:
            json.dump(quirofanos, f, indent=4, ensure_ascii=False)

    def crear_encabezado(self, parent, titulo_secundario, bg_color="#ECECEC"):
        frame_encabezado = tk.Frame(parent, bg=bg_color)

        # Contenedor horizontal: imagen + texto
        contenedor = tk.Frame(frame_encabezado, bg=bg_color)
        contenedor.pack(pady=10)

    # Mostrar logo si ya fue cargado
        if self.logo_photo:
            label_logo = tk.Label(contenedor, image=self.logo_photo, bg=bg_color)
            label_logo.image = self.logo_photo  # 🔒 Mantener referencia para evitar que desaparezca
            label_logo.pack(side=tk.LEFT, padx=(0, 20))
        else:
            print("⚠️ No se encontró logo para mostrar en el encabezado.")

    # Color del texto: blanco si fondo oscuro
        fg_color = "white" if bg_color.lower() == "#010a0a" else "black"

    # Texto institucional
        texto_encabezado = tk.Label(
            contenedor,
            text="Instituto de Seguridad y Servicios Sociales \n de los Trabajadores del Estado",
            font=("Arial", 22, "bold"),
            bg=bg_color,
            fg=fg_color,
            justify="center"
        )
        texto_encabezado.pack(side=tk.LEFT)

            # Título debajo
        label_titulo = tk.Label(
            frame_encabezado,
            text=titulo_secundario,
            font=("Arial", 18, "bold"),
            bg=bg_color,
            fg=fg_color
        )
        label_titulo.pack(pady=(10, 10))

        return frame_encabezado
    
    # =========================
    # VENTANA DE VISTA QUIRÓFANOS
    # =========================
    def create_view_window(self, title):
        window = tk.Toplevel(self.root)
        window.title(title)

        # Fija en monitor de apoyo
        x, y = self.monitor_apoyo.x, self.monitor_apoyo.y
        w, h = self.monitor_apoyo.width, self.monitor_apoyo.height
        window.geometry(f"{w}x{h}+{x}+{y}")
        window.configure(bg="#E6F2F2")

        frame = ttk.Frame(window, padding=10)
        frame.pack(fill=tk.BOTH, expand=True)

         # === AÑADIR ENCABEZADO AQUÍ ===
        encabezado = self.crear_encabezado(frame, title)
        encabezado.pack(fill=tk.X)

        style = ttk.Style()
        style.configure("Treeview", font=('Arial', 16), rowheight=50)
        style.configure("Treeview.Heading", font=('Arial', 18, 'bold'))

        tree = ttk.Treeview(frame, columns=('Número','Médico','Especialidad','Estado'), show='headings')
        for col in ('Número','Médico','Especialidad','Estado'):
            tree.heading(col, text=col)
            tree.column(col, anchor=tk.CENTER)
        tree.pack(fill=tk.BOTH, expand=True)

        tree.tag_configure('En Cirugía', background="#3ead58")
        tree.tag_configure('Cirugia Suspendida', background='#f05a1f')

        for q in self.quirofanos:
            tree.insert('', tk.END, values=(q["número"], q["médico"], q["especialidad"], q["estado"]),
                        tags=(q["estado"],))

        window.tree = tree
        return window

    def open_edit_window(self):
        self.edit_window = tk.Toplevel(self.root)
        self.edit_window.title("EDITOR CENTRAL - QUIRÓFANOS")
        x, y = self.monitor_principal.x, self.monitor_principal.y
        w, h = 1200, 700
        self.edit_window.geometry(f"{w}x{h}+{x+50}+{y+50}")
        self.edit_window.configure(bg="#E6F2F2")

        # === Contenedor principal ===
        main_frame = ttk.Frame(self.edit_window, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Configurar proporciones
        main_frame.rowconfigure(1, weight=1)  # La fila de la tabla crece
        main_frame.columnconfigure(0, weight=1)

        # === Encabezado ===
        header = self.crear_encabezado(main_frame, "Editor Central de Quirófanos")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 10))

        # === Tabla principal ===
        tree_frame = ttk.Frame(main_frame)
        tree_frame.grid(row=1, column=0, sticky="nsew", pady=(10, 10))

        self.edit_tree = ttk.Treeview(
            tree_frame,
            columns=('Número', 'Médico', 'Especialidad', 'Estado'),
            show='headings'
        )

        for col in ('Número', 'Médico', 'Especialidad', 'Estado'):
            self.edit_tree.heading(col, text=col)
            self.edit_tree.column(col, anchor=tk.CENTER, minwidth=80, width=150)

        self.edit_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # === Estilos de tabla ===
        style = ttk.Style()
        style.configure("Treeview", font=('Arial', 14), rowheight=45)
        style.configure("Treeview.Heading", font=('Arial', 16, 'bold'))

        # Scrollbar vertical
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.edit_tree.yview)
        self.edit_tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Insertar datos
        for q in self.quirofanos:
            self.edit_tree.insert(
                '',
                tk.END,
                values=(q["número"], q["médico"], q["especialidad"], q["estado"])
            )

        self.edit_tree.bind('<Double-1>', self.on_double_click)

        # === Botones ===
        btn_frame = tk.Frame(main_frame, bg="#E6F2F2")
        btn_frame.grid(row=2, column=0, sticky="ew", pady=(10, 0))
        btn_frame.columnconfigure((0, 1, 2, 3), weight=1)  # Distribuye los botones

        tk.Button(btn_frame, text="💾 Guardar Cambios", font=('Arial', 16, 'bold'),
                bg="#007acc", fg="white", command=self.save_all_changes).grid(row=0, column=0, padx=10, pady=10, sticky="ew")

        tk.Button(btn_frame, text="➕ Agregar Médico", font=('Arial', 16, 'bold'),
                bg="#00aa00", fg="white", command=self.open_add_medico_window).grid(row=0, column=1, padx=10, pady=10, sticky="ew")

        tk.Button(btn_frame, text="➕ Agregar Especialidad", font=('Arial', 16, 'bold'),
                bg="#ffaa00", fg="white", command=self.open_add_especialidad_window).grid(row=0, column=2, padx=10, pady=10, sticky="ew")

        tk.Button(btn_frame, text="❌ Cerrar Editor", font=('Arial', 16, 'bold'),
                bg="#cc0000", fg="white", command=self.edit_window.destroy).grid(row=0, column=3, padx=10, pady=10, sticky="ew")

        # === Variables de edición ===
        self.edit_item = None
        self.edit_column = None
        self.edit_combobox = None

    # =========================
    # FUNCIONES DE EDICIÓN
    # =========================
    def open_add_medico_window(self):
        top = tk.Toplevel(self.edit_window)
        top.title("Agregar Nuevo Médico")
        top.geometry("600x300")
        top.iconphoto(False, self.logo)
        top.configure(bg="#E6F2F2")

        ttk.Label(top, text="Nombre del médico:", font=("Arial", 18)).pack(pady=20)
        entry = ttk.Entry(top, font=("Arial", 18), width=40)
        entry.pack(pady=10)

        def add_medico():
            nombre = entry.get().strip()
            if nombre:
                if nombre not in self.medicos_disponibles:
                    self.medicos_disponibles.append(nombre)
                    self.save_medicos(self.medicos_disponibles)
                    messagebox.showinfo("Éxito", f"Médico '{nombre}' agregado correctamente.")
                    top.destroy()
                else:
                    messagebox.showwarning("Atención", "Este médico ya existe.")
            else:
                messagebox.showerror("Error", "El nombre no puede estar vacío.")

        tk.Button(top, text="Agregar", font=('Arial',16,'bold'), bg="#007acc", fg="white",
                  command=add_medico).pack(pady=20)

    def open_add_especialidad_window(self):
        top = tk.Toplevel(self.edit_window)
        top.title("Agregar Nueva Especialidad")
        top.geometry("600x300")
        top.iconphoto(False, self.logo)
        top.configure(bg="#E6F2F2")

        ttk.Label(top, text="Nombre de la especialidad:", font=("Arial", 18)).pack(pady=20)
        entry = ttk.Entry(top, font=("Arial", 18), width=40)
        entry.pack(pady=10)

        def add_especialidad():
            nombre = entry.get().strip()
            if nombre:
                if nombre not in self.especialidades:
                    self.especialidades.append(nombre)
                    self.save_especialidades(self.especialidades)
                    messagebox.showinfo("Éxito", f"Especialidad '{nombre}' agregada correctamente.")
                    top.destroy()
                else:
                    messagebox.showwarning("Atención", "Esta especialidad ya existe.")
            else:
                messagebox.showerror("Error", "El nombre no puede estar vacío.")

        tk.Button(top, text="Agregar", font=('Arial',16,'bold'), bg="#ffaa00", fg="white",
                  command=add_especialidad).pack(pady=20)

    def on_double_click(self, event):
        col = self.edit_tree.identify_column(event.x)
        item = self.edit_tree.focus()
        if col == "#1":
            return
        self.start_editing(item, col)

    def start_editing(self, item, column):
        if self.edit_combobox:
            return

        col_index = int(column[1]) - 1
        x, y, width, height = self.edit_tree.bbox(item, column)
        values = list(self.edit_tree.item(item, 'values'))

        if col_index == 1:
            options = self.medicos_disponibles
        elif col_index == 2:
            options = self.especialidades
        elif col_index == 3:
            options = ["En Cirugía", "Cirugia Suspendida"]
        else:
            return

        self.edit_combobox = ttk.Combobox(self.edit_tree, values=options, state="readonly", font=('Arial',12))
        self.edit_combobox.place(x=x, y=y, width=width, height=height)
        self.edit_combobox.set(values[col_index])
        self.edit_combobox.focus()
        self.edit_combobox.bind('<Return>', lambda e: self.finish_editing(item, column))
        self.edit_combobox.bind('<Escape>', lambda e: self.cancel_editing())

        self.edit_item = item
        self.edit_column = column

    def finish_editing(self, item, column):
        if not self.edit_combobox:
            return
        new_val = self.edit_combobox.get()
        col_index = int(column[1]) - 1
        values = list(self.edit_tree.item(item,'values'))
        values[col_index] = new_val
        self.edit_tree.item(item, values=values)
        self.cancel_editing()
        self.update_quirofano_data(values)

    def cancel_editing(self):
        if self.edit_combobox:
            self.edit_combobox.destroy()
            self.edit_combobox = None

    def update_quirofano_data(self, values):
        num = int(values[0])
        for q in self.quirofanos:
            if q["número"] == num:
                q.update({"médico": values[1], "especialidad": values[2], "estado": values[3]})
                break
        tree = self.view_window.tree
        for item in tree.get_children():
            tree.delete(item)
        for q in self.quirofanos:
            tree.insert('', tk.END, values=(q["número"], q["médico"], q["especialidad"], q["estado"]),
                        tags=(q["estado"],))
        self.save_quirofanos(self.quirofanos)

    def save_all_changes(self):
        self.save_quirofanos(self.quirofanos)
        messagebox.showinfo("Éxito", "Cambios guardados correctamente!")

if __name__ == "__main__":
    QuirofanoApp()
