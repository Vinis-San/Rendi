# Centro do perfil traçado em F1350, larguras em F000 e F1141. O limite interno do crânio é estimado.

secoes=inter([
[-145.5,5,114,110,106],[-144.3,20,122,103,84],[-141,33,130,96,52],[-137,42,132,87,37],[-130,53,133.4,79,17],
[-116,68,131.5,60,-21],[-104,79,129.5,47,-44],[-90,87,128,32,-68],[-73,94.,126,17,-92],[-57,98,124,10,-106],
[-32,102,122,4,-122],[-8,102.6,120,3,-138],[20,103,126,2,-143],[47,106,136,-2,-146],
[63,107,140,-3,-143],[84,106,139,-6,-137],[101,102,136,-10,-126],[119,93,129,-10,-106],
[139,78,115,-6,-79],[156,55,86,4,-50],[168,27,54,10,-24],[172,3,26,19,16]])
# Altura, espinha central do perfil e largura do plano nasal.
nariz=inter([[-70,0,12],[-58,1.8,14],[-51,14.1,13.7],[-45,23.5,14.4],[-39,33.,14.9],[-34,36.3,14.9],[-30,35.5,14.7],[-24,34.5,14.5],[-14,29.7,13.4],[-4,21.5,13],[7,14.4,12],[19,8,15],[35,3,19],[48,0,21]])
def cornea(x,z):
 return 70.4+np.sqrt(np.maximum(1.,49.1**2-(np.abs(x)-41.1)**2-(z-2.35)**2))
def borda(x):
 u=(np.abs(x)-50)/23
 w=np.maximum(0.,1.-u*u)**.84
 return 2.2+13.85*w*abertura+inclinacao*u,2.2-13.8*w*abertura+inclinacao*u
def frente(x,z):
 x=np.abs(x);w,p,d,_=secoes(z)
 t=np.clip(1.-(x/w)**2,0,1)
 centro=d+(p-d)*t**.451
 def g(x0,z0,a,c):return np.exp(-((x-x0)/a)**2-((z-z0)/c)**2)
 # As linhas da órbita e do osso malar definem a projeção quando a cabeça vira.
 r=10.8*g(68,-32,28,29)+6.3*g(72,-61,34,26)+5.3*g(73,13,27,24)
 r+=6.83*g(48,26,29,11)-5.35*g(42,8,23,14)-3.6*g(29,5,16,13)
 r+=5.77*g(14,-53,24,28)+6.87*g(19,-73,30,22)-3.7*g(53,-87,19,23)
 r+=11.14*g(0,-58,16.2,12.4)+8.82*g(0,-70,24,7.85)+8.07*g(0,-85,22,8.45)-1.18*g(0,-78,27,3.4)-1.12*g(0,-99,21,6.6)
 r+=2.33*g(4.7,-61,4.3,7.3)+2.6*g(0,-112,24,18)-1.9*g(0,-59,4,7)
 a,h=nariz(z)
 if ID=='CAIO':a=a+9.1*g(0,-38,19,8)-4.*g(0,-16,18,14)
 if ID=='BENTO':a=a+5.8*g(0,-15,21,13)
 if ID=='NINA':r+=3.7*g(63,-32,30,24)
 r+=ponte*a*np.exp(-(x/(h*asa))**2)+8.13*g(14,-47,6.9,6.)-2.53*g(10,-51,4.7,2.4)
 r+=3.21*g(72,1,17,24)+2.51*g(54,-9,28,14)
 v=centro+r*suave(t/.43)
 u,l=borda(x)
 sep=np.hypot(np.maximum(0.,np.abs(x-50)-23),np.maximum(0.,np.maximum(z-u,l-z)))
 orb=cornea(x,z)+np.interp(sep,[0.,2.,4.,10.],[-2.05,-.6,1.,1.3])
 return v+(orb-v)*(1.-suave((sep-1.8)/9.9))
def pontos(x,z,dist=.65):
 return np.stack(np.broadcast_arrays(x,frente(x,z)+dist,z),-1)
def arco2(p,d=.85):
 p=np.asarray(p);return pontos(p[...,0],p[...,1],d)
z=np.linspace(-145.5,172,177);theta=np.arange(234)*2*pi/234
h,a=np.meshgrid(z,theta,indexing='ij')
w,_,e,k=secoes(h);xx=w*np.sin(a);dd=np.where(np.cos(a)>=0.,frente(xx,h),e+(e-k)*np.cos(a))
pele=mat('Pele • grão, sombra e pigmento');pele.diffuse_color=rgb(tom)
attr=node(pele,'Attribute');attr.attribute_name='Mancha'
tc=node(pele,'TexCoord').outputs['Object']
def grao(t):
 no=node(pele,'TexNoise',tc);no.inputs['Scale'].default_value=t;no.inputs['Detail'].default_value=1.3
 return no.outputs['Fac']
g1=grao(834);g2=grao(274)
def op(s,x,y):return calc(pele,s,x,y)
u=op('SUBTRACT',op('ADD',op('MULTIPLY',g1,1.24),op('MULTIPLY',g2,1.01)),.56)
alpha=op('MULTIPLY',attr.outputs['Fac'],u)
pig=mix(pele,alpha,rgb(tom),rgb(rubor))
pig=mix(pele,op('MULTIPLY',attr.outputs['Fac'],op('GREATER_THAN',g1,.63)),pig,rgb(pinta))
# Sombra em duas faixas.
norm=node(pele,'NewGeometry').outputs['Normal']
dv=node(pele,'VectorMath',norm,(.62,-.48,.62));dv.operation='DOT_PRODUCT'
back=node(pele,'Value');back.outputs[0].default_value=0.;driver(back.outputs[0],name='Contraluz',attr='default_value')
sombra=op('LESS_THAN',dv.outputs[1],op('ADD',-.202,op('MULTIPLY',back.outputs[0],.86)))
canal=node(pele,'Attribute');canal.attribute_name='Poente'
baixa=op('LESS_THAN',dv.outputs[1],-.83)
limiar=op('GREATER_THAN',canal.outputs['Fac'],op('SUBTRACT',1.16,op('MULTIPLY',back.outputs[0],.71)))
nivel=op('MAXIMUM',op('MULTIPLY',baixa,.17),op('MULTIPLY',limiar,.81))
pig=mix(pele,nivel,pig,rgb(sombra0))
softpart=op('MULTIPLY',op('SUBTRACT',.08,dv.outputs[1]),2.7);softpart.node.use_clamp=True
pig=mix(pele,op('MULTIPLY',softpart,.32),pig,rgb(sombra0))
out(pele,pig)
def apoio_do_queixo(x,d,z):
 # Curva sob a sínfise e transição para os ramos da mandíbula.
 t=suave((-z-100.)/41.)
 return (4.54+8.24*suave((128.-d)/59.)+1.17*suave((np.abs(x)-20.)/53.))*t
altura=h+apoio_do_queixo(xx,dd,h)
projecao=dd+3.09*suave((-h-99.)/33.)*suave((dd-89.)/36.)+3.1*np.exp(-((h+122.)/13.6)**2-((np.abs(xx)-39.)/24.)**2)*suave((dd-71.)/40.)
face=grade('Superfície facial',np.stack([xx,projecao,altura],-1),pele,fechar=True,cont=1.73)
def zona(x0,d0,z0,s,l,t):
 return np.exp(-((np.abs(xx)-x0)/s)**2-((dd-d0)/l)**2-((h-z0)/t)**2)
mancha=np.minimum(1.,1.39*zona(59,109,-40,27.5,32,22)+.67*zona(0,146,-33,17,32,30))
lado=suave((118-dd+8.*np.sin(h/45.)+8.)/30.)
face.data.attributes.new('Poente','FLOAT','POINT').data.foreach_set('value',lado.astype('f').ravel())
face.data.attributes.new('Mancha','FLOAT','POINT').data.foreach_set('value',mancha.astype('f').ravel())
# A mandíbula desce com a boca. As variantes de expressão conservam a origem e as têmporas.
queda=suave((-h-61)/76.)*suave((dd+75)/160.)
jf=np.stack([xx*(1.-.048*queda),dd-1.7*queda,h-9.1*queda],-1)
for fobj in [face,*list(face.children)]:
 deltas=jf-np.stack([xx,dd,h],-1)
 chave(fobj,'Boca',np.stack([xx,projecao,altura],-1)+deltas)
 if fobj!=face:
  # Manter a pequena folga da casca durante a abertura do maxilar.
  co=np.empty(xx.size*3,'f');fobj.data.vertices.foreach_get('co',co)
  desloc=co-world(np.stack([xx,projecao,altura],-1)).astype('f').ravel()
  key=fobj.data.shape_keys.key_blocks['Boca']
  key.data.foreach_get('co',co);key.data.foreach_set('co',co+desloc)
