"""awan_kad.py : render 5 awan isipadu jadi kad EXR lutsinar (BAHAN/awan/N.exr) supaya animasi laju"""
import os,sys
_h=os.path.dirname(os.path.abspath(__file__)); n=int(sys.argv[1]); sys.argv=['x','kad','/tmp/x.jpg','100','32']; __file__=_h+'/peta.py'
exec(compile(open(__file__).read().split("\nexec(open(_h+'/peta_adegan.py')")[0],'peta','exec'))
ISI=.13; langit(st=.7,rz=1.2); suria((.75,.35,.35),4.6,(1,.95,.88)); awan((0,0,0),((1.9,1,.75),(1.6,1,.8),(2.1,.9,.62),(1.5,1.1,.85),(2.3,1,.7))[n],n*2.3+1,7.)
kam((0,-9,2.6),(0,0,0),72); r=sc.render; r.engine='CYCLES'; r.film_transparent=True; r.resolution_x,r.resolution_y=960,560; r.image_settings.file_format='OPEN_EXR'; r.image_settings.color_mode='RGBA'; r.image_settings.exr_codec='DWAA'
c=sc.cycles; c.samples=40; c.use_denoising=True; c.volume_bounces=4; c.volume_step_rate=1.5; os.makedirs(W+'/awan',exist_ok=True); r.filepath=f'{W}/awan/{n}.exr'; bpy.ops.render.render(write_still=True)
r.image_settings.file_format='PNG'; bpy.data.images['Render Result'].save_render(f'{W}/awan/{n}.png')
