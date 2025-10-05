"""
Image generation utilities for price tables
"""

from PIL import Image, ImageDraw

from .formatters import format_price
from .translations import get_font_for_language, TRANSLATIONS


class ImageGenerator:
    """Generates price table images with icons"""

    def __init__(self, translations: dict):
        self.translations = translations

    def create_price_image(
        self, results: list[tuple], total_sum: float, lang: str = "EN-US"
    ) -> Image.Image:
        """
        Create PNG image with price table and item icons
        Renders text in multiple languages using appropriate fonts

        Args:
            results: List of tuples with item data
            total_sum: Total sum of prices
            lang: Language code (e.g., "PT-BR", "EN-US")

        Returns:
            PIL Image object with rendered table
        """
        font = get_font_for_language(lang, 20)
        line_height = 70
        rows = max(1, len(results))
        width = 1200
        height = 120 + line_height * rows

        img = Image.new("RGB", (width, height), color=(30, 30, 30))
        draw = ImageDraw.Draw(img)

        x_icon = 10
        x_name = 80
        x_tier = 450
        x_quality = 550
        x_city = 700
        x_qtd = 850
        x_price = 950
        x_total = 1080

        headers = self.translations.get(lang, self.translations["EN-US"]).get("headers", [])
        y = 10

        draw.text((x_icon, y), headers[0], fill="white", font=font)
        draw.text((x_tier, y), headers[1], fill="white", font=font)
        draw.text((x_quality, y), headers[2], fill="white", font=font)
        draw.text((x_city, y), headers[3], fill="white", font=font)
        draw.text((x_qtd, y), headers[4], fill="white", font=font)
        draw.text((x_price, y), headers[5], fill="white", font=font)
        draw.text((x_total, y), headers[6], fill="white", font=font)

        y += 50

        for tier_enchant, name, quality, city, price, _used_id, _quality_number, qtd, icon in results:
            if icon:
                try:
                    img.paste(icon, (x_icon, y), icon)
                except Exception:
                    img.paste(icon.convert("RGBA"), (x_icon, y))

            draw.text((x_name, y + 15), str(name), fill="white", font=font)
            draw.text((x_tier, y + 15), str(tier_enchant), fill="white", font=font)
            draw.text((x_quality, y + 15), str(quality), fill="white", font=font)
            draw.text((x_city, y + 15), str(city), fill="white", font=font)
            draw.text((x_qtd, y + 15), str(qtd), fill="white", font=font)
            draw.text((x_price, y + 15), format_price(price), fill="white", font=font)
            draw.text((x_total, y + 15), format_price(price * qtd), fill="white", font=font)
            y += line_height

        footer_label = headers[6].upper()
        draw.text((x_total - 120, y + 10), footer_label, fill="white", font=font)
        draw.text((x_total, y + 10), format_price(total_sum), fill="white", font=font)

        return img


def create_price_image(results: list[tuple], total_sum: float, lang: str = "EN-US") -> Image.Image:
    """
    Create PNG image with price table and item icons (standalone function).
    
    This is a standalone function that creates price comparison images without
    requiring an ImageGenerator instance. Used by commands that need to generate
    price tables.
    
    Args:
        results: List of tuples with item data (tier_enchant, name, quality, city, price, 
                 used_id, quality_number, qtd, icon)
        total_sum: Total sum of all prices
        lang: Language code (e.g., "PT-BR", "EN-US")
        
    Returns:
        PIL Image object with rendered table
        
    Example:
        >>> results = [("5.1", "Iron Ore", "Good", "Caerleon", 1000, "T5_ORE@1", 2, 10, icon)]
        >>> img = create_price_image(results, 10000, "EN-US")
    """
    font = get_font_for_language(lang, 20)
    line_height = 70
    rows = max(1, len(results))
    width = 1200
    height = 120 + line_height * rows
    
    img = Image.new("RGB", (width, height), color=(30, 30, 30))
    draw = ImageDraw.Draw(img)
    
    x_icon = 10
    x_name = 80
    x_tier = 450
    x_quality = 550
    x_city = 700
    x_qtd = 850
    x_price = 950
    x_total = 1080
    
    headers = TRANSLATIONS.get(lang, TRANSLATIONS["EN-US"]).get("headers", [])
    y = 10
    
    draw.text((x_icon, y), headers[0], fill="white", font=font)
    draw.text((x_tier, y), headers[1], fill="white", font=font)
    draw.text((x_quality, y), headers[2], fill="white", font=font)
    draw.text((x_city, y), headers[3], fill="white", font=font)
    draw.text((x_qtd, y), headers[4], fill="white", font=font)
    draw.text((x_price, y), headers[5], fill="white", font=font)
    draw.text((x_total, y), headers[6], fill="white", font=font)
    
    y += 50
    
    for tier_enchant, name, quality, city, price, _used_id, _quality_number, qtd, icon in results:
        if icon:
            try:
                img.paste(icon, (x_icon, y), icon)
            except Exception:
                img.paste(icon.convert("RGBA"), (x_icon, y))
        
        draw.text((x_name, y + 15), str(name), fill="white", font=font)
        draw.text((x_tier, y + 15), str(tier_enchant), fill="white", font=font)
        draw.text((x_quality, y + 15), str(quality), fill="white", font=font)
        draw.text((x_city, y + 15), str(city), fill="white", font=font)
        draw.text((x_qtd, y + 15), str(qtd), fill="white", font=font)
        draw.text((x_price, y + 15), format_price(price), fill="white", font=font)
        draw.text((x_total, y + 15), format_price(price * qtd), fill="white", font=font)
        y += line_height
    
    footer_label = headers[6].upper()
    draw.text((x_total - 120, y + 10), footer_label, fill="white", font=font)
    draw.text((x_total, y + 10), format_price(total_sum), fill="white", font=font)
    
    return img
