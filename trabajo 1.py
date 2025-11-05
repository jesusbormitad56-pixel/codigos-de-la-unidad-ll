# =============================================
# PROGRAMA: Generación de matrices aleatorias y exportación a LaTeX
# Autor: Jesús Hernández
# Descripción: Genera un PDF con ejemplos de matrices aleatorias
#              usando NumPy y exportándolas a LaTeX con PyLaTeX.
# =============================================

# Importamos las librerías necesarias
import numpy as np # Importa NumPy, esencial para crear y manipular arrays (matrices) de forma eficiente.
from pylatex import Document, Section, Math, NoEscape # Importa clases clave de PyLaTeX para la estructura del documento.
import random # Importa la librería 'random' para poder elegir un tipo de matriz al azar.

# --------------------------------------------------
# FUNCIONES DE GENERACIÓN DE MATRICES (Lógica de NumPy)
# --------------------------------------------------

def matriz_fila(n):
    """Genera una matriz fila de tamaño 1 x n"""
    # np.random.randint(0, 10, (1, n)): Crea una matriz 1xN con enteros entre 0 y 9.
    return np.random.randint(0, 10, (1, n)) 

def matriz_columna(n):
    """Genera una matriz columna de tamaño n x 1"""
    # Crea una matriz Nx1.
    return np.random.randint(0, 10, (n, 1)) 

def matriz_cuadrada(n):
    """Genera una matriz cuadrada de tamaño n x n"""
    # Crea una matriz NxN.
    return np.random.randint(0, 10, (n, n)) 

def matriz_rectangular(filas, columnas):
    """Genera una matriz rectangular de tamaño filas x columnas"""
    # Crea una matriz con dimensiones diferentes.
    return np.random.randint(0, 10, (filas, columnas)) 

def matriz_diagonal(n):
    """Genera una matriz diagonal (solo elementos en la diagonal principal)"""
    diag = np.random.randint(0, 10, n) # Genera los elementos de la diagonal.
    return np.diag(diag) # np.diag: Construye la matriz con esos elementos en la diagonal.

def matriz_triangular_superior(n):
    """Genera una matriz triangular superior"""
    m = np.random.randint(0, 10, (n, n)) # Crea la matriz base cuadrada.
    return np.triu(m) # np.triu: Deja solo la diagonal y los elementos superiores, el resto son ceros.

def matriz_triangular_inferior(n):
    """Genera una matriz triangular inferior"""
    m = np.random.randint(0, 10, (n, n)) # Crea la matriz base cuadrada.
    return np.tril(m) # np.tril: Deja solo la diagonal y los elementos inferiores, el resto son ceros.

def matriz_identidad(n):
    """Genera la matriz identidad de tamaño n"""
    return np.eye(n, dtype=int) # np.eye: Crea la matriz identidad (unos en la diagonal, ceros fuera).

def matriz_nula(filas, columnas):
    """Genera una matriz nula (todos sus elementos son ceros)"""
    return np.zeros((filas, columnas), dtype=int) # np.zeros: Crea una matriz llena de ceros.

# --------------------------------------------------
# FUNCIÓN PARA GENERAR EL DOCUMENTO LATEX (El Motor de PyLaTeX)
# --------------------------------------------------

def generar_documento(tipo_matriz):
    """
    Genera un documento PDF en LaTeX con la matriz aleatoria seleccionada.
    """

    doc = Document("matriz_generada") # Document("nombre"): Inicializa un nuevo documento de PyLaTeX.
    matriz = None # Variable que almacenará el array de NumPy generado.

    # with doc.create(Section(...)): Crea un bloque de contenido que se convierte en una sección en LaTeX.
    with doc.create(Section(f"Matriz generada ({tipo_matriz})")): 

        # --- Lógica de selección y generación de matriz (Usa operadores IF-ELIF) ---
        # El código verifica qué 'tipo_matriz' se seleccionó y llama a la función correspondiente.
        if tipo_matriz == "fila":
            matriz = matriz_fila(5)
        elif tipo_matriz == "columna":
            matriz = matriz_columna(5)
        elif tipo_matriz == "cuadrada":
            matriz = matriz_cuadrada(4)
        elif tipo_matriz == "rectangular":
            matriz = matriz_rectangular(3, 5)
        elif tipo_matriz == "diagonal":
            matriz = matriz_diagonal(4)
        elif tipo_matriz == "triangular superior":
            matriz = matriz_triangular_superior(4)
        elif tipo_matriz == "triangular inferior":
            matriz = matriz_triangular_inferior(4)
        elif tipo_matriz == "identidad":
            matriz = matriz_identidad(4)
        elif tipo_matriz == "nula":
            matriz = matriz_nula(3, 5)
        else:
            # Si el tipo no existe, genera una excepción (error) para detener el programa.
            raise ValueError("Tipo de matriz no reconocido.")

        # print(): Muestra el array generado en la consola de Python (para verificar).
        print(f"\nMatriz generada ({tipo_matriz}):\n", matriz)

        # -------------------------------------------------------------------
        # CONVERSIÓN DE NUMPY A CÓDIGO LATEX (BLOQUE CRÍTICO)
        # -------------------------------------------------------------------
        
        try:
            # try: Intenta ejecutar el código de conversión. Si falla, el bloque 'except' se activa.
            matriz_np = np.atleast_2d(matriz) # np.atleast_2d: Asegura que el array tenga al menos 2 dimensiones (necesario para la matriz LaTeX).
            
            # BLOQUE GENERADOR DE STRING: Convierte la matriz de números a un formato legible por LaTeX.
            matriz_str = '\n'.join(
                # row in matriz_np: Itera sobre cada fila del array.
                ' & '.join(map(str, row)) + r' \\' 
                for row in matriz_np
            )
            
            # removesuffix: Elimina el último salto de línea (\\) que es un error de sintaxis en LaTeX.
            matriz_str = matriz_str.removesuffix(r' \\')

            # NoEscape: Envuelve el string de LaTeX para que PyLaTeX lo inyecte directamente.
            # \begin{pmatrix}...\end{pmatrix}: Es el entorno de matriz de LaTeX que usa paréntesis.
            latex_matrix_content = NoEscape(
                r'\begin{pmatrix}' + '\n' + matriz_str + '\n' + r'\end{pmatrix}'
            )
            
        except Exception as e:
            # except Exception as e: Captura cualquier error ocurrido en el bloque 'try'.
            print(f"Error al generar el string LaTeX de la matriz: {e}")
            raise # Detiene la ejecución y muestra el error.

        # with doc.create(Math()): Crea un entorno matemático centrado en el documento.
        with doc.create(Math()):
            # doc.append(): Inserta el string LaTeX generado (la matriz) dentro del entorno Math.
            doc.append(latex_matrix_content)


    # --------------------------------------------------
    # COMPILACIÓN DEL DOCUMENTO
    # --------------------------------------------------
    try:
        print("\nIntentando compilar el PDF con 'pdflatex'...")
        # doc.generate_pdf(): Llama al compilador (pdflatex) para generar el archivo PDF.
        doc.generate_pdf("matriz_generada", clean_tex=False, compiler='pdflatex')
        print("Éxito: PDF generado como 'matriz_generada.pdf'")
    except Exception as e:
        print("\nFALLO CRÍTICO EN LA COMPILACIÓN DEL PDF.")
        print(f"Error detallado: {e}")
        print("Revisa la instalación de pdflatex y sus dependencias.")


# --------------------------------------------------
# PROGRAMA PRINCIPAL (Punto de entrada)
# --------------------------------------------------

if __name__ == "__main__": # if __name__ == "__main__": Ejecuta el código solo si el archivo se llama directamente (no si se importa).
    tipos = [
        "fila", "columna", "cuadrada", "rectangular", "diagonal",
        "triangular superior", "triangular inferior", "identidad", "nula"
    ] # Lista de todas las opciones válidas.

    tipo_elegido = random.choice(tipos) # random.choice(): Selecciona un elemento al azar de la lista 'tipos'.
    print(f"Tipo de matriz seleccionado: {tipo_elegido}")

    generar_documento(tipo_elegido) # Llama a la función principal para iniciar la generación y compilación.