from pathlib import Path
from PIL import Image
root=Path(__file__).resolve().parents[1]/'assets';sources=root.parent.parent/'generated_images';im=Image.open(sources/'exec-c7b311da-8773-4d40-a43a-5eb00b4d0fe0.png').convert('RGBA');w,h=im.size
for i,name in enumerate(('chess','connect4','dice','rps')):
 cell=im.crop((i%2*w//2,i//2*h//2,(i%2+1)*w//2,(i//2+1)*h//2));cell.thumbnail((256,256));cell.save(root/('game_menu_'+name+'.webp'),quality=92)
# Original simple vector chess pieces, deliberately independent of emoji fonts.
shapes={
'p':'<circle cx="24" cy="14" r="7"/><path d="M20 22h8l2 13H18zM15 36h18l3 6H12z"/>',
'r':'<path d="M12 6h6v7h4V6h5v7h4V6h6v14l-6 5v10H17V25l-5-5zM14 36h21l3 6H11z"/>',
'n':'<path d="M14 36l3-12-5-2 2-10L26 5l8 6 3 14-7 11zM12 37h25v5H12z"/><circle cx="26" cy="13" r="1.5" fill="currentColor"/>',
'b':'<path d="M24 4c-9 7-12 13-7 18l4 4-4 9h14l-4-9 4-4c5-5 2-11-7-18zM13 37h22l3 5H10z"/><path d="M25 9l-5 8" fill="none"/>',
'q':'<path d="M12 15l7 7 5-11 5 11 7-7-5 20H17zM13 37h22l3 5H10z"/><circle cx="11" cy="12" r="3"/><circle cx="24" cy="8" r="3"/><circle cx="37" cy="12" r="3"/>',
'k':'<path d="M24 3v12M18 8h12" fill="none"/><path d="M16 17c-8 0-7 10 2 15v4h12v-4c9-5 10-15 2-15-4 0-5 3-8 3s-4-3-8-3zM12 37h24l3 5H9z"/>'}
for color in ('white','black'):
 for key,body in shapes.items():
  fill,stroke=('#faf6ed','#34343a') if color=='white' else ('#292b32','#c6bdab')
  (root/('chess_'+color+'_'+key+'.svg')).write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48"><g fill="'+fill+'" stroke="'+stroke+'" color="'+stroke+'" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round">'+body+'</g></svg>')

# Clothing-only rain outfits; other atlas cells are preserved in the source only.
im=Image.open(sources/'exec-08dda4d0-abbf-4fd0-997c-366cc32c7a6c.png');w,h=im.size
for i,g in enumerate(('female','male')):
 cell=im.crop((i*w//2,0,(i+1)*w//2,h//2));cell.thumbnail((320,384));cell.save(root/('product_rain_'+g+'.webp'),quality=92)
