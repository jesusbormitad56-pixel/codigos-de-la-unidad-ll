import numpy as np
from pylatex import Document, Section, NoEscape, Package
from pylatex.utils import italic, bold

# ----------------------------------------------------------------------
# FUNCIONES DE AYUDA PARA LATEX
# ----------------------------------------------------------------------

def format_matrix_latex(matrix_data, mtype='pmatrix'):
    """Genera el código LaTeX para una matriz (con formato 3 decimales)."""
    A_formatted = np.array([["{:.3f}".format(x) for x in row] for row in matrix_data])
    
    # Crea el contenido de la matriz (elementos separados por & y filas por \\)
    content = " \\\\\n".join([" & ".join(row) for row in A_formatted])
    
    # Código LaTeX puro para el entorno pmatrix o matrix
    matrix_latex = f'\\[\\begin{{{mtype}}}\n{content}\n\\end{{{mtype}}}\\]'
    
    # Se añade el prefijo r para evitar warnings de Python sobre backslashes, aunque el código funciona
    return NoEscape(r'{}'.format(matrix_latex)) 

def format_scalar_latex(value):
    """Genera el código LaTeX para un valor escalar (con formato 3 decimales)."""
    return NoEscape(f"${value:.3f}$") # Usando f-string

# ----------------------------------------------------------------------
# CÁLCULOS DE LA INVERSA
# ----------------------------------------------------------------------

def get_submatrix(A, i, j):
    """Retorna la submatriz eliminando la fila i y columna j."""
    return np.delete(np.delete(A, i, axis=0), j, axis=1)

def calcular_matriz_inversa_adjunta(A_input):
    """
    Calcula la inversa de una matriz por el método de la adjunta y genera
    un documento PDF paso a paso.
    """
    A = np.array(A_input, dtype=float)
    n = A.shape[0]

    # Validación
    if n != A.shape[1]:
        return "La matriz no es cuadrada.", None
    if n < 2:
        return "La matriz debe ser de 2x2 o mayor.", None
    
    det_A = np.linalg.det(A)
    if np.isclose(det_A, 0):
        return "El determinante es cero. La matriz es singular y no tiene inversa.", None

    # Inicializar documento PyLaTeX
    doc = Document("matriz_inversa_pasos", 
                   documentclass='article', 
                   fontenc='T1', 
                   inputenc='utf8', 
                   lmodern=True)
    doc.packages.append(Package('amsmath'))
    
    doc.preamble.append(NoEscape(r'\title{Cálculo de la Matriz Inversa ($A^{-1}$)}'))
    doc.preamble.append(NoEscape(r'\author{Jesus hernanadez}'))
    doc.append(NoEscape(r'\maketitle'))

    # 1. Matriz Inicial
    doc.append(Section('1. Matriz Inicial ($A$)', numbering=False))
    doc.append(format_matrix_latex(A, mtype='bmatrix'))
    
    # 2. Determinante
    doc.append(Section(NoEscape(r'2. Cálculo del Determinante ($\det(A)$)'), numbering=False)) # CORREGIDO: Usando NoEscape
    doc.append(NoEscape(f'El determinante de $A$ es: {format_scalar_latex(det_A)}.'))
    
    # 3. Matriz de Cofactores
    doc.append(Section('3. Matriz de Cofactores ($C$)', numbering=False))
    C = np.zeros((n, n))
    
    doc.append(NoEscape(r'Cada cofactor $C_{ij}$ se calcula como $C_{ij} = (-1)^{i+j} \cdot \det(M_{ij})$, donde $M_{ij}$ es la submatriz.'))

    for i in range(n):
        for j in range(n):
            M_ij = get_submatrix(A, i, j)
            det_M_ij = np.linalg.det(M_ij)
            
            # Cálculo del cofactor
            cofactor = ((-1)**(i + j)) * det_M_ij
            C[i, j] = cofactor
            
            # DOCUMENTACIÓN DEL COFACTOR ESPECÍFICO (CORRECCIÓN CLAVE USANDO F-STRINGS)
            sign = '+' if (i + j) % 2 == 0 else '-'
            
            # Línea original con el error:
            # doc.append(NoEscape(r'\subsection*{Cofactor $C_{{{},{}}}$ (Signo: {})}'.format(i+1, j+1, sign))) 
            
            # CORRECCIÓN: Usando f-string con doble llave para el subíndice de LaTeX
            doc.append(NoEscape(f'\\subsection*{{Cofactor $C_{{{i+1},{j+1}}}$ (Signo: {sign})}}'))
            
            doc.append(NoEscape(r'Submatriz $M_{{{},{}}}$:'.format(i+1, j+1)))
            doc.append(format_matrix_latex(M_ij, mtype='bmatrix'))
            
            # Generar la línea de cálculo
            # CORRECCIÓN: Usando f-string con doble llave para el subíndice de LaTeX
            calculation_line = f'C_{{{i+1},{j+1}}} = {sign} \\cdot \det(M_{{{i+1},{j+1}}}) = {sign} \\cdot {det_M_ij:.3f} = {cofactor:.3f}'
            doc.append(NoEscape(f'$$ {calculation_line} $$'))
            
    # Mostrar la matriz de cofactores completa
    doc.append(NoEscape(r'\vspace{0.5cm}'))
    doc.append(NoEscape(bold('Matriz de Cofactores Final ($C$):')))
    doc.append(format_matrix_latex(C, mtype='pmatrix'))

    # 4. Matriz Adjunta
    doc.append(Section(NoEscape(r'4. Matriz Adjunta ($\operatorname{adj}(A)$)'), numbering=False)) # CORREGIDO: Usando NoEscape
    Adj_A = C.T # La adjunta es la transpuesta de la matriz de cofactores
    doc.append(NoEscape(r'La matriz Adjunta es la transpuesta de la Matriz de Cofactores ($C^T$):'))
    doc.append(format_matrix_latex(Adj_A, mtype='pmatrix'))
    
    # 5. Matriz Inversa
    doc.append(Section('5. Matriz Inversa ($A^{-1}$)', numbering=False))
    A_inv = (1 / det_A) * Adj_A
    
    # CORRECCIÓN: Usando f-string
    doc.append(NoEscape(f'El cálculo final es: $$ A^{{-1}} = \\frac{{1}}{{\det(A)}} \\cdot \operatorname{{adj}}(A) = \\frac{{1}}{{{det_A:.3f}}} \\cdot \operatorname{{adj}}(A) $$'))
    
    doc.append(NoEscape(bold('Matriz Inversa Final ($A^{-1}$):')))
    doc.append(format_matrix_latex(A_inv, mtype='pmatrix'))

    # 6. Generar PDF
    try:
        pdf_path = doc.generate_pdf(filepath="matriz_inversa_pasos", clean_tex=False)
        return "Éxito", f"Documento PDF generado exitosamente: {pdf_path}.pdf"
    except Exception as e:
        return "Fallo en la generación del PDF. Revisa MiKTeX/pdflatex.", str(e)

# ----------------------------------------------------------------------
# EJECUCIÓN DEL PROGRAMA
# ----------------------------------------------------------------------

if __name__ == '__main__':
    # Matriz de ejemplo (cambia esta matriz por la que necesites)
    A_ejemplo = [[1, 2, 3],
                 [0, 1, 4],
                 [5, 6, 0]]
    
    resultado, mensaje = calcular_matriz_inversa_adjunta(A_ejemplo)
    
    print(f"\nResultado: {resultado}")
    print(f"Mensaje: {mensaje}")
    
    if resultado == "Éxito":
        print("\nVerifica la matriz inversa usando NumPy (debe coincidir):")
        A_inv_np = np.linalg.inv(A_ejemplo)
        print(A_inv_np.round(3))