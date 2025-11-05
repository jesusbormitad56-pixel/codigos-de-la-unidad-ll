import numpy as np  # Importa la librería NumPy para operaciones de matrices
from pylatex import Document, Section, NoEscape, Package  # Componentes de PyLaTeX para estructurar el PDF
from pylatex.utils import italic, bold  # Funciones para aplicar formato de cursiva y negrilla
import os  # Módulo para interactuar con el sistema operativo (aunque no se usa directamente en la lógica principal)

# ----------------------------------------------------------------------
# FUNCIÓN PRINCIPAL
# ----------------------------------------------------------------------

def calcular_determinante_gauss(A_input):
    """
    Calcula el determinante de una matriz A usando eliminación de Gauss.
    Genera un documento PDF con los pasos.
    """
    
    # 1. Preparación y configuración inicial
    A = np.array(A_input, dtype=float)  # Convierte la lista de entrada a un array NumPy de tipo flotante
    n = A.shape[0]  # Obtiene la dimensión de la matriz (asume que es cuadrada)
    det_factor = 1  # Factor inicial para el determinante (cambia a -1 con cada intercambio de fila)
    
    print("Matriz de entrada A:")  # Imprime la matriz en la consola (debug/informativo)
    print(A)

    # Inicializar documento PyLaTeX
    doc = Document("determinante_gauss",  # Nombre base del archivo de salida (sin extensión)
                    documentclass='article',  # Tipo de documento LaTeX
                    fontenc='T1',  # Configuración de fuente
                    inputenc='utf8',  # Codificación de entrada (soporte para caracteres especiales)
                    lmodern=True)  # Tipo de fuente
    
    # Carga de paquetes en el preámbulo
    doc.packages.append(Package('amsmath'))  # Añade el paquete amsmath para fórmulas avanzadas
    
    doc.preamble.append(NoEscape(r'\title{Cálculo del Determinante por Eliminación de Gauss}')) # Establece el título del documento
    doc.preamble.append(NoEscape(r'\author{Jesus hernanadez}'))
    doc.append(NoEscape(r'\maketitle')) # Genera el título y autor en el documento
    
    doc.append(Section('Matriz Inicial', numbering=False)) # Crea una sección para la matriz original
    doc.append(NoEscape(r'La matriz inicial $A$ es:')) # Texto descriptivo

    # -------------------------------------------------------------
    # FUNCIÓN AUXILIAR INTERNA para formatear la matriz en LaTeX
    # -------------------------------------------------------------
    def format_matrix_and_dump(matrix_data):
        """Formatea la matriz a 2 decimales y genera el código LaTeX (pmatrix)."""
        
        # 1. Formatear a strings con dos decimales y unir las columnas con '&'
        A_formatted = [" & ".join(["{:.2f}".format(x) for x in row]) for row in matrix_data]
        content = "\\\\\n".join(A_formatted) # Une las filas con '\\'
        
        # 2. Generar el código LaTeX PURE del entorno pmatrix (matriz entre paréntesis)
        matrix_latex = f'\\[\\begin{{pmatrix}}\n{content}\n\\end{{pmatrix}}\\]'
        
        return NoEscape(matrix_latex) # Retorna el código LaTeX sin que sea interpretado por PyLaTeX
            
    doc.append(format_matrix_and_dump(A)) # Inserta la matriz inicial en el PDF
    
    doc.append(Section('Pasos de la Eliminación de Gauss', numbering=False)) # Comienza la sección de los pasos

    # 2. Algoritmo de Eliminación de Gauss con documentación
    for i in range(n):
        # --- Bucle de Pivotaje Parcial ---
        pivot_row = i  # Inicializa la fila pivote actual
        for k in range(i + 1, n):
            # Busca la fila con el valor absoluto más grande en la columna 'i' (pivotaje)
            if abs(A[k, i]) > abs(A[pivot_row, i]):
                pivot_row = k

        # --- Intercambio de Filas ---
        if pivot_row != i:
            A[[i, pivot_row]] = A[[pivot_row, i]]  # Intercambia la fila 'i' con la fila 'pivot_row'
            det_factor *= -1  # El determinante cambia de signo con el intercambio
            
            # Documentación del intercambio (Subsección 1)
            # Usa f-string y format() para construir el título de la subsección con los números de fila
            doc.append(NoEscape(r'\subsection*{{Paso {}.1: Intercambio de Fila {} y Fila {}}}'.format(i+1, i+1, pivot_row+1)))
            
            doc.append(NoEscape(r'El factor del determinante se multiplica por $-1$.'))
            doc.append(format_matrix_and_dump(A)) # Muestra la matriz después del intercambio

        # --- Verificación de Pivote Cero ---
        if A[i, i] == 0:
            doc.append(NoEscape(r'\subsection*{Matriz Singular}'))
            
            # Formato de mensaje de error con la posición del pivote cero
            error_message = r'El pivote $a_{{{},{}}}$ es cero, por lo que la matriz es singular y $\det(A) = 0$.'.format(i+1, i+1)
            doc.append(NoEscape(error_message))
            
            # Intenta generar el PDF y luego retorna 0 (Determinante = 0)
            try:
                doc.generate_pdf(clean_tex=False)
            except:
                pass 
            return 0, None # Retorna determinante cero y ruta nula
            
        # --- Bucle de Eliminación Gaussiana ---
        for j in range(i + 1, n):
            factor = A[j, i] / A[i, i]  # Calcula el factor de multiplicación para hacer cero la posición A[j, i]
            A[j, i:] -= factor * A[i, i:]  # Operación de fila: Fila_j = Fila_j - factor * Fila_i
            
            # Documentación del paso de reducción (Subsección 2)
            # Muestra la operación de fila realizada
            doc.append(NoEscape(r'\subsection*{{Paso {}.2: Fila {} $\leftarrow$ Fila {} - ({:.2f}) $\times$ Fila {}}}'.format(
                i+1, j+1, j+1, factor, i+1)))
            
            doc.append(format_matrix_and_dump(A)) # Muestra el estado actual de la matriz
            
    doc.append(Section('Cálculo Final del Determinante', numbering=False)) # Nueva sección para el resultado
    
    # 3. Cálculo final del determinante
    product_diag = np.prod(np.diag(A)) # Multiplica todos los elementos de la diagonal principal (det de la triangular)
    det = det_factor * product_diag # Determinante final = (factor de signo) * (producto de diagonal)
    
    # Crea una cadena con los elementos de la diagonal separados por 'multiplicación' (para LaTeX)
    diag_str = " \\cdot ".join(["{:.2f}".format(A[k, k]) for k in range(n)])
    
    doc.append(NoEscape(r'La matriz triangular superior $U$ es:'))
    doc.append(format_matrix_and_dump(A)) # Muestra la matriz final triangular
    
    doc.append(NoEscape(r'El determinante de $U$ es el producto de los elementos de la diagonal:'))
    doc.append(NoEscape(f'$$ \det(U) = {diag_str} = {product_diag:.2f} $$')) # Muestra la fórmula del producto de la diagonal
    
    doc.append(NoEscape(r'El determinante de $A$ es:'))
    doc.append(NoEscape(f'$$ \det(A) = ({det_factor:.0f}) \\cdot \det(U) = ({det_factor:.0f}) \\cdot ({product_diag:.2f}) = {det:.2f} $$')) # Muestra el cálculo final

    # 4. Generar PDF
    try:
        # Intenta generar el PDF en la ruta especificada.
        # Es importante tener un compilador LaTeX (como MiKTeX) instalado para que esto funcione.
        pdf_path = doc.generate_pdf(filepath=r"C:\Users\USUARIO\Downloads\determinante_gauss", clean_tex=False)
        print(f"\n✅ Documento PDF generado exitosamente en: C:\\Users\\USUARIO\\Downloads\\determinante_gauss.pdf")
        return det, pdf_path # Retorna el determinante y la ruta del archivo
    except Exception as e:
        # Captura errores si la compilación de LaTeX falla
        print("\n❌ FALLO EN LA GENERACIÓN DEL PDF.")
        print(f"Error: {e}")
        return det, None # Retorna el determinante calculado, pero sin ruta

# Matriz de ejemplo (la de tus logs)
A_ejemplo = [[2.0, 1.0, 0.0, 0.0],
             [4.0, 3.0, 1.0, 0.0],
             [6.0, 5.0, 4.0, 1.0],
             [8.0, 7.0, 6.0, 5.0]]

# Ejecución
if __name__ == '__main__':
    # Bloque estándar para ejecutar el código solo cuando el script es llamado directamente
    final_det, final_path = calcular_determinante_gauss(A_ejemplo)
    
    if final_path:
        print(f"El determinante final de la matriz es: {final_det:.2f}")