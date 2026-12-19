from pathlib import Path
from PIL import Image,ImageDraw
root=Path(r'C:\Users\y\papers\papertmm')
r=root/'results-ours-MM-030194'
pics=sorted((r/'X-Test-L/4K').glob('*/*/*.png'))+sorted((r/'Xiph-L/4K').rglob('*.png'))[::25]+sorted((r/'SNU-FILM-L/extreme').rglob('*.png'))[::9]
out=Image.new('RGB',(1000,130*((len(pics)+4)//5)))
for i,f in enumerate(pics):
 a=Image.open(f);a.thumbnail((200,110));x=i%5*200;y=i//5*130;out.paste(a,(x,y));ImageDraw.Draw(out).text((x+4,y+110),str(i))
out.save('pick.png');Path('pics.txt').write_text('\n'.join(map(str,pics)))
