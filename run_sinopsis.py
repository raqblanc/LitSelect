import requests
from bs4 import BeautifulSoup
import json
import re


from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from webdriver_manager.chrome import ChromeDriverManager
import time

import csv
import argparse

def procesar_libros(libros_texto):

    llibros = []
    # Limpia y procesa la lista de libros
    libros_list = libros_texto.strip().split('\n')

    # Abre el archivo CSV para escritura
    with open('libros.csv', mode='w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow(['Título', 'Autor'])

        for libro in libros_list:
            libro = libro.strip('* ').strip()  # Elimina los asteriscos y espacios al inicio y final
            titulo, autor = libro.split('-', 1)  # Divide en título y autor
            libro = titulo.strip() + ' - ' + autor.strip()
            writer.writerow([libro])
            llibros.append(libro)

    print("Archivo 'libros.csv' creado exitosamente.")
    return llibros




def get_first_search_result(llibros):

     # Inicializar el navegador con WebDriver Manager
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service)

    llink = []

    try:
        # Abrir la página de Goodreads
        driver.get('https://www.goodreads.com/book/show/210706593-esnob')

        for query in llibros:
    
            # Encontrar la barra de búsqueda
            search_box = driver.find_element(By.NAME, 'q')

            # Introducir la consulta y enviar
            search_box.send_keys(query)
            search_box.send_keys(Keys.RETURN)

            # Esperar a que los resultados se carguen
            time.sleep(3)
            
            # Encontrar el primer resultado
            first_result = driver.find_element(By.CSS_SELECTOR, 'a.bookTitle')

            # Obtener el enlace del primer resultado
            first_result_link = first_result.get_attribute('href')

            print(query)
            print(first_result_link)
            print("************************")

            llink.append(first_result_link)
    finally:
        # Cerrar el navegador
        driver.quit()
    return llink


def get_goodreads_book_info(titles, llink):
    resultado = []
    i = 0
    # Hacer una solicitud GET a la página del libro
    for book_url in llink:
        title = titles[i]
        response = requests.get(book_url)
        if response.status_code != 200:
            print(f"Error al acceder a la página: {response.status_code}")
            return None

        # Parsear el contenido HTML de la página
        soup = BeautifulSoup(response.content, 'html.parser')

        # Extraer la sinopsis
        description_div = soup.find('div', class_='DetailsLayoutRightParagraph__widthConstrained')
        if description_div:
            synopsis_span = description_div.find('span', class_='Formatted')
            if synopsis_span:
                synopsis = synopsis_span.get_text(strip=True)
            else:
                synopsis = "No se encontró la sinopsis."
        else:
            synopsis = "No se encontró la sinopsis."

        # Extraer la imagen de portada
        cover_url = "No se encontró la imagen de portada."
        script_tags = soup.find_all('script')
        for script in script_tags:
            if script.string and 'https://images-na.ssl-images-amazon.com/images/' in script.string:
                match = re.search(r'https://images-na\.ssl-images-amazon\.com/images/[^\s"]+', script.string)
                if match:
                    cover_url = match.group(0)
                    break

        i+=1
        resultado.append([title.replace('\u2060', ''), synopsis, cover_url])
        
    return resultado

def leer_csv(filename):
    libros = []
    with open(filename, mode='r', newline='', encoding='utf-8') as file:
        reader = csv.reader(file)
        next(reader)  # Salta la fila de encabezado
        for row in reader:
            libros.append(row[0].replace(' - ', ' '))
    return libros

def main():
    parser = argparse.ArgumentParser(description='Procesa una lista de libros y los guarda en un archivo CSV.')
    parser.add_argument('libros_texto', type=str, help='Lista de libros en formato texto.')
    args = parser.parse_args()
    
    titulos = procesar_libros(args.libros_texto)

    llink = []

    libros = leer_csv('libros.csv')

    llink = get_first_search_result(libros)

    book_info = get_goodreads_book_info(titulos, llink)

    # Nombre del archivo CSV
    nombre_archivo = 'datos.csv'

    # Escribir las listas en el archivo CSV
    with open(nombre_archivo, mode='w', newline='') as archivo_csv:
        escritor_csv = csv.writer(archivo_csv)
        
        # Escribir la cabecera (opcional)
        escritor_csv.writerow(["Titulo", "Sinopsis", "Imagen"])
        
        # Escribir los datos de las listas
        for b in book_info:
            escritor_csv.writerow(b)



if __name__ == '__main__':
    main()