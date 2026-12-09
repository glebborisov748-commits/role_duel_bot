"""Technical crops/resizes of generated source art. Originals remain untouched."""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path('/workspace/generated_images')
ATLAS = SOURCE / 'exec-261d73fb-c921-452f-82bc-49307de16a52.png'
GARDEN = SOURCE / 'exec-9a160ae0-411a-4351-ae33-826ea9f4898e.png'


def export():
    sheet = Image.open(ATLAS).convert('RGBA')
    for index, key in enumerate(('coffee', 'flowers', 'parcels', 'pipes', 'terminal', 'basket')):
        column, row = index % 3, index // 3
        cell = sheet.crop((column*sheet.width//3, row*sheet.height//2,
                           (column+1)*sheet.width//3, (row+1)*sheet.height//2))
        cell.thumbnail((440, 440), Image.Resampling.LANCZOS)
        cell.save(ROOT / 'assets' / ('activity_' + key + '.webp'), quality=88, method=6)
    garden = Image.open(GARDEN)
    garden.thumbnail((900, 1125), Image.Resampling.LANCZOS)
    garden.save(ROOT / 'assets' / 'garden_courtyard.webp', quality=86, method=6)


if __name__ == '__main__':
    export()
