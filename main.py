import tkinter as tk
from tkinter import messagebox, scrolledtext
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure
import sympy as sp
import itertools

def graficar_inecuaciones():
    texto = entrada.get("1.0", tk.END).strip()
    if not texto:
        messagebox.showwarning("Aviso", "Por favor, ingresa al menos una inecuación.")
        return

    x, y = sp.symbols('x y')
    inecuaciones = [linea.strip() for linea in texto.splitlines() if linea.strip()]

    # Rango de dibujo
    x_vals = np.linspace(-30, 30, 800)
    y_vals = np.linspace(-30, 30, 800)
    X, Y = np.meshgrid(x_vals, y_vals)

    region_total = np.ones_like(X, dtype=bool)
    colores = ['red', 'blue', 'green', 'orange', 'purple', 'brown', 'cyan', 'magenta', 'pink', 'darkred']
    
    # Limpiar gráfico anterior
    for widget in frame_grafico.winfo_children():
        widget.destroy()
    
    # Crear nueva figura
    fig = Figure(figsize=(8, 6), dpi=100)
    ax = fig.add_subplot(111)
    
    leyenda_labels = []
    ecuaciones = []
    regiones_individuales = []
    
    # Limpiar área de resultados
    resultado_texto.delete("1.0", tk.END)
    resultado_texto.insert("1.0", "=== INTERCEPTOS CON LOS EJES ===\n\n")

    for i, ineq in enumerate(inecuaciones):
        try:
            # Procesar multiplicación implícita
            ineq_procesada = ineq.replace(' ', '')
            temp = ''
            for j in range(len(ineq_procesada)):
                char = ineq_procesada[j]
                if j > 0:
                    prev = ineq_procesada[j-1]
                    if (prev.isdigit() and char.isalpha()) or \
                       (prev.isalpha() and char.isdigit()) or \
                       (prev == ')' and (char.isalpha() or char.isdigit())) or \
                       (prev.isalpha() and char == '(') or \
                       (prev.isdigit() and char == '('):
                        temp += '*'
                temp += char
            ineq_procesada = temp

            # Detectar operador
            if '>=' in ineq_procesada:
                op = '>='
            elif '<=' in ineq_procesada:
                op = '<='
            elif '>' in ineq_procesada:
                op = '>'
            elif '<' in ineq_procesada:
                op = '<'
            else:
                messagebox.showerror("Error", f"Inecuación inválida (falta operador): {ineq}")
                return

            partes = ineq_procesada.split(op)
            if len(partes) != 2:
                messagebox.showerror("Error", f"Formato inválido: {ineq}")
                return

            izquierda = sp.sympify(partes[0])
            derecha = sp.sympify(partes[1])
            expr = izquierda - derecha

            # Calcular interceptos
            resultado_texto.insert(tk.END, f"Inecuación {i+1}: {ineq}\n", "titulo")
            
            # Intercepto con eje X
            try:
                intercepto_x = sp.solve(expr.subs(y, 0), x)
                if intercepto_x:
                    x_val = float(intercepto_x[0])
                    resultado_texto.insert(tk.END, f"  • Eje X (y=0): x = {x_val:.2f}  →  ({x_val:.2f}, 0)\n")
                else:
                    resultado_texto.insert(tk.END, f"  • Eje X: No hay intercepto\n")
            except:
                resultado_texto.insert(tk.END, f"  • Eje X: No se pudo calcular\n")
            
            # Intercepto con eje Y
            try:
                intercepto_y = sp.solve(expr.subs(x, 0), y)
                if intercepto_y:
                    y_val = float(intercepto_y[0])
                    resultado_texto.insert(tk.END, f"  • Eje Y (x=0): y = {y_val:.2f}  →  (0, {y_val:.2f})\n")
                else:
                    resultado_texto.insert(tk.END, f"  • Eje Y: No hay intercepto\n")
            except:
                resultado_texto.insert(tk.END, f"  • Eje Y: No se pudo calcular\n")
            
            resultado_texto.insert(tk.END, "\n")

            f = sp.lambdify((x, y), expr, 'numpy')
            Z = f(X, Y)
            Z = np.nan_to_num(Z, nan=0.0, posinf=0.0, neginf=0.0)

            # Determinar región
            if op == '>=':
                region = Z >= 0
            elif op == '<=':
                region = Z <= 0
            elif op == '>':
                region = Z > 0
            else:
                region = Z < 0

            ecuaciones.append((sp.Eq(izquierda, derecha), op, expr))
            regiones_individuales.append((f, op, expr))
            
            region_total &= region
            leyenda_labels.append(f'{ineq}')

        except Exception as e:
            messagebox.showerror("Error", f"Error al procesar: {ineq}\n{str(e)}")
            return

    # === Dibujar líneas ===
    for i, (ineq, (f, op, expr)) in enumerate(zip(inecuaciones, regiones_individuales)):
        color = colores[i % len(colores)]
        Z = f(X, Y)
        Z = np.nan_to_num(Z, nan=0.0)

        # Dibujar línea del contorno
        ax.contour(X, Y, Z, levels=[0], colors=[color],
                   linewidths=2, linestyles='solid' if '=' in op else 'dashed')

        # === Agregar flechas de dirección simplificadas ===
        # En lugar de usar contornos complejos, usaremos puntos específicos
        # Buscar puntos en la línea para colocar flechas
        for x_test in [-10, -5, 0, 5, 10]:
            try:
                # Resolver para y cuando x = x_test
                sol_y = sp.solve(expr.subs(x, x_test), y)
                if sol_y:
                    y_val = float(sol_y[0])
                    if -30 <= y_val <= 30:
                        # Calcular dirección basada en la inecuación
                        test_x, test_y = x_test, y_val
                        
                        # Punto de prueba perpendicular a la línea
                        if abs(expr.diff(x).subs({x: test_x, y: test_y})) > abs(expr.diff(y).subs({x: test_x, y: test_y})):
                            # La línea es más vertical, probar en x
                            test_point_x = test_x + 1
                            test_point_y = test_y
                        else:
                            # La línea es más horizontal, probar en y
                            test_point_x = test_x
                            test_point_y = test_y + 1
                        
                        # Evaluar la expresión en el punto de prueba
                        val_test = f(test_point_x, test_point_y)
                        
                        # Determinar dirección de la flecha
                        dx, dy = 0, 0
                        if abs(expr.diff(x).subs({x: test_x, y: test_y})) > abs(expr.diff(y).subs({x: test_x, y: test_y})):
                            # Flecha horizontal
                            if (op in ['>', '>='] and val_test > 0) or (op in ['<', '<='] and val_test < 0):
                                dx, dy = 0.8, 0
                            else:
                                dx, dy = -0.8, 0
                        else:
                            # Flecha vertical
                            if (op in ['>', '>='] and val_test > 0) or (op in ['<', '<='] and val_test < 0):
                                dx, dy = 0, 0.8
                            else:
                                dx, dy = 0, 0.8

                        ax.arrow(test_x, test_y, dx, dy,
                                 head_width=0.4, head_length=0.6,
                                 fc=color, ec=color, alpha=0.6)
            except:
                continue

    # === Sombrear región factible ===
    ax.imshow(region_total, extent=(-30, 30, -30, 30), origin='lower',
              alpha=0.3, cmap='Greens', aspect='auto')

    # Encontrar centro aproximado de la región para el texto
    if np.any(region_total):
        ys, xs = np.where(region_total)
        if len(xs) > 0 and len(ys) > 0:
            cx = x_vals[int(np.median(xs))]
            cy = y_vals[int(np.median(ys))]
            xlim = ax.get_xlim()
            ylim = ax.get_ylim()
            cx = np.clip(cx, xlim[0] + 3, xlim[1] - 4)
            cy = np.clip(cy, ylim[0] + 3, ylim[1] - 4)
            
            ax.text(cx, cy, "Zona factible\nde solución",
                    fontsize=9, color='darkgreen', fontweight='bold',
                    ha='center', va='center',
                    bbox=dict(boxstyle='round,pad=0.5', facecolor='white', alpha=0.8, edgecolor='green'))

    # === Calcular intersecciones (vértices) ===
    puntos_interseccion = set()
    for (eq1, op1, expr1), (eq2, op2, expr2) in itertools.combinations(ecuaciones, 2):
        try:
            sol = sp.solve((eq1, eq2), (x, y))
            if sol:
                if isinstance(sol, dict):
                    if x in sol and y in sol:
                        px, py = float(sol[x]), float(sol[y])
                    else:
                        continue
                elif isinstance(sol, list) and len(sol) > 0:
                    if isinstance(sol[0], tuple) and len(sol[0]) == 2:
                        px, py = float(sol[0][0]), float(sol[0][1])
                    else:
                        # Intentar extraer valores de otra forma
                        try:
                            px = float(sol[0].get(x, 0))
                            py = float(sol[0].get(y, 0))
                        except:
                            continue
                else:
                    continue
                    
                # Verificar si el punto está en la región factible
                if -30 <= px <= 30 and -30 <= py <= 30:
                    en_region = True
                    for func, operador, expr_func in regiones_individuales:
                        val = func(px, py)
                        if operador == '>=':
                            en_region &= val >= -1e-6
                        elif operador == '<=':
                            en_region &= val <= 1e-6
                        elif operador == '>':
                            en_region &= val > -1e-6
                        else:
                            en_region &= val < 1e-6
                    if en_region:
                        puntos_interseccion.add((round(px, 2), round(py, 2)))
        except Exception as e:
            continue

    # Mostrar puntos en el texto
    if puntos_interseccion:
        resultado_texto.insert(tk.END, "=== VÉRTICES DE LA REGIÓN FACTIBLE ===\n\n", "titulo")
        for idx, (px, py) in enumerate(sorted(puntos_interseccion), 1):
            resultado_texto.insert(tk.END, f"Punto {idx}: ({px:.2f}, {py:.2f})\n")
    
    # Dibujar puntos en el gráfico
    for (px, py) in puntos_interseccion:
        ax.plot(px, py, 'ro', markersize=8, zorder=5)
        ax.text(px + 0.5, py + 0.5, f"({px:.2f}, {py:.2f})", 
                fontsize=8, color='darkred', fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.3', facecolor='yellow', alpha=0.7))

    # === Configuración general del gráfico ===
    ax.set_title("Sistema de Inecuaciones - Región Factible", fontsize=14, fontweight='bold', pad=15)
    ax.set_xlabel("x", fontsize=11, fontweight='bold')
    ax.set_ylabel("y", fontsize=11, fontweight='bold')
    ax.grid(True, alpha=0.3, linestyle='-')
    
    # Solo agregar leyenda si hay elementos
    if leyenda_labels:
        ax.legend(leyenda_labels, loc='upper right', fontsize=9, framealpha=0.9)
    
    ax.set_xlim(-20, 20)
    ax.set_ylim(-20, 20)
    ax.axhline(0, color='black', linewidth=1.2)
    ax.axvline(0, color='black', linewidth=1.2)
    ax.set_xticks(np.arange(-20, 21, 5))
    ax.set_yticks(np.arange(-20, 21, 5))

    fig.tight_layout()

    # --- Integración con Tkinter ---
    canvas = FigureCanvasTkAgg(fig, master=frame_grafico)
    canvas.draw()
    canvas_widget = canvas.get_tk_widget()
    canvas_widget.pack(fill="both", expand=True)

    # Toolbar
    toolbar = NavigationToolbar2Tk(canvas, frame_grafico)
    toolbar.update()
    toolbar.pack(side="bottom", fill="x")

    # --- ZOOM con la rueda del mouse ---
    def zoom(event):
        scale_factor = 1.2
        # Convertir coordenadas del mouse a coordenadas de datos
        inv = ax.transData.inverted()
        xdata, ydata = inv.transform((event.x, event.y))
        
        cur_xlim = ax.get_xlim()
        cur_ylim = ax.get_ylim()

        # Determinar dirección del zoom
        if event.delta > 0 or (hasattr(event, 'num') and event.num == 4):
            scale = 1 / scale_factor
        elif event.delta < 0 or (hasattr(event, 'num') and event.num == 5):
            scale = scale_factor
        else:
            scale = 1.0

        new_width = (cur_xlim[1] - cur_xlim[0]) * scale
        new_height = (cur_ylim[1] - cur_ylim[0]) * scale

        relx = (cur_xlim[1] - xdata) / (cur_xlim[1] - cur_xlim[0])
        rely = (cur_ylim[1] - ydata) / (cur_ylim[1] - cur_ylim[0])

        ax.set_xlim([xdata - new_width * (1 - relx), xdata + new_width * relx])
        ax.set_ylim([ydata - new_height * (1 - rely), ydata + new_height * rely])
        fig.canvas.draw_idle()


    canvas_widget.bind("<MouseWheel>", zoom)
    canvas_widget.bind("<Button-4>", zoom)  # Para Linux
    canvas_widget.bind("<Button-5>", zoom)  # Para Linux

# --- Interfaz principal ---
ventana = tk.Tk()
ventana.title("Sistema de Inecuaciones Lineales")
ventana.geometry("1400x750")

frame_izquierdo = tk.Frame(ventana, width=550)
frame_izquierdo.pack(side="left", fill="both", padx=10, pady=10)
frame_izquierdo.pack_propagate(False)

etiqueta = tk.Label(frame_izquierdo, 
                   text="Sistema de Inecuaciones Lineales\n\n" +
                        "EJEMPLO:\n" +
                        "15*x + 11*y < 32\n" +
                        "-9*x + 7*y > 8\n" +
                        "-3*x + 4*y < -24\n" +
                        "• Usa * para multiplicación\n" +
                        "• Variables: x, y | Operadores: <, >, <=, >=", 
                   justify="left", font=("Arial", 9))
etiqueta.pack(pady=5)

tk.Label(frame_izquierdo, text="Ingresa las inecuaciones:", font=("Arial", 10, "bold")).pack(anchor="w")
entrada = tk.Text(frame_izquierdo, height=6, width=65, font=("Courier", 10))
entrada.pack(pady=5)
entrada.insert("1.0", "15*x + 11*y < 32\n-9*x + 7*y > 8\n-3*x + 4*y < -24")

boton = tk.Button(frame_izquierdo, text="Graficar Sistema", command=graficar_inecuaciones, 
                 bg="#2E7D32", fg="white", font=("Arial", 11, "bold"), 
                 padx=20, pady=8, cursor="hand2")
boton.pack(pady=10)

tk.Label(frame_izquierdo, text="Interceptos y Vértices:", font=("Arial", 10, "bold")).pack(anchor="w")
resultado_texto = scrolledtext.ScrolledText(frame_izquierdo, height=20, width=65, 
                                           font=("Courier", 9), bg="#f0f0f0")
resultado_texto.pack(pady=5)
resultado_texto.tag_config("titulo", font=("Courier", 9, "bold"), foreground="#1565C0")

frame_derecho = tk.Frame(ventana, bg="white")
frame_derecho.pack(side="right", fill="both", expand=True, padx=10, pady=10)

tk.Label(frame_derecho, text="Gráfico del Sistema", font=("Arial", 12, "bold"), bg="white").pack(pady=5)
frame_grafico = tk.Frame(frame_derecho, bg="white")
frame_grafico.pack(fill="both", expand=True)

label_inicial = tk.Label(frame_grafico,     
                        text=" Presiona 'Graficar Sistema' para visualizar",
                        font=("Arial", 12), fg="gray", bg="white")
label_inicial.pack(expand=True)

ventana.mainloop()