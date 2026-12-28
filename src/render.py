"""Use verified Anvil data for all published views. draft uses the unencoded voxel model."""
import os,subprocess,sys,time,json,zipfile
from pathlib import Path
from PIL import Image,ImageFilter,ImageChops
src=Path(__file__).resolve().parent
os.chdir(src)
base=src.parent
cfg=json.loads((src/'cameras.json').read_text(encoding='utf8'))
name=cfg['world']
theme=cfg['theme']
os.environ['THEME']=str(theme)
out=base/'gallery'
out.mkdir(exist_ok=True)
def run(*cmd):subprocess.run([str(x) for x in cmd],check=True)
exe=src/'render.exe'
if not exe.exists() or exe.stat().st_mtime<(src/'detail.cpp').stat().st_mtime:
    run('g++','-O3','-std=c++17','-fopenmp','-o','render.exe','detail.cpp')
draft=len(sys.argv)>1
if draft:os.environ['DRAFT']='1'
else:os.environ.pop('DRAFT',None)
for n,view in cfg['views'].items():
    if draft and not n in sys.argv:continue
    a=view.copy()
    if draft:a[:3]=[int(a[0]*.43),int(a[1]*.43),2]
    print(name,n,a,flush=True)
    buf=src/'frame.ppm'
    run(exe,buf,*a)
    with Image.open(buf) as im:
        pic=im.copy()
        hot=pic.point(lambda v:max(0,(v-165)*2.1))
        for r in [6,20,46]:
            pic=ImageChops.screen(pic,hot.filter(ImageFilter.GaussianBlur(r*.5 if draft else r)).point(lambda v:v*(.34 if theme==0 or len(a)>10 else .115)))
        if draft:pic.save(src/(n+'.jpg'),quality=94);continue
        pic.save(out/(n+'.jpg'),quality=95,subsampling=0)
        if n=='hero':
            w,h=pic.size
            pic.resize((1000,round(1000*h/w)),Image.Resampling.LANCZOS).save(out/'cover.jpg',quality=95,subsampling=0)
            s=min(w,h)
            pic.crop(((w-s)//2,(h-s)//2,(w-s)//2+s,(h-s)//2+s)).resize((64,64),Image.Resampling.LANCZOS).save(base/name/'icon.png')
if not draft:
    zipname=base/(name+'-Java-26.2.zip')
    with zipfile.ZipFile(zipname,'w',zipfile.ZIP_DEFLATED,compresslevel=8) as z:
        for file in ('level.dat','icon.png','data/minecraft/game_rules.dat','data/minecraft/world_gen_settings.dat',
                     'datapacks/'+name+'Sky/pack.mcmeta','datapacks/'+name+'Sky/data/minecraft/dimension_type/overworld.json',
                     *(f'dimensions/minecraft/overworld/region/r.{x}.{y}.mca' for x in [-2,-1,0,1] for y in [-2,-1,0,1])):
            z.write(base/name/file,name+'/'+file)
    with zipfile.ZipFile(zipname) as z:
        assert z.testzip() is None and len(z.namelist())==22
        assert all(z.read(k)==(base/k).read_bytes() for k in z.namelist())
    print('OK',zipname.name,zipname.stat().st_size)
