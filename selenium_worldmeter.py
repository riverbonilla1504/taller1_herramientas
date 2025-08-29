#!/usr/bin/env python3

import csv
import time
import random
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
import signal
import sys
import os

class PopulationScraper:
    def __init__(self):
        self.csv_file = 'population_data.csv'
        self.realtime_file = 'population_realtime.csv'
        self.fieldnames = [
            'timestamp', 'current_population', 'births_today', 'deaths_today', 
            'growth_today', 'births_this_year', 'deaths_this_year', 'growth_this_year'
        ]
        self.driver = None
        self.csv_writer = None
        self.csv_file_obj = None
        self.realtime_writer = None
        self.realtime_file_obj = None
        self.page_loaded = False
        
    def setup_driver(self):
        chrome_options = Options()
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0")
        
        chrome_options.add_argument("--enable-unsafe-swiftshader")
        chrome_options.add_argument("--log-level=3")
        chrome_options.add_argument("--silent")
        chrome_options.add_argument("--disable-logging")
        chrome_options.add_argument("--disable-web-security")
        chrome_options.add_argument("--disable-features=VizDisplayCompositor")
        chrome_options.add_experimental_option('excludeSwitches', ['enable-logging'])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        chrome_options.add_argument("--disable-background-timer-throttling")
        chrome_options.add_argument("--disable-backgrounding-occluded-windows")
        chrome_options.add_argument("--disable-renderer-backgrounding")
        chrome_options.add_argument("--disable-features=TranslateUI")
        chrome_options.add_argument("--disable-ipc-flooding-protection")
        
        try:
            self.driver = webdriver.Chrome(options=chrome_options)
            print("Driver de Chrome configurado con ChromeDriver automático")
                
        except Exception as e:
            print(f"Error configurando Chrome: {e}")
            print("Descarga ChromeDriver desde: https://chromedriver.chromium.org/")
            print("Colócalo en la carpeta del proyecto como 'chromedriver.exe' (Windows) o 'chromedriver' (Linux/Mac)")
            return False
        return True
    
    def restart_driver(self):
        try:
            if self.driver:
                self.driver.quit()
            time.sleep(1)
            return self.setup_driver()
        except Exception as e:
            print(f"Error reiniciando driver: {e}")
            return False
    
    def setup_csv(self):
        file_exists = os.path.isfile(self.csv_file)
        self.csv_file_obj = open(self.csv_file, 'a', newline='', encoding='utf-8')
        self.csv_writer = csv.DictWriter(self.csv_file_obj, fieldnames=self.fieldnames)
        
        if not file_exists:
            self.csv_writer.writeheader()
            print(f"Archivo histórico creado: {self.csv_file}")
        else:
            print(f"Archivo histórico existente: {self.csv_file}")
        
        self.realtime_file_obj = open(self.realtime_file, 'w', newline='', encoding='utf-8')
        self.realtime_writer = csv.DictWriter(self.realtime_file_obj, fieldnames=self.fieldnames)
        self.realtime_writer.writeheader()
        print(f"Archivo de tiempo real creado: {self.realtime_file}")
    
    def extract_number(self, element):
        if not element:
            return None
        
        text = element.text.strip()
        if not text or "retrieving data" in text.lower():
            return None
            
        text = text.replace(',', '').replace(' ', '')
        
        try:
            int(text)
            return text
        except ValueError:
            return None
    
    def scrape_data(self):
        try:
            if not self.driver:
                print("Driver no disponible")
                return None
            
            if not self.page_loaded:
                print("Navegando a Worldometers por primera vez...")
                self.driver.get("https://www.worldometers.info/world-population/")
                
                wait = WebDriverWait(self.driver, 15)
                
                print("Esperando datos de población...")
                population_element = wait.until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, 'span[rel="current_population"]'))
                )
                
                time.sleep(3)
                
                if not population_element.text or "retrieving data" in population_element.text.lower():
                    print("Datos de población no disponibles aún")
                    return None
                
                self.page_loaded = True
                print("Página cargada correctamente")
            else:
                print("Leyendo datos de la página existente...")
                time.sleep(2)
            
            try:
                population_element = self.driver.find_element(By.CSS_SELECTOR, 'span[rel="current_population"]')
                current_population = self.extract_number(population_element)
            except:
                current_population = None
            
            try:
                births_today = self.extract_number(
                    self.driver.find_element(By.CSS_SELECTOR, 'span[rel="births_today"]')
                )
            except:
                births_today = None
                
            try:
                deaths_today = self.extract_number(
                    self.driver.find_element(By.CSS_SELECTOR, 'span[rel="dth1s_today"]')
                )
            except:
                deaths_today = None
                
            try:
                growth_today = self.extract_number(
                    self.driver.find_element(By.CSS_SELECTOR, 'span[rel="absolute_growth"]')
                )
            except:
                growth_today = None
            
            try:
                births_this_year = self.extract_number(
                    self.driver.find_element(By.CSS_SELECTOR, 'span[rel="births_this_year"]')
                )
            except:
                births_this_year = None
                
            try:
                deaths_this_year = self.extract_number(
                    self.driver.find_element(By.CSS_SELECTOR, 'span[rel="dth1s_this_year"]')
                )
            except:
                deaths_this_year = None
                
            try:
                growth_this_year = self.extract_number(
                    self.driver.find_element(By.CSS_SELECTOR, 'span[rel="absolute_growth_year"]')
                )
            except:
                growth_this_year = None
            
            if not current_population and not births_today:
                print("No se pudieron extraer datos válidos")
                return None
            
            data = {
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'current_population': current_population,
                'births_today': births_today,
                'deaths_today': deaths_today,
                'growth_today': growth_today,
                'births_this_year': births_this_year,
                'deaths_this_year': deaths_this_year,
                'growth_this_year': growth_this_year
            }
            
            if self.csv_writer:
                self.csv_writer.writerow(data)
                self.csv_file_obj.flush()
            
            if self.realtime_writer:
                self.realtime_file_obj.seek(0)
                self.realtime_file_obj.truncate()
                self.realtime_writer.writeheader()
                self.realtime_writer.writerow(data)
                self.realtime_file_obj.flush()
            
            if current_population and births_today:
                print(f"[{data['timestamp']}] Población: {current_population} | Nacimientos hoy: {births_today}")
            else:
                print(f"[{data['timestamp']}] Datos extraídos pero algunos valores están vacíos")
            
            return data
            
        except Exception as e:
            print(f"Error extrayendo datos: {e}")
            return None
    
    def run_continuous(self):
        print("Iniciando scraper de población mundial con Selenium...")
        print("Datos se guardarán en:", self.csv_file)
        print("Actualización cada 10 segundos")
        print("Presiona Ctrl+C para detener")
        print("-" * 50)
        
        if not self.setup_driver():
            return
        
        self.setup_csv()
        
        try:
            while True:
                try:
                    result = self.scrape_data()
                    if result:
                        print("Datos extraídos y guardados correctamente")
                    else:
                        print("No se pudieron extraer datos, reintentando...")
                    
                    print("Esperando 10 segundos...")
                    time.sleep(10)
                    
                except Exception as e:
                    print(f"Error en iteración: {e}")
                    print("Reiniciando driver de Chrome...")
                    
                    try:
                        if self.driver:
                            self.driver.quit()
                        time.sleep(2)
                        if not self.setup_driver():
                            print("No se pudo reiniciar el driver")
                            break
                        print("Driver reiniciado correctamente")
                    except Exception as restart_error:
                        print(f"Error reiniciando driver: {restart_error}")
                        break
                    
                    time.sleep(5)
                    continue
                
        except KeyboardInterrupt:
            print("\n\nDeteniendo scraper...")
        except Exception as e:
            print(f"Error crítico: {e}")
        finally:
            self.cleanup()
    
    def cleanup(self):
        if self.csv_file_obj:
            self.csv_file_obj.close()
        
        if self.realtime_file_obj:
            self.realtime_file_obj.close()
        
        if self.driver:
            self.driver.quit()
            print("Driver cerrado correctamente")
        
        print("Scraper detenido correctamente")

def signal_handler(sig, frame):
    print("\nSeñal de interrupción recibida...")
    sys.exit(0)

if __name__ == "__main__":
    signal.signal(signal.SIGINT, signal_handler)
    
    scraper = PopulationScraper()
    scraper.run_continuous()