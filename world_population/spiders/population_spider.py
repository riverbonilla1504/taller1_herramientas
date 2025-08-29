import scrapy
import re
from datetime import datetime
from world_population.items import NearMissItem

class NearMissSpider(scrapy.Spider):
    name = 'near_miss'
    allowed_domains = ['worldmetrics.org']
    start_urls = ['https://worldmetrics.org/near-miss-statistics/']
    
    def parse(self, response):
        """
        Extrae las estadísticas de near miss de worldmetrics.org
        """
        print("Extrayendo estadísticas de near miss...")
        
        # Debug: verificar el tipo de respuesta
        print(f"Tipo de respuesta: {type(response)}")
        print(f"Status code: {response.status}")
        print(f"Headers: {response.headers}")
        
        # Intentar decodificar la respuesta manualmente si es necesario
        try:
            if hasattr(response, 'body'):
                print(f"Tamaño del body: {len(response.body)} bytes")
                # Intentar decodificar como UTF-8
                try:
                    html_content = response.body.decode('utf-8')
                    print("Respuesta decodificada como UTF-8")
                except UnicodeDecodeError:
                    try:
                        html_content = response.body.decode('latin-1')
                        print("Respuesta decodificada como Latin-1")
                    except:
                        html_content = response.body.decode('cp1252', errors='ignore')
                        print("Respuesta decodificada como CP1252 con ignore")
                
                # Crear un nuevo response object con el contenido decodificado
                from scrapy.http import HtmlResponse
                response = HtmlResponse(
                    url=response.url,
                    body=html_content.encode('utf-8'),
                    encoding='utf-8'
                )
                print("Nuevo response object creado")
        except Exception as e:
            print(f"Error decodificando respuesta: {e}")
            return
        
        # Verificar que la respuesta sea texto
        if not hasattr(response, 'text'):
            print("Error: La respuesta no es texto")
            return
        
        print("Respuesta verificada como texto")
        
        # Definir las categorías que queremos extraer
        categories = [
            "Analytical and Preventive Benefits of Near Miss Data",
            "Cost and Economic Impact of Near Misses", 
            "Occupational Safety and Injury Prevention",
            "Reporting Culture and System Adoption"
        ]
        
        # Extraer Key Findings (estadísticas principales)
        print("Extrayendo Key Findings...")
        try:
            # Usar selectores más simples y robustos
            key_findings = response.css('ul.space-y-4 li p::text').getall()
            if not key_findings:
                # Intentar con selector alternativo
                key_findings = response.css('li p::text').getall()
            
            print(f"Key Findings encontrados: {len(key_findings)}")
            
            for i, finding in enumerate(key_findings, 1):
                if finding and finding.strip():
                    item = NearMissItem()
                    item['timestamp'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    item['category'] = 'Key Findings'
                    item['statistic_number'] = str(i)
                    item['statistic_text'] = finding.strip()
                    item['key_insight'] = ''
                    yield item
                    print(f"Key Finding {i}: {finding.strip()}")
        except Exception as e:
            print(f"Error extrayendo Key Findings: {e}")
        
        # Extraer estadísticas de cada categoría
        for category in categories:
            print(f"\nExtrayendo categoría: {category}")
            
            try:
                # Buscar la sección de la categoría usando texto
                section_xpath = f"//h2[contains(text(), '{category}')]"
                section_headers = response.xpath(section_xpath)
                
                if section_headers:
                    print(f"  Sección encontrada para: {category}")
                    
                    # Buscar estadísticas en la siguiente div
                    for header in section_headers:
                        # Buscar el contenedor de estadísticas
                        stats_container = header.xpath("following-sibling::div[1]//p/text()").getall()
                        
                        if stats_container:
                            for i, stat in enumerate(stats_container, 1):
                                if stat and stat.strip():
                                    item = NearMissItem()
                                    item['timestamp'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                                    item['category'] = category
                                    item['statistic_number'] = str(i)
                                    item['statistic_text'] = stat.strip()
                                    
                                    # Buscar Key Insight
                                    key_insight = header.xpath("following-sibling::div[contains(@class, 'bg-gradient')]//p/text()").get()
                                    item['key_insight'] = key_insight.strip() if key_insight else ''
                                    
                                    yield item
                                    print(f"    {category} - {i}: {stat.strip()}")
                        else:
                            print(f"    No se encontraron estadísticas para: {category}")
                else:
                    print(f"  No se encontró la sección para: {category}")
                    
            except Exception as e:
                print(f"  Error procesando categoría {category}: {e}")
        
        # Extraer Key Insights de cada sección
        print("\nExtrayendo Key Insights...")
        try:
            key_insights = response.css('div.bg-gradient p::text').getall()
            
            for i, insight in enumerate(key_insights, 1):
                if insight and insight.strip():
                    print(f"Key Insight {i}: {insight.strip()}")
        except Exception as e:
            print(f"Error extrayendo Key Insights: {e}")
        
        print(f"\nProceso de extracción completado")
        print("Verificando contenido de la página...")
        
        # Debug: mostrar título de la página
        title = response.css('title::text').get()
        print(f"Título de la página: {title}")
        
        # Debug: mostrar algunos elementos para verificar estructura
        all_text = response.css('p::text').getall()
        print(f"Total de párrafos encontrados: {len(all_text)}")
        if all_text:
            print("Primeros 3 párrafos:")
            for i, text in enumerate(all_text[:3]):
                print(f"  {i+1}: {text.strip()}")
