import pandas as pd
import requests
from fpdf import FPDF
from io import BytesIO

# Configura el archivo CSV de entrada y el archivo PDF de salida
csv_file = 'datos.csv'
pdf_file = 'libros.pdf'

# Configura el PDF
class PDF(FPDF):
    def header(self):
        self.set_font('FreeSerif', 'B', 14)
    
    def chapter_title(self, title):
        self.set_font('FreeSerif', 'B', 14)  # Título en negrita a 14 pt
        self.cell(0, 10, title, 0, 1, 'L')
        self.ln(4)
    
    def chapter_body_with_image(self, body, img_data):
        # Añade la imagen
        self.image(img_data, x=10, y=self.get_y(), w=50)
        
        # Establece la posición de inicio del texto a la derecha de la imagen
        self.set_xy(65, self.get_y())  # Ajusta la coordenada X según el ancho de la imagen
        
        # Establece la fuente normal a 12 pt para el cuerpo
        self.set_font('FreeSerif', '', 12)
        
        # Añade el texto
        self.multi_cell(0, 10, body)
        self.ln()

# Crea el objeto PDF
pdf = PDF()

# Añade la fuente Unicode (asegúrate de que las rutas sean correctas)
pdf.add_font('FreeSerif', '', '/Users/raquelblanco/Documents/proyecto-sinopsis/freeserif/FreeSerif.ttf', uni=True)
pdf.add_font('FreeSerif', 'B', '/Users/raquelblanco/Documents/proyecto-sinopsis/freeserif/FreeSerifBold.ttf', uni=True)

# Lee el archivo CSV con la codificación correcta
df = pd.read_csv(csv_file, encoding='utf-8')

# Itera sobre las filas del DataFrame
for index, row in df.iterrows():

    # Añade un salto de página antes de cada título
    pdf.add_page()

    title = row['Titulo']
    synopsis = row['Sinopsis']
    image_url = row['Imagen']

    # Añade el título del libro
    pdf.chapter_title(title)

    # Descarga la imagen
    try:
        response = requests.get(image_url)
        img_data = BytesIO(response.content)
        
        # Añade la imagen y el texto a la derecha
        pdf.chapter_body_with_image(synopsis, img_data)
    except Exception as e:
        print(f"Error al descargar la imagen de {title}: {e}")
        # Añade solo el texto si no hay imagen
        pdf.chapter_body_with_image(synopsis, None)

# Guarda el PDF en un archivo
pdf.output(pdf_file)

print(f'PDF generado: {pdf_file}')
