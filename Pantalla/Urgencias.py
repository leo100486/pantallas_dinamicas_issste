import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from PIL import Image, ImageTk
import json
import os

# Intento de import de screeninfo (opcional; se usa si está instalado)
try:
    from screeninfo import get_monitors
    HAS_SCREENINFO = True
except Exception:
    get_monitors = None
    HAS_SCREENINFO = False

# -----------------------
# Constantes / Archivos
# -----------------------
URGENCIAS_FILE = "urgencias.json"
MEDICOS_FILE = "medicos.json"
ESTADOS_FILE = "estado.json"
ICON_PATH = os.path.join("Images", "issste-seeklogo.png")

CONSULTORIOS = [f"Consultorio {i}" for i in range(1, 7)]
CAMAS = [f"Cama {i}" for i in range(1, 27)]
UNIDADES = CONSULTORIOS + CAMAS  # 6 + 26 = 32 unidades

DEFAULT_ESTADOS = ["Disponible", "En consulta", "En observacion", "Alta", "En cirugia", "Pase a piso"]

# -----------------------
# Helpers inicialización
# -----------------------
def ensure_medicos_file():
    if not os.path.exists(MEDICOS_FILE):
        inicial = [
            {"nombre": "Dr. Carlos Sánchez"},
            {"nombre": "Dra. Laura Martínez"},
            {"nombre": "Dr. Javier Rodríguez"}
        ]
        with open(MEDICOS_FILE, "w", encoding="utf-8") as f:
            json.dump(inicial, f, indent=4, ensure_ascii=False)

def ensure_estados_file():
    if not os.path.exists(ESTADOS_FILE):
        with open(ESTADOS_FILE, "w", encoding="utf-8") as f:
            json.dump(DEFAULT_ESTADOS, f, indent=4, ensure_ascii=False)

def ensure_urgencias_file():
    if not os.path.exists(URGENCIAS_FILE):
        # crear entradas para cada unidad fija
        inicial = []
        for unidad in UNIDADES:
            inicial.append({
                "unidad": unidad,
                "medico": "",
                "cedula": "",
                "estado": "Disponible"
            })
        with open(URGENCIAS_FILE, "w", encoding="utf-8") as f:
            json.dump(inicial, f, indent=4, ensure_ascii=False)

# Asegurar archivos iniciales
ensure_medicos_file()
ensure_estados_file()
ensure_urgencias_file()

# -----------------------
# Aplicación
# -----------------------
class HospitalApp:
    def __init__(self):
        # root escondido: abriremos ventanas Toplevel
        self.root = tk.Tk()
        self.root.withdraw()

        # -----------------------
        # Detectar monitores (con fallback si no hay screeninfo)
        # -----------------------
        self.monitor_principal = None
        self.monitor_apoyo = None

        # Cargar logo una vez
        self.cargar_logo()

        # intentar cargar icono (si falla, no es crítico)
        self.logo = None
        if os.path.exists(ICON_PATH):
            try:
                self.logo = tk.PhotoImage(file=ICON_PATH)
            except Exception as e:
                print("No se pudo cargar icono:", e)
                self.logo = None

        # cargar datos
        self.medicos = self.load_medicos()         # lista de strings (nombres)
        self.estados = self.load_estados()         # lista de estados
        self.urgencias = self.load_urgencias()     # lista de dicts con claves: unidad, medico, cedula, estado

        # crear ventanas dinámicas (5 vistas) — índices sobre UNIDADES
        # ventanas: consultorios 1-6 (indices 0-5), camas: 1-6 (6-11), 7-12 (12-17), 13-18 (18-23), 19-26 (24-31)
        self.grupos_indices = [
            (0, 5, "Consultorios 1-6"),   # indices 0..5
            (6, 11, "Camas 1-6"),         # 6..11
            (12, 17, "Camas 7-12"),       # 12..17
            (18, 23, "Camas 13-18"),      # 18..23
            (24, 31, "Camas 19-26")       # 24..31
        ]
        self.ventanas = []
        self.indice_actual = 0

        # crear las ventanas (se crean y se withdraw; la rotación las mostrará)
        # Aquí copiamos la lógica de tamaño / posicionamiento para abrir en el monitor de apoyo (maximizado)
        for start, end, titulo in self.grupos_indices:
            w = self.create_view_window(start, end, titulo)
            self.ventanas.append(w)

        # mostrar la primera y abrir editor central (posicionado en monitor principal con tamaño 1200x700)
        self.mostrar_ventana(0)
        self.open_edit_window()

        # iniciar rotación cada 30s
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
    # -----------------------
    # Carga / guarda archivos
    # -----------------------
    def load_medicos(self):
        with open(MEDICOS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        # aceptar ambas formas: lista de strings o lista de objetos {"nombre": ...}
        if not data:
            return []
        if isinstance(data[0], str):
            return data
        elif isinstance(data[0], dict) and "nombre" in data[0]:
            return [d["nombre"] for d in data]
        else:
            # forma inesperada: convertir a strings
            return [str(d) for d in data]

    def save_medicos(self):
        # guardamos como lista de strings (más simple)
        with open(MEDICOS_FILE, "w", encoding="utf-8") as f:
            json.dump(self.medicos, f, indent=4, ensure_ascii=False)

    def load_estados(self):
        with open(ESTADOS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)

    def save_estados(self):
        with open(ESTADOS_FILE, "w", encoding="utf-8") as f:
            json.dump(self.estados, f, indent=4, ensure_ascii=False)

    def load_urgencias(self):
        with open(URGENCIAS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        # normalizar: asegurarse que cada dict tenga las claves necesarias
        normalized = []
        for i, unidad in enumerate(UNIDADES):
            # buscar entrada existente por 'unidad'
            found = next((d for d in data if d.get("unidad") == unidad), None)
            if found:
                # asegurar claves
                normalized.append({
                    "unidad": found.get("unidad", unidad),
                    "medico": found.get("medico", "") or "",
                    "cedula": found.get("cedula", "") or "",
                    "estado": found.get("estado", "Disponible") or "Disponible"
                })
            else:
                normalized.append({
                    "unidad": unidad,
                    "medico": "",
                    "cedula": "",
                    "estado": "Disponible"
                })
        return normalized

    def save_urgencias(self):
        with open(URGENCIAS_FILE, "w", encoding="utf-8") as f:
            json.dump(self.urgencias, f, indent=4, ensure_ascii=False)

    # -----------------------
    # Ventana de vista (dinámica)
    # -----------------------
    def create_view_window(self, start_idx, end_idx, title):
        # Creamos Toplevel y posicionamos en MONITOR DE APOYO con tamaño completo (copiado del ejemplo)
        w = tk.Toplevel(self.root)
        w.title(title)

        # Posicionar en monitor de apoyo y usar su tamaño (maximizado equivalente)
        try:
            x, y = self.monitor_apoyo.x, self.monitor_apoyo.y
            width, height = self.monitor_apoyo.width, self.monitor_apoyo.height
            w.geometry(f"{width}x{height}+{x}+{y}")
        except Exception:
            # fallback a tamaño grande en pantalla principal
            width = self.root.winfo_screenwidth()
            height = self.root.winfo_screenheight()
            w.geometry(f"{width}x{height}+0+0")

        w.configure(bg="#E6F2F2")
        if self.logo:
            try:
                w.iconphoto(False, self.logo)
            except:
                pass

        frame = ttk.Frame(w, padding=10)
        frame.pack(fill=tk.BOTH, expand=True)

      # === AÑADIR ENCABEZADO AQUÍ ===
        encabezado = self.crear_encabezado(frame, title)
        encabezado.pack(fill=tk.X)

        style = ttk.Style()
        style.configure("Dyn.Treeview", font=("Arial", 16), rowheight=50)
        style.configure("Dyn.Treeview.Heading", font=("Arial", 18, "bold"))

        tree = ttk.Treeview(frame, columns=("Unidad", "Médico", "Cédula", "Estado"),
                            show="headings", height=10, style="Dyn.Treeview")
        tree.heading("Unidad", text="Unidad")
        tree.heading("Médico", text="Médico")
        tree.heading("Cédula", text="Cédula")
        tree.heading("Estado", text="Estado")

        # columnas con tamaños amplios (copiado)
        tree.column("Unidad", width=180, anchor=tk.CENTER)
        tree.column("Médico", width=320, anchor=tk.CENTER)
        tree.column("Cédula", width=200, anchor=tk.CENTER)
        tree.column("Estado", width=180, anchor=tk.CENTER)

        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscroll=scrollbar.set)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # tags colores (coincidentes con editor)
        tree.tag_configure("verde", background="#3ead58")     # Disponible
        tree.tag_configure("rojo", background="#f05a1f")       # En consulta
        tree.tag_configure("amarillo", background="#e2e62a")   # En observación
        tree.tag_configure("azul", background="#2e53fa")       # Alta
        tree.tag_configure("morado", background="#9b59b6")     # En cirugía
        tree.tag_configure("naranja", background="#ff8c00")    # Pase a piso
        tree.tag_configure("gris", background="#a0a0a0")        # Ocupado
        tree.tag_configure("turquesa", background="#40e0d0")    # Estancia corta
        tree.tag_configure("vino", background="#800020")        # Cirugía suspendida



        # Poblar según índices
        for idx in range(start_idx, end_idx + 1):
            if idx < len(self.urgencias):
                d = self.urgencias[idx]
                tag = self.get_estado_tag(d["estado"])
                tree.insert("", "end", values=(d["unidad"], d["medico"], d["cedula"], d["estado"]), tags=(tag,))

        # almacenar atributos
        w.tree = tree
        w.start = start_idx
        w.end = end_idx
        w.withdraw()  # iniciar oculto; la rotación lo mostrará
        return w

    def mostrar_ventana(self, idx):
        for i, w in enumerate(self.ventanas):
            if i == idx:
                w.deiconify()
            else:
                w.withdraw()

    def rotar_ventanas(self):
        self.indice_actual = (self.indice_actual + 1) % len(self.ventanas)
        self.mostrar_ventana(self.indice_actual)
        self.root.after(30000, self.rotar_ventanas)

    # -----------------------
    # Editor central (principal)
    # -----------------------
    def open_edit_window(self):
        self.edit_window = tk.Toplevel(self.root)
        self.edit_window.title("EDITOR CENTRAL - ÁREA DE URGENCIAS")

        # Posicionar en monitor principal, tamaño fijo 1200x700 (copiado del ejemplo)
        try:
            x, y = self.monitor_principal.x, self.monitor_principal.y
            w, h = 1200, 700
            self.edit_window.geometry(f"{w}x{h}+{x+50}+{y+50}")
        except Exception:
            # fallback: centrar en pantalla principal
            screen_w = self.root.winfo_screenwidth()
            screen_h = self.root.winfo_screenheight()
            w, h = 1200, 700
            x = max(0, (screen_w - w) // 2)
            y = max(0, (screen_h - h) // 2)
            self.edit_window.geometry(f"{w}x{h}+{x}+{y}")

        self.edit_window.configure(bg="#FFFFFF")
        if self.logo:
            try:
                self.edit_window.iconphoto(False, self.logo)
            except:
                pass

        main = ttk.Frame(self.edit_window, padding=20)
        main.pack(fill=tk.BOTH, expand=True)

        encabezado = self.crear_encabezado(main, "Editor Central Urgencias")
        encabezado.pack(fill=tk.X)

        self.edit_tree = ttk.Treeview(main, columns=("Unidad", "Médico", "Cédula", "Estado"),
                                      show="headings", height=18, style="Edit.Treeview")
        for col, width in [("Unidad", 180), ("Médico", 320), ("Cédula", 200), ("Estado", 180)]:
            self.edit_tree.heading(col, text=col)
            self.edit_tree.column(col, width=width, anchor=tk.CENTER)
        self.edit_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        sb = ttk.Scrollbar(main, orient=tk.VERTICAL, command=self.edit_tree.yview)
        self.edit_tree.configure(yscroll=sb.set)
        sb.pack(side=tk.RIGHT, fill=tk.Y)

    
        # tags colores
        self.edit_tree.tag_configure("verde", background="#3ead58")     # Disponible
        self.edit_tree.tag_configure("rojo", background="#f05a1f")       # En consulta
        self.edit_tree.tag_configure("amarillo", background="#e2e62a")   # En observación
        self.edit_tree.tag_configure("azul", background="#2e53fa")       # Alta
        self.edit_tree.tag_configure("morado", background="#9b59b6")     # En cirugía
        self.edit_tree.tag_configure("naranja", background="#ff8c00")    # Pase a piso
        self.edit_tree.tag_configure("gris", background="#a0a0a0")        # Ocupado
        self.edit_tree.tag_configure("turquesa", background="#40e0d0")    # Estancia corta
        self.edit_tree.tag_configure("vino", background="#800020")        # Cirugía suspendida


            
        # poblar con self.urgencias (en orden UNIDADES)
        self.refresh_edit_tree()

        # bind doble clic
        self.edit_tree.bind("<Double-1>", self.on_double_click)

        # botones estilo editor central (colores y fondo se mantienen del código original)
        btn_frame = tk.Frame(main, bg="#E6F2F2")
        btn_frame.pack(fill=tk.X, pady=12)

        tk.Button(btn_frame, text="💾 Guardar Cambios", font=("Arial", 16, "bold"),
                  bg="#007acc", fg="white", command=self.action_guardar_cambios).pack(side=tk.LEFT, padx=10)
        tk.Button(btn_frame, text="➕ Agregar Médico", font=("Arial", 16, "bold"),
                  bg="#00aa00", fg="white", command=self.action_agregar_medico).pack(side=tk.LEFT, padx=10)
        tk.Button(btn_frame, text="➕ Agregar Estado", font=("Arial", 16, "bold"),
                  bg="#ffaa00", fg="white", command=self.action_agregar_estado).pack(side=tk.LEFT, padx=10)
        tk.Button(btn_frame, text="❌ Cerrar Editor", font=("Arial", 16, "bold"),
                  bg="#cc0000", fg="white", command=self.edit_window.destroy).pack(side=tk.RIGHT, padx=10)

        # edición in-place variables
        self.edit_combobox = None
        self.edit_entry = None
        self.current_edit_item = None
        self.current_edit_column = None

    def refresh_edit_tree(self):
        self.edit_tree.delete(*self.edit_tree.get_children())
        for d in self.urgencias:
            tag = self.get_estado_tag(d["estado"])
            self.edit_tree.insert("", "end", values=(d["unidad"], d["medico"], d["cedula"], d["estado"]), tags=(tag,))

    # -----------------------
    # Edición por doble clic (Unidad NO editable)
    # -----------------------
    def on_double_click(self, event):
        item = self.edit_tree.identify_row(event.y)
        col = self.edit_tree.identify_column(event.x)
        if not item:
            return
        col_index = int(col.replace("#", "")) - 1
        # solo permitir editar columnas 1 (medico), 2 (cedula), 3 (estado)
        if col_index == 0:
            return

        x, y, width, height = self.edit_tree.bbox(item, col)
        current = self.edit_tree.set(item, column=col)

        # Medico -> combobox (lista de medicos)
        if col_index == 1:
            widget = ttk.Combobox(self.edit_tree, values=self.medicos, state="readonly", font=("Arial", 12))
            widget.set(current)
        # Cedula -> entry libre
        elif col_index == 2:
            widget = ttk.Entry(self.edit_tree, font=("Arial", 12))
            widget.insert(0, current)
        # Estado -> combobox (lista de estados)
        else:
            widget = ttk.Combobox(self.edit_tree, values=self.estados, state="readonly", font=("Arial", 12))
            widget.set(current)

        # posicionar widget sobre la celda
        widget.place(x=x, y=y, width=width, height=height)
        widget.focus()

        self.current_edit_item = item
        self.current_edit_column = col
        # bind guardar
        if isinstance(widget, ttk.Combobox) or isinstance(widget, ttk.Entry):
            widget.bind("<Return>", lambda e: self.finish_edit(widget))
            widget.bind("<FocusOut>", lambda e: self.finish_edit(widget))
        # recordar que hay un widget activo
        if isinstance(widget, ttk.Combobox):
            self.edit_combobox = widget
        else:
            self.edit_entry = widget

    def finish_edit(self, widget):
        if not self.current_edit_item or not self.current_edit_column:
            # limpiar widgets si algo quedó
            try:
                widget.destroy()
            except:
                pass
            self.edit_combobox = None
            self.edit_entry = None
            return

        new_val = widget.get() if hasattr(widget, "get") else ""
        # actualizar treeview
        self.edit_tree.set(self.current_edit_item, column=self.current_edit_column, value=new_val)
        # destruir widget
        try:
            widget.destroy()
        except:
            pass
        self.edit_combobox = None
        self.edit_entry = None

        # actualizar datos subyacentes self.urgencias
        values = self.edit_tree.item(self.current_edit_item, "values")
        unidad = values[0]
        # encontrar registro y actualizar
        for rec in self.urgencias:
            if rec["unidad"] == unidad:
                rec["medico"] = values[1]
                rec["cedula"] = values[2]
                rec["estado"] = values[3]
                break

        # actualizar tags/colores en edit_tree
        tag = self.get_estado_tag(values[3])
        self.edit_tree.item(self.current_edit_item, tags=(tag,))

        # refrescar vistas dinámicas (actualiza sus treeviews)
        for w in self.ventanas:
            tree = w.tree
            # localizar item correspondiente y actualizar todo el contenido (fácilmente limpiamos y repoblamos)
            for it in tree.get_children():
                tree.delete(it)
            for rec in self.urgencias:
                if w.start <= UNIDADES.index(rec["unidad"]) <= w.end:
                    tree.insert("", "end", values=(rec["unidad"], rec["medico"], rec["cedula"], rec["estado"]), tags=(self.get_estado_tag(rec["estado"]),))

        # guardar automáticamente para persistencia inmediata
        self.save_urgencias()

        # limpiar referencias
        self.current_edit_item = None
        self.current_edit_column = None

    # -----------------------
    # Acciones botones (Agregar médico / estado / guardar)
    # -----------------------
    def action_agregar_medico(self):
        nuevo = simpledialog.askstring("Agregar Médico", "Nombre del nuevo médico:", parent=self.edit_window)
        if nuevo:
            nuevo = nuevo.strip()
            if nuevo:
                if nuevo not in self.medicos:
                    self.medicos.append(nuevo)
                    self.save_medicos()
                    messagebox.showinfo("Éxito", f"Médico '{nuevo}' agregado.", parent=self.edit_window)
                else:
                    messagebox.showwarning("Atención", "Ese médico ya existe.", parent=self.edit_window)

    def action_agregar_estado(self):
        nuevo = simpledialog.askstring("Agregar Estado", "Nombre del nuevo estado:", parent=self.edit_window)
        if nuevo:
            nuevo = nuevo.strip()
            if nuevo:
                if nuevo not in self.estados:
                    self.estados.append(nuevo)
                    self.save_estados()
                    messagebox.showinfo("Éxito", f"Estado '{nuevo}' agregado.", parent=self.edit_window)
                else:
                    messagebox.showwarning("Atención", "Ese estado ya existe.", parent=self.edit_window)

    def action_guardar_cambios(self):
        # sincronizar desde edit_tree hacia self.urgencias y guardar
        for it in self.edit_tree.get_children():
            vals = self.edit_tree.item(it, "values")
            unidad = vals[0]
            for rec in self.urgencias:
                if rec["unidad"] == unidad:
                    rec["medico"] = vals[1]
                    rec["cedula"] = vals[2]
                    rec["estado"] = vals[3]
                    break
        self.save_urgencias()
        messagebox.showinfo("Guardado", "Cambios guardados correctamente.", parent=self.edit_window)

    # -----------------------
    # Utilidades
    # -----------------------
    def get_estado_tag(self, estado):
        e = (estado or "").lower()
        if "disponible" in e:
         return "verde"
        if "consulta" in e:
            return "rojo"
        if "observ" in e:
            return "amarillo"
        if "alta" in e:
            return "azul"
        if "cirug" in e and "suspend" in e:
            return "vino"          # Cirugía suspendida
        if "cirug" in e:
            return "morado"        # En cirugía
        if "piso" in e:
            return "naranja"
        if "ocupado" in e:
            return "gris"
        if "estancia corta" in e:
            return "turquesa"
        return "blanco"

# -----------------------
# Ejecutar app
# -----------------------
if __name__ == "__main__":
    HospitalApp()
