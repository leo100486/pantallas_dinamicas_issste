import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import json
import os
from screeninfo import get_monitors

class HospitalApp:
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
        self.consultorios_file = "consultorios.json"
        self.especialidades_file = "especialidades.json"

        # Cargar datos
        self.medicos_disponibles = self.load_medicos()
        self.especialidades = self.load_especialidades()
        self.consultorios = self.load_consultorios()

        # Agrupar en bloques de 5, excepto el último de 6
        self.grupos = [
            (1, 5),
            (6, 10),
            (11, 15),
            (16, 20),
            (21, 26)
        ]

        self.ventanas = []
        self.indice_actual = 0

        # Crear ventanas de consultorios (monitor de apoyo)
        for start, end in self.grupos:
           self.ventanas.append(self.create_view_window(start, end, f"Consultorios {start}-{end}"))

        self.mostrar_ventana(0)
        self.open_edit_window()  # Editor central intacto

        # Rotar ventanas cada 30 segundos
        self.root.after(30000, self.rotar_ventanas)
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
                "Dr. Carlos Sánchez", "Dra. Laura Martínez", "Dr. Javier Rodríguez",
                "Dra. Ana López", "Dr. Miguel García", "Dra. Sofía Pérez",
                "Dr. Luis Fernández", "Dra. Carmen Gómez", "Dr. Pedro Díaz",
                "Olivia", "Benson", "Dr. José Humberto Rodriguez Medina", "Dr. Chapatin Meza"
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
            lista_inicial = ["Ginecología", "Oftalmología", "Traumatología"]
            self.save_especialidades(lista_inicial)
            return lista_inicial

    def save_especialidades(self, especialidades):
        with open(self.especialidades_file, "w", encoding="utf-8") as f:
            json.dump(especialidades, f, indent=4, ensure_ascii=False)

    # =========================
    # CONSULTORIOS JSON
    # =========================
    def load_consultorios(self):
        if os.path.exists(self.consultorios_file):
            with open(self.consultorios_file, "r", encoding="utf-8") as f:
                return json.load(f)
        else:
            consultorios = []
            for i in range(1, 27):
                consultorios.append({
                    "número": i,
                    "médico": self.medicos_disponibles[i % len(self.medicos_disponibles)],
                    "especialidad": self.especialidades[i % len(self.especialidades)],
                    "estado": "En Consulta" if i % 2 == 0 else "No Disponible"
                })
            self.save_consultorios(consultorios)
            return consultorios

    def save_consultorios(self, consultorios):
        with open(self.consultorios_file, "w", encoding="utf-8") as f:
            json.dump(consultorios, f, indent=4, ensure_ascii=False)

    # =========================
    # VENTANAS DE CONSULTORIOS (monitor de apoyo, maximizadas)
    # =========================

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


    def create_view_window(self, start, end, title):
        window = tk.Toplevel(self.root)
        window.title(title)

        # Posicionar en monitor de apoyo y maximizar
        x, y = self.monitor_apoyo.x, self.monitor_apoyo.y
        w, h = self.monitor_apoyo.width, self.monitor_apoyo.height
        window.geometry(f"{w}x{h}+{x}+{y}")
        window.configure(bg="#010A0A")

        #   CONTENEDOR PRINCIPAL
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

        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscroll=scrollbar.set)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        tree.tag_configure('En Consulta', background="#3ead58")
        tree.tag_configure('No Disponible', background='#f05a1f')

        for c in self.consultorios:
            if start <= c["número"] <= end:
                tree.insert('', tk.END, values=(c["número"], c["médico"], c["especialidad"], c["estado"]),
                            tags=(c["estado"],))

        def resize_columns(event):
            total_width = event.width
            tree.column('Número', width=int(total_width*0.1))
            tree.column('Médico', width=int(total_width*0.3))
            tree.column('Especialidad', width=int(total_width*0.3))
            tree.column('Estado', width=int(total_width*0.3))

        window.bind("<Configure>", resize_columns)

        window.tree = tree
        window.start = start
        window.end = end
        window.withdraw()
        return window

    # =========================
    # ROTACIÓN AUTOMÁTICA
    # =========================
    def mostrar_ventana(self, idx):
        for i, win in enumerate(self.ventanas):
            if i == idx:
                win.deiconify()
            else:
                win.withdraw()

    def rotar_ventanas(self):
        self.indice_actual = (self.indice_actual + 1) % len(self.ventanas)
        self.mostrar_ventana(self.indice_actual)
        self.root.after(30000, self.rotar_ventanas)

 
    # =========================
    # EDITOR CENTRAL ORIGINAL - EDITABLE
    # =========================
    def open_edit_window(self):
        self.edit_window = tk.Toplevel(self.root)
        self.edit_window.title("EDITOR CENTRAL - CONSULTORIOS")
        # Posicionar en monitor principal, tamaño 600x600, centrado
        x = self.monitor_principal.x + (self.monitor_principal.width - 600) // 2
        y = self.monitor_principal.y + (self.monitor_principal.height - 600) // 2
        self.edit_window.geometry(f"600x600+{x}+{y}")

        frame = ttk.Frame(self.edit_window, padding=20)
        frame.pack(fill=tk.BOTH, expand=True)

        # Encabezado con logo y texto
        header = self.crear_encabezado(frame, "Editor Central de Consultorios")
        header.pack(fill=tk.X)

        # Lista de consultorios con editable estado
        self.tree_edit = ttk.Treeview(frame, columns=('Número','Médico','Especialidad','Estado'), show='headings', selectmode='browse')
        for col in ('Número','Médico','Especialidad','Estado'):
            self.tree_edit.heading(col, text=col)
            self.tree_edit.column(col, anchor=tk.CENTER)
        self.tree_edit.pack(fill=tk.BOTH, expand=True, pady=10)

        for c in self.consultorios:
            self.tree_edit.insert('', tk.END, values=(c["número"], c["médico"], c["especialidad"], c["estado"]))

        # === Hacer celdas editables ===
        self.tree_edit.bind("<Double-1>", self.editar_celda)

        # === Botones con diseño mejorado ===
        btn_frame = tk.Frame(frame, bg="#E6F2F2")
        btn_frame.pack(pady=10, fill="x")
        btn_frame.columnconfigure((0, 1, 2, 3), weight=1)

        tk.Button(
            btn_frame,
            text="💾 Guardar Cambios",
            font=('Arial', 14, 'bold'),
            bg="#007acc",
            fg="white",
            command=self.save_changes
        ).grid(row=0, column=0, padx=10, pady=10, sticky="ew")

        tk.Button(
            btn_frame,
            text="➕ Agregar Médico",
            font=('Arial', 14, 'bold'),
            bg="#00aa00",
            fg="white",
            command=self.open_add_medico_window
        ).grid(row=0, column=1, padx=10, pady=10, sticky="ew")

        tk.Button(
            btn_frame,
            text="➕ Agregar Especialidad",
            font=('Arial', 14, 'bold'),
            bg="#ffaa00",
            fg="white",
            command=self.open_add_especialidad_window
        ).grid(row=0, column=2, padx=10, pady=10, sticky="ew")

        tk.Button(
            btn_frame,
            text="❌ Cerrar Editor",
            font=('Arial', 14, 'bold'),
            bg="#cc0000",
            fg="white",
            command=self.edit_window.destroy
        ).grid(row=0, column=3, padx=10, pady=10, sticky="ew")


    # =========================
    # MÉTODO PARA EDITAR CELDA DEL TREEVIEW
    # =========================
    def editar_celda(self, event):
        tree = self.tree_edit
        region = tree.identify("region", event.x, event.y)
        if region != "cell":
            return

        row_id = tree.identify_row(event.y)
        column = tree.identify_column(event.x)

        col_index = int(column.replace('#','')) - 1
        if col_index == 0:
            # Número no editable
            return

        x, y, width, height = tree.bbox(row_id, column)
        valor_actual = tree.set(row_id, column)

        # Determinar opciones según la columna
        if col_index == 1:  # Médico
            opciones = self.medicos_disponibles
        elif col_index == 2:  # Especialidad
            opciones = self.especialidades
        elif col_index == 3:  # Estado
            opciones = ["En Consulta", "No Disponible"]
        else:
            return

        # Crear Combobox
        combo = ttk.Combobox(tree, values=opciones, state="readonly")
        combo.place(x=x, y=y, width=width, height=height)
        combo.set(valor_actual)
        combo.focus()

        def guardar_edicion(event=None):
            tree.set(row_id, column, combo.get())
            combo.destroy()

        combo.bind("<<ComboboxSelected>>", guardar_edicion)
        combo.bind("<FocusOut>", lambda e: combo.destroy())

        # =========================
    # VENTANA AGREGAR MÉDICO
    # =========================
    def open_add_medico_window(self):
        top = tk.Toplevel(self.edit_window)
        top.title("Agregar Médico")
        top.geometry("300x150")
        if self.logo_photo:
            top.iconphoto(False, self.logo_photo)

        label = ttk.Label(top, text="Nombre del Médico:")
        label.pack(pady=10)

        entry = ttk.Entry(top)
        entry.pack(pady=5)

        def agregar():
            nuevo = entry.get().strip()
            if nuevo and nuevo not in self.medicos_disponibles:
                self.medicos_disponibles.append(nuevo)
                self.save_medicos(self.medicos_disponibles)
                messagebox.showinfo("Éxito", "Médico agregado")
                top.destroy()
            else:
                messagebox.showwarning("Error", "Nombre inválido o ya existe")

        btn = ttk.Button(top, text="Agregar", command=agregar)
        btn.pack(pady=10)

    # =========================
    # VENTANA AGREGAR ESPECIALIDAD
    # =========================
    def open_add_especialidad_window(self):
        top = tk.Toplevel(self.edit_window)
        top.title("Agregar Especialidad")
        top.geometry("300x150")
        if self.logo_photo:
            top.iconphoto(False, self.logo_photo)

        label = ttk.Label(top, text="Nombre de la Especialidad:")
        label.pack(pady=10)

        entry = ttk.Entry(top)
        entry.pack(pady=5)

        def agregar():
            nueva = entry.get().strip()
            if nueva and nueva not in self.especialidades:
                self.especialidades.append(nueva)
                self.save_especialidades(self.especialidades)
                messagebox.showinfo("Éxito", "Especialidad agregada")
                top.destroy()
            else:
                messagebox.showwarning("Error", "Nombre inválido o ya existe")

        btn = ttk.Button(top, text="Agregar", command=agregar)
        btn.pack(pady=10)

    # =========================
    # GUARDAR CAMBIOS DEL EDITOR
    # =========================
    def save_changes(self):
        nuevos_consultorios = []
        for item in self.tree_edit.get_children():
            valores = self.tree_edit.item(item, "values")
            nuevo_consultorio = {
                "número": int(valores[0]),
                "médico": valores[1],
                "especialidad": valores[2],
                "estado": valores[3]
            }
            nuevos_consultorios.append(nuevo_consultorio)
        self.consultorios = nuevos_consultorios
        self.save_consultorios(self.consultorios)
        messagebox.showinfo("Guardado", "Cambios guardados con éxito")

if __name__ == "__main__":
    HospitalApp()
