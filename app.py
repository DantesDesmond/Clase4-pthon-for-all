import tkinter as tk
from tkinter import ttk, messagebox


MATERIAS = ["Matemáticas", "Lengua Española", "Sociales", "Naturales"]

PESOS = {
    "parcial1": 0.15,  
    "parcial2": 0.15,  
    "tareas":   0.10,  
    "trabajos": 0.20,  
    "final":    0.40, 
}

estudiantes = {}
notas = {}

def validar_nota(valor_str):
    """Valida que la nota sea número entre 0 y 100. Devuelve float o lanza ValueError."""
    valor = float(valor_str)
    if not (0 <= valor <= 100):
        raise ValueError("La nota debe estar entre 0 y 100")
    return valor


def calcular_nota_ponderada(registro):
    """
    registro = dict con keys: parcial1, parcial2, tareas, trabajos, final (0-100).
    Devuelve nota ponderada (0-100).
    """
    total = 0.0
    for k, w in PESOS.items():
        total += registro.get(k, 0) * w
    return total


def nombre_estudiante(id_estudiante):
    """Devuelve el nombre del estudiante a partir del diccionario estudiantes."""
    info = estudiantes.get(id_estudiante)
    return info["nombre"] if info else "Desconocido"


def nota_final_estudiante(id_estudiante):
    """
    Calcula la nota final del estudiante como el promedio aritmético
    de las notas finales de cada materia con datos (0-100).
    Devuelve (nota_final, num_materias, materias_sin_datos)
    """
    if id_estudiante not in notas:
        return None, 0, MATERIAS[:]

    materias_reg = notas[id_estudiante]
    finales = []
    sin_datos = []

    for materia in MATERIAS:
        reg = materias_reg.get(materia)
        if reg:
            finales.append(calcular_nota_ponderada(reg))
        else:
            sin_datos.append(materia)

    if not finales:
        return None, 0, sin_datos

    return sum(finales) / len(finales), len(finales), sin_datos

#Empieza la parte visual de del programa
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Registro de Estudiantes y Calculadora de Notas (Tkinter)")
        self.geometry("900x520")
        self.resizable(False, False)

        self._construir_ui()

    def _construir_ui(self):
        # Panel izquierdo
        marco_izq = ttk.LabelFrame(self, text="Estudiantes")
        marco_izq.place(x=10, y=10, width=320, height=500)

        ttk.Label(marco_izq, text="ID:").place(x=10, y=10)
        self.var_id = tk.StringVar()
        ttk.Entry(marco_izq, textvariable=self.var_id, width=30).place(x=80, y=10)

        ttk.Label(marco_izq, text="Nombre:").place(x=10, y=40)
        self.var_nombre = tk.StringVar()
        ttk.Entry(marco_izq, textvariable=self.var_nombre, width=30).place(x=80, y=40)

        ttk.Button(marco_izq, text="Agregar/Actualizar",
                   command=self.agregar_actualizar_estudiante).place(x=10, y=80)
        ttk.Button(marco_izq, text="Eliminar", command=self.eliminar_estudiante).place(x=170, y=80)

        ttk.Label(marco_izq, text="Listado:").place(x=10, y=120)

        self.lst = tk.Listbox(marco_izq, height=18, exportselection=False)
        self.lst.place(x=10, y=150, width=290, height=300)
        self.lst.bind("<<ListboxSelect>>", self._al_seleccionar_lista)

        # ----- Panel derecho-----
        marco_der = ttk.LabelFrame(self, text="Notas")
        marco_der.place(x=340, y=10, width=550, height=500)
        ttk.Label(marco_der, text="Estudiante:").place(x=10, y=10)
        self.cmb_estudiante = ttk.Combobox(marco_der, state="readonly", width=35)
        self.cmb_estudiante.place(x=100, y=10)
        self.cmb_estudiante.bind("<<ComboboxSelected>>", self._al_cambiar_combo)
        ttk.Label(marco_der, text="Materia:").place(x=10, y=45)
        self.cmb_materia = ttk.Combobox(marco_der, values=MATERIAS, state="readonly", width=35)
        self.cmb_materia.place(x=100, y=45)
        self.cmb_materia.bind("<<ComboboxSelected>>", self._cargar_notas_existentes)
        fila_base = 90
        self.vars_notas = {
            "parcial1": tk.StringVar(),
            "parcial2": tk.StringVar(),
            "tareas": tk.StringVar(),
            "trabajos": tk.StringVar(),
            "final": tk.StringVar(),
        }

        etiquetas = [
            ("1er Parcial (15%)", "parcial1"),
            ("2do Parcial (15%)", "parcial2"),
            ("Tareas (10%)", "tareas"),
            ("Trabajos (20%)", "trabajos"),
            ("Examen Final (40%)", "final"),
        ]

        for i, (texto, key) in enumerate(etiquetas):
            ttk.Label(marco_der, text=texto).place(x=10, y=fila_base + i*40)
            ttk.Entry(marco_der, textvariable=self.vars_notas[key], width=10).place(x=180, y=fila_base + i*40)

        ttk.Button(marco_der, text="Guardar notas", command=self.guardar_notas).place(x=280, y=fila_base)
        ttk.Button(marco_der, text="Calcular materia", command=self.calcular_materia).place(x=280, y=fila_base+40)
        ttk.Button(marco_der, text="Nota FINAL del estudiante", command=self.calcular_nota_final_estudiante).place(x=280, y=fila_base+80)
        ttk.Button(marco_der, text="Limpiar campos", command=self.limpiar_campos_notas).place(x=280, y=fila_base+120)
        self.txt_resultado = tk.Text(marco_der, height=8, width=62, state="disabled")
        self.txt_resultado.place(x=10, y=360)
        self._cargar_demo()

    def _refrescar_listado(self):
        self.lst.delete(0, tk.END)
        for id_est, info in estudiantes.items():
            self.lst.insert(tk.END, f"{id_est} - {info['nombre']}")
        self._refrescar_combo_estudiantes()

    def _refrescar_combo_estudiantes(self):
        valores = [f"{id_est} - {info['nombre']}" for id_est, info in estudiantes.items()]
        self.cmb_estudiante["values"] = valores
        if valores and not self.cmb_estudiante.get():
            self.cmb_estudiante.current(0)

    def agregar_actualizar_estudiante(self):
        id_est = self.var_id.get().strip()
        nombre = self.var_nombre.get().strip()

        if not id_est or not nombre:
            messagebox.showwarning("Datos incompletos", "Debe indicar ID y Nombre.")
            return

        estudiantes[id_est] = {"nombre": nombre}
        if id_est not in notas:
            notas[id_est] = {}
        self._refrescar_listado()
        messagebox.showinfo("OK", f"Estudiante '{nombre}' registrado/actualizado.")

    def eliminar_estudiante(self):
        seleccion = self.lst.curselection()
        if not seleccion:
            messagebox.showwarning("Seleccione", "Seleccione un estudiante del listado.")
            return
        texto = self.lst.get(seleccion[0])
        id_est = texto.split(" - ")[0]

        if messagebox.askyesno("Confirmar", f"¿Eliminar estudiante {texto}?"):
            estudiantes.pop(id_est, None)
            notas.pop(id_est, None)
            self._refrescar_listado()
            self.cmb_estudiante.set("")
            messagebox.showinfo("Eliminado", "Estudiante eliminado.")

    def _al_seleccionar_lista(self, _event):
        """Cuando seleccionas en la lista, se cargan ID y nombre arriba y se posiciona en el combo."""
        idx = self.lst.curselection()
        if not idx:
            return
        texto = self.lst.get(idx[0])
        id_est, nombre = texto.split(" - ", 1)
        self.var_id.set(id_est)
        self.var_nombre.set(nombre)
        valores = list(self.cmb_estudiante["values"])
        for i, v in enumerate(valores):
            if v.startswith(f"{id_est} - "):
                self.cmb_estudiante.current(i)
                break

#Notas

    def _al_cambiar_combo(self, _event):
        """Al cambiar el estudiante en el combo, limpiamos notas y materia."""
        self.cmb_materia.set("")
        self.limpiar_campos_notas()
        self._mostrar_mensaje("Seleccione una materia y complete/guarde las notas.")

    def _cargar_notas_existentes(self, _event=None):
        """Si existen notas para ese estudiante y materia, cargarlas en los inputs."""
        id_est = self._estudiante_seleccionado_id()
        materia = self.cmb_materia.get()
        if not id_est or not materia:
            return
        reg = notas.get(id_est, {}).get(materia)
        if reg:
            for k in self.vars_notas:
                self.vars_notas[k].set(str(reg.get(k, "")))
            self._mostrar_mensaje(f"Notas cargadas para {materia}.")
        else:
            self.limpiar_campos_notas()
            self._mostrar_mensaje(f"No hay notas guardadas para {materia}.")

    def guardar_notas(self):
        id_est = self._estudiante_seleccionado_id()
        if not id_est:
            messagebox.showwarning("Seleccione", "Seleccione un estudiante en el combo.")
            return
        materia = self.cmb_materia.get()
        if materia not in MATERIAS:
            messagebox.showwarning("Seleccione", "Seleccione una materia válida.")
            return

        try:
            reg = {
                "parcial1": validar_nota(self.vars_notas["parcial1"].get()),
                "parcial2": validar_nota(self.vars_notas["parcial2"].get()),
                "tareas":   validar_nota(self.vars_notas["tareas"].get()),
                "trabajos": validar_nota(self.vars_notas["trabajos"].get()),
                "final":    validar_nota(self.vars_notas["final"].get()),
            }
        except ValueError as e:
            messagebox.showerror("Error de validación", str(e))
            return

        if id_est not in notas:
            notas[id_est] = {}
        notas[id_est][materia] = reg
        self._mostrar_mensaje(f"Notas guardadas para {materia}.")
        messagebox.showinfo("OK", "Notas guardadas correctamente.")

    def calcular_materia(self):
        id_est = self._estudiante_seleccionado_id()
        if not id_est:
            messagebox.showwarning("Seleccione", "Seleccione un estudiante en el combo.")
            return
        materia = self.cmb_materia.get()
        if materia not in MATERIAS:
            messagebox.showwarning("Seleccione", "Seleccione una materia válida.")
            return

        reg = notas.get(id_est, {}).get(materia)
        if not reg:
            messagebox.showwarning("Sin datos", "Guarde primero las notas de esta materia.")
            return

        nota = calcular_nota_ponderada(reg)
        self._mostrar_mensaje(f"{materia} → Nota final: {nota:.2f}/100")
        messagebox.showinfo("Resultado", f"{materia} → {nota:.2f}/100")

    def calcular_nota_final_estudiante(self):
        id_est = self._estudiante_seleccionado_id()
        if not id_est:
            messagebox.showwarning("Seleccione", "Seleccione un estudiante en el combo.")
            return

        nota, n_mats, sin_datos = nota_final_estudiante(id_est)
        nombre = nombre_estudiante(id_est)

        if nota is None:
            self._mostrar_mensaje(f"{nombre} (ID {id_est})\nNo hay notas registradas en ninguna materia.")
            messagebox.showinfo("Nota final", f"{nombre} → sin datos")
            return

        # Final message
        texto = (
            f"Estudiante: {nombre} (ID {id_est})\n"
            f"Nota FINAL del estudiante: {nota:.2f} / 100\n"
            f"Materias consideradas: {n_mats}"
        )
        if sin_datos:
            texto += f"\nSin datos en: {', '.join(sin_datos)}"

        self._mostrar_mensaje(texto)
        messagebox.showinfo("Nota FINAL", f"{nombre} → {nota:.2f}/100")

    def limpiar_campos_notas(self):
        for v in self.vars_notas.values():
            v.set("")

    def _mostrar_mensaje(self, texto):
        self.txt_resultado.config(state="normal")
        self.txt_resultado.delete("1.0", tk.END)
        self.txt_resultado.insert(tk.END, texto)
        self.txt_resultado.config(state="disabled")

    def _estudiante_seleccionado_id(self):
        sel = self.cmb_estudiante.get()
        if not sel or " - " not in sel:
            return None
        return sel.split(" - ", 1)[0]

    def _cargar_demo(self):
        """Carga uno o dos estudiantes de ejemplo para empezar más rápido en clase."""
        estudiantes.clear()
        notas.clear()
        estudiantes["001"] = {"nombre": "Ana Pérez"}
        estudiantes["002"] = {"nombre": "Luis Gómez"}
        notas["001"] = {
            "Matemáticas": {"parcial1": 80, "parcial2": 75, "tareas": 90, "trabajos": 85, "final": 88},
            "Lengua Española": {"parcial1": 78, "parcial2": 82, "tareas": 85, "trabajos": 80, "final": 90},
        }
        notas["002"] = {}
        self._refrescar_listado()


if __name__ == "__main__":
    app = App()
    app.mainloop()