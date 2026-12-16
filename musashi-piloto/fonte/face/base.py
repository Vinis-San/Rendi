"""Funções geométricas adaptadas do estudo paramétrico de Cortina-V2."""
import bpy as b, numpy as np, random
from math import cos,sin,pi,sqrt,exp
unit=.00072
larg,prof,ponte,asa,abertura,inclinacao,arco,espessura,mandibula,labio=forma
tom,rubor,pinta,sombra0,batom,labial,iris,cast,baixo,reflexo,luz=pal
def world(v):
 v=np.asarray(v,dtype=float)
 x,y,z=np.moveaxis(v,-1,0)
 f=np.clip((-z-38.)/83,0.,1.)
 # Suavização entre o queixo e o lábio inferior.
 y=y-8.2*np.exp(-((z+136.)/21.)**2)*np.clip((y-72.)/41.,0.,1.)
 return np.stack([x*larg*(1+mandibula*f*(2.-f))*unit,-y*prof*unit,z*np.where(z>0,coroa/172000.,queixo/139800.65)],-1)
def objeto(nome,geo=None,parent=None):
 r=b.data.objects.new(ID+" • "+nome,geo);grupo.objects.link(r);r.parent=parent
 if not geo:r.empty_display_size=.010
 return r
head=objeto('Orientação')
ctrl=objeto('Expressão',None,head);ctrl.location=(0,.11,.13)
def prop(k,val=0,low=0,high=1):
 ctrl[k]=float(val);ctrl.id_properties_ui(k).update(min=float(low),max=float(high))
for nm,v in [('Pálpebras',0),('Alarme',0),('Tensão',0),('Boca',0),('Cantos',0),('Lágrimas',0),('Contraluz',0)]:prop(nm,v)
def driver(k,target=ctrl,name=None,attr='value'):
 name=name or k.name;dr=k.driver_add(attr).driver;dr.type='AVERAGE'
 v=dr.variables.new();v.type='SINGLE_PROP';v.name='atua';v.targets[0].id=target;v.targets[0].data_path='["'+name+'"]'
def rgb(h):
 a=np.array(list(bytes.fromhex(h)),float)/255
 return (*np.where(a<.04045,a/12.92,((a+.055)/1.055)**2.4),1.)
def mat(nome):
 m=b.data.materials.new(ID+" • "+nome);m.use_nodes=True;m.node_tree.nodes.clear();return m
def node(m,k,*src):
 tree=m.node_tree;no=tree.nodes.new('ShaderNode'+k)
 no.location=(195*(len(tree.nodes)%8),-230*(len(tree.nodes)//8))
 for i,x in enumerate(src):
  if x is None:continue
  if isinstance(x,b.types.NodeSocket):tree.links.new(x,no.inputs[i])
  else:no.inputs[i].default_value=x
 return no
def calc(m,op,x,y):
 z=node(m,'Math');z.operation=op
 for i,u in enumerate([x,y]):
  if isinstance(u,b.types.NodeSocket):m.node_tree.links.new(u,z.inputs[i])
  else:z.inputs[i].default_value=u
 return z.outputs[0]
def mix(m,fac,a,c):return node(m,'MixRGB',fac,a,c).outputs[0]
def out(m,c):node(m,'OutputMaterial',node(m,'Emission',c).outputs[0])
def tinta(label,c):
 m=mat(label);m.diffuse_color=rgb(c);out(m,rgb(c));return m
ink=tinta('Traço • castanho escuro','180d0e');carv=tinta('Traço • carvão','0d0809')
orelha=tinta('Hélice • pele',tom)
soft=tinta('Traço • bochecha',sombra0);freck=tinta('Textura • pigmento',pinta)
black=mat('Contorno em volta do volume')
outB=node(black,'NewGeometry').outputs['Backfacing']
shader=node(black,'MixShader',outB,node(black,'BsdfTransparent').outputs[0],node(black,'Emission',rgb('190b0b')).outputs[0])
node(black,'OutputMaterial',shader.outputs[0])
def surf(nome,pts,faces,m,par=None,cont=0):
 p=world(np.asarray(pts).reshape(-1,3)).astype('f')
 d=b.data.meshes.new(nome);d.from_pydata(p.tolist(),[],faces);d.update();d.materials.append(m)
 d.polygons.foreach_set('use_smooth',np.ones(len(d.polygons),bool))
 ob=objeto(nome,d,par or head)
 if cont:
  r=d.copy();r.materials.clear();r.materials.append(black);a=np.empty(p.size,np.float32);d.vertices.foreach_get('normal',a)
  r.vertices.foreach_set('co',(p.ravel()+a*cont*unit).astype('f'));r.update()
  line=objeto('Traço externo • '+nome,r,ob);line.hide_select=True;line.display_type='WIRE'
 return ob
def grade(nome,p,m,par=None,fechar=False,rev=False,cont=0):
 a,c=len(p),len(p[0]);faces=[]
 for j in range(a-1):
  for i in range(c-1+int(fechar)):
   u=j*c+i;v=j*c+(i+1)%c;faces.append([u,v,v+c,u+c])
 if fechar:faces.extend([list(range(c))[::-1],list(range((a-1)*c,a*c))])
 if rev:faces=[q[::-1] for q in faces]
 return surf(nome,p,faces,m,par,cont)
def chave(ob,k,p):
 if not ob.data.shape_keys:ob.shape_key_add(name='Neutra',from_mix=False)
 sk=ob.shape_key_add(name=k,from_mix=False)
 sk.data.foreach_set('co',world(np.array(p).reshape(-1,3)).astype('f').ravel());driver(sk);return sk
def bez(a,b,c,d,n=18):
 t=np.linspace(0.,1.,n)[:,None]
 return (1.-t)**3*np.array(a)+3*t*(1.-t)**2*np.array(b)+3*t*t*(1.-t)*np.array(c)+t**3*np.array(d)
def cinto(pts,r=1,taper=True,seg=7):
 P=np.asarray(pts);v=np.gradient(P,axis=0);v/=np.maximum(.000001,np.linalg.norm(v,axis=1))[:,None]
 u=np.cross(v,np.array([0.,1.,0.]));k=np.linalg.norm(u,axis=1)<.01;u[k]=np.cross(v[k],[1,0,0])
 u/=np.maximum(.00001,np.linalg.norm(u,axis=1))[:,None];w=np.cross(v,u)
 t=np.linspace(0,pi,len(v))
 rs=(.16+.84*np.sin(t)**.43 if taper else np.ones(len(v)))*r
 a=np.arange(seg)[None,:,None]*2*pi/seg
 return P[:,None,:]+rs[:,None,None]*(u[:,None,:]*np.cos(a)+w[:,None,:]*np.sin(a))
def linha(label,ps,r=.63,m=ink,taper=True,par=None):
 return grade(label,cinto(ps,r,taper),m,par,True,True)
def inter(table):
 table=np.array(table,float);zz=table[:,0];q=table[:,1:];gap=np.diff(zz)
 sl=np.diff(q,axis=0)/gap[:,None]
 m=np.empty_like(q);m[[0,-1]]=sl[[0,-1]]
 a=sl[:-1];c=sl[1:]
 m[1:-1]=np.where(a*c>0,2*a*c/np.where(a*c>0,a+c,1.),0)
 def fn(z):
  z=np.clip(z,zz[0],zz[-1]);j=np.clip(np.searchsorted(zz,z)-1,0,len(gap)-1)
  h=gap[j][...,None];t=(z-zz[j])[...,None]/h
  return np.moveaxis(q[j]*(1.-t)**2*(1.+2*t)+m[j]*t*(1.-t)**2*h+q[j+1]*t*t*(3.-2*t)+m[j+1]*(t-1.)*t*t*h,-1,0)
 return fn
def suave(x):
 t=np.clip(x,0.,1.);return t*t*(3-2*t)
