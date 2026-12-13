"""Technical atlas crop/resize only; preserve generated original."""
from pathlib import Path
from PIL import Image, ImageFilter
ROOT=Path(__file__).resolve().parents[1]
source=ROOT.parent/'generated_images'/'exec-2535ce64-d59d-4ed1-b2bc-6366be31ea70.png'
im=Image.open(source).convert('RGB');w,h=im.size
for i,key in enumerate(('street','cafe','park','museum','concert','paris','visit','restaurant','beach','forest','cinema','rooftop')):
 cell=im.crop((i%4*w//4,i//3*h//3,(i%4+1)*w//4,(i//3+1)*h//3))
 cell=cell.resize((1086,1086),Image.Resampling.LANCZOS)
 cell=cell.filter(ImageFilter.UnsharpMask(radius=1.2,percent=55,threshold=3))
 cell.save(ROOT/'assets'/('location_'+key+'.webp'),quality=92,method=6)
