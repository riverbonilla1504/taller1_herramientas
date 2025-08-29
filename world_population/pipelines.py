import csv
import os
from datetime import datetime
from itemadapter import ItemAdapter

class CsvExportPipeline:
    def __init__(self):
        self.csv_file = 'near_miss_statistics.csv'
        self.fieldnames = [
            'timestamp', 'category', 'statistic_number', 'statistic_text', 'key_insight'
        ]
        self.csv_writer = None
        self.csv_file_obj = None
        
    def open_spider(self, spider):
        file_exists = os.path.isfile(self.csv_file)
        self.csv_file_obj = open(self.csv_file, 'w', newline='', encoding='utf-8')
        self.csv_writer = csv.DictWriter(self.csv_file_obj, fieldnames=self.fieldnames)
        
        if not file_exists:
            self.csv_writer.writeheader()
            print(f"Archivo CSV creado: {self.csv_file}")
        else:
            print(f"Archivo CSV existente: {self.csv_file}")
    
    def process_item(self, item, spider):
        if self.csv_writer:
            self.csv_writer.writerow(ItemAdapter(item).asdict())
            self.csv_file_obj.flush()
        return item
    
    def close_spider(self, spider):
        if self.csv_file_obj:
            self.csv_file_obj.close()
            print(f"Datos exportados a: {self.csv_file}")
