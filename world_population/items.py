import scrapy
from scrapy import Field

class NearMissItem(scrapy.Item):
    timestamp = Field()
    category = Field()
    statistic_number = Field()
    statistic_text = Field()
    key_insight = Field()
