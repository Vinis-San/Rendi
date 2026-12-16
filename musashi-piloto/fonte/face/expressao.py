# Cada íris usa o centro de um controle no espaço 3D. A cor é recortada pela abertura do olho.
irisctl=[]
prop('Olhar X',0,-1,1);prop('Olhar Z',0,-1,1)
prop('Aperto',0)
prop('Desânimo',0)
castanho=tinta("Sobrancelha • base",baixo)
def olho(s):
 vazio=objeto('Fixação da íris '+('D' if s<0 else 'E'),None,head);irisctl.append(vazio)
 vazio.location=world([s*49,119,1.85])
 for n,nome,delta in ((0,'Olhar X',.0081*larg),(2,'Olhar Z',.0058*abertura)):
  dr=vazio.driver_add('location',n).driver;dr.type='SCRIPTED'
  v=dr.variables.new();v.type='SINGLE_PROP';v.name='g';v.targets[0].id=ctrl;v.targets[0].data_path='["'+nome+'"]'
  dr.expression=f'{vazio.location[n]}+g*{delta}'
 m=mat('Olho • íris e pupila');m.diffuse_color=rgb('ede0e1')
 tex=node(m,'TexCoord');tex.object=vazio
 V=node(m,'VectorMath',tex.outputs['Object'],(1.,.035,1.));V.operation='MULTIPLY'
 mag=node(m,'VectorMath',V.outputs[0]);mag.operation='LENGTH'
 def limite(k):return calc(m,'LESS_THAN',mag.outputs[1],unit*k*abertura**.43)
 cor=mix(m,limite(11.9),rgb('ffeee2'),rgb('281a11'))
 cor=mix(m,limite(10.74),cor,rgb(iris))
 cor=mix(m,limite(5.26),cor,rgb('20140c'))
 dot=node(m,'VectorMath',V.outputs[0],(-unit*3,0.,unit*3.5));dot.operation='DISTANCE'
 cor=mix(m,calc(m,'LESS_THAN',dot.outputs[1],unit*1.92),cor,rgb('ffedbb'))
 out(m,cor)
 ts=np.linspace(-1,1,55);x=s*(50+ts*23.)
 def fim(k):
  a,b=borda(x)
  v=1.-ts*ts
  if k=='Pálpebras':
   a=b+v*.35
  if k=='Aperto':
   b=b-2.1+22.91*v+2.9*ts;a=b+.18*v
  if k=='Desânimo':
   a=a+1.16*v-2.21*ts;b=b-.33*v-2.1*ts
  if k=='Alarme':
   a=a+6.51*v;b=b-4.68*v
  if k=='Cantos':
   b+=v*(4.4+1.84*ts);a+=v*(1.1+1.91*ts)
  return a,b
 def globo(k):
  u,v=fim(k);z=v+(u-v)*np.linspace(0.,1.,19)[:,None]
  return np.stack(np.broadcast_arrays(x,cornea(x,z),z),-1)
 def lamina(k,top=True):
  a,b=fim(k)
  u,l=fim(0)
  q=(np.linspace(0,1,21 if top else 7)**1.2)[:,None]
  y= (a+(u+11.-a)*q) if top else b+(l-10-b)*q
  d=np.maximum(cornea(x,y)+.42,frente(x,y)+.45)
  d+=.59*np.sin(pi*q)
  return np.stack(np.broadcast_arrays(x,d,y),-1)
 def anim(label,fn,m,rev=False):
  ob=grade(label,fn(0),m,rev=rev)
  for k in ('Pálpebras','Alarme','Aperto','Desânimo','Cantos'):
   sk=chave(ob,k,fn(k))
   # Apertar fecha os olhos por conta própria. Alarme não atravessa a pálpebra fechada.
   if k!='Aperto':
    dr=sk.driver_add('value').driver;dr.type='SCRIPTED'
    for nome,alvo in [('p','Pálpebras'),('a','Aperto')]:
     v=dr.variables.new();v.type='SINGLE_PROP';v.name=nome;v.targets[0].id=ctrl;v.targets[0].data_path='["'+alvo+'"]'
    dr.expression='atua*(1-a)' if k=='Pálpebras' else 'atua*(1-a)*(1-p)'
  return ob
 sombra=tinta('Pálpebra • pêssego',tom)
 anim('Superfície do olho',globo,m,s<0)
 anim('Pálpebra superior',lamina,sombra,s<0)
 anim('Rebordo inferior',lambda k:lamina(k,False),sombra,s>0)
 def line(k):
  p=lamina(k)[0].copy();p[:,1]+=1.19
  return cinto(p,1.46 if ID in ('BENTO','CAIO','MUSASHI','KOJIRO') else 1.98)
 anim('Pálpebra • traço superior',line,ink)
 def vinco(k):
  p=lamina(k)[-11 if k!='Pálpebras' else 10,2:-2].copy()
  p[:,1]+=1.33
  if k in ('Pálpebras','Aperto'):
   p=lamina(k)[0,2:-2].copy();p[:,2]+=4.92;p[:,1]=np.maximum(frente(p[:,0],p[:,2]),cornea(p[:,0],p[:,2]))+1.81
  if k=='Desânimo':
   p=lamina(0)[-11,2:-2].copy();p[:,1]+=1.33;p[:,2]+=lamina(k)[0,2:-2,2]-lamina(0)[0,2:-2,2]
  if k=='Alarme':p[:,2]+=1.76;p[:,1]+=1.21
  return cinto(p,.615)
 anim('Pálpebra • vinco',vinco,ink)
 # Cílios curtos e falha de tinta no meio da pálpebra inferior.
 for t in ([-.7,-.17,.58] if ID in ('BENTO','CAIO','MUSASHI','KOJIRO') else [-.76,-.45,-.12,.24,.51,.74,.91]):
  def cilio(k):
   p=lamina(k,False)[0,round(27+27*t)]
   u=np.linspace(0,1.,8);a=p[0]+s*(4*t+.18)*u;z=p[2]-(.26 if k=='Aperto' else 4.42)*u
   return cinto(np.stack((a,np.maximum(frente(a,z),cornea(a,z))+1.53,z),-1),.629)
  anim('Cílio',cilio,ink)
 brilho=tinta('Lágrima • traço','fff7ff')
 for j in (-1,1):
  def chuva(k):
   u=np.linspace(-1.,1.,28);a=s*(48.+u*10.36)
   z=-9.2+j*2.98*np.sqrt(1.-u*u)-.77*u
   return cinto(np.stack((a,np.maximum(frente(a,z),cornea(a,z))+1.89,z),-1),.642)
  el=grade('Luz na pálpebra',chuva(0),brilho)
  def liga(o,tag):
   dr=o.driver_add(tag).driver;dr.type='SCRIPTED'
   v=dr.variables.new();v.type='SINGLE_PROP';v.name='v';v.targets[0].id=ctrl;v.targets[0].data_path='["Lágrimas"]';dr.expression='v < 0.5'
  liga(el,'hide_render');liga(el,'hide_viewport')
 # Sobrancelhas riscadas uma a uma, com tensão e assimetria independentes da pálpebra.
 ger=random.Random(464+s)
 for i in range(1):
  a=s*(15+63*np.linspace(0.,1.,32))
  def forma_fina(k):
   t=(np.abs(a)-15)/63
   z=33.+arco*np.sin(t*3.9)-.5*t+(2.-s) * t
   if k=='Tensão':z+=7.68-10.66*t-1.26*s+1.15*np.sin(4.*pi*t)
   if k=='Desânimo':z+=3.61-6.66*t
   if k=='Aperto':z+=-8.+16.7*t
   if k=='Alarme':z+=11.-2*t
   return cinto(pontos(a,z+espessura*.6,1.08),espessura*(1.-.46*t))
  ob=grade('Traço da sobrancelha',forma_fina(0),castanho)
  for k in ('Tensão','Alarme','Desânimo','Aperto'):chave(ob,k,forma_fina(k))
 for j in range(19):
  t=(j+.23+ger.uniform(-.29,.29))/19
  a=15.+61*t;w=ger.uniform(2.0,6.);length=ger.uniform(1.,3.)+1.48*espessura-1.24*t
  def fio(k):
   z=32.3+arco*sin(3.9*t)-.5*t+(2.-s)*t
   if k=='Tensão':z+=7.68-10.66*t-1.26*s+1.15*np.sin(4.*pi*t)
   if k=='Desânimo':z+=3.61-6.66*t
   if k=='Aperto':z+=-8.+16.7*t
   if k=='Alarme':z+=11.-2*t
   q=bez([s*(a-1.81),z-1.15],[s*(a-.11),z+1],[s*(a+w-1),z+length*.66],[s*(a+w),z+length],7)
   return cinto(arco2(q,1.68),.7)
  ob=grade('Sobrancelha • pelos',fio(0),ink)
  for k in ('Tensão','Alarme','Desânimo','Aperto'):chave(ob,k,fio(k))
 q=arco2(bez((s*7,57),(s*3,52),(s*4,46),(s*11,41),16))
 ob=linha('Glabela',q,.81)
 driver0=ob.driver_add('hide_render').driver;driver0.type='SCRIPTED'
 v=driver0.variables.new();v.name='v';v.type='SINGLE_PROP';v.targets[0].id=ctrl;v.targets[0].data_path='["Tensão"]';driver0.expression='v<0.35'
for s in [-1,1]:olho(s)
# Dois traços distintos para as duas orientações do rosto.
prop('Traço nasal',-1,-1,1)
for s in (-1,1):
 narizL=np.vstack([bez([s*6,20],[s*2,12],[s*1.9,7],[s*3,-2],13),bez([s*3,-2],[s*4.92,-14],[s*13.1,-29],[s*10.3,-39],20)[1:],bez([s*10.3,-39],[s*9,-44],[s*4,-46],[s*2,-51],10)[1:]])
 for tag,a,rad in [('Nariz • linha lateral',narizL,.84),('Asa do nariz',bez([-s*5,-47],[-s*8,-46.3],[-s*11,-46.8],[-s*14,-49]),.87)]:
  o=linha(tag,arco2(a,1.88),rad)
  for campo in ['hide_viewport','hide_render']:
   d=o.driver_add(campo).driver;d.type='SCRIPTED';v=d.variables.new();v.name='side';v.type='SINGLE_PROP';v.targets[0].id=ctrl;v.targets[0].data_path='["Traço nasal"]'
   d.expression='side > -0.5' if s==-1 else 'side < 0.5'
 for j in range(3):
  x=s*(47+13.7*j);z=-40.-j
  a=bez((x-5.6,z-11.+j),(x-1,z-4),(x+3,z+4),(x+7,z+12.5-j))
  linha('Hachura do rosto',arco2(a,1.23),.68,soft)
R=random.Random(143)
sinais={'NINA':[(-61,-22),(19,-65)],'BENTO':[(25,73)],'CAIO':[(s*R.uniform(15,72),R.uniform(-42,-23)) for s in [-1,1] for i in range(20)],'MARA':[(63,-28),(-35,69)],'MUSASHI':[(22,68)],'KOJIRO':[(-52,-20)]}
for x,z in sinais[ID]:
 a=np.linspace(0.,pi*2,12,endpoint=False)
 r=R.uniform(.74,1.94);surf("Sinal do rosto",pontos(x+r*np.cos(a),z+r*.92*np.sin(a)),[tuple(range(12))],soft)
# Lábios e uma boca com interior paramétrico.
up=tinta('Lábios • superior',batom);lo=tinta('Lábios • inferior',labial);dente=tinta('Dentes','f6e2dd')
cav=tinta('Interior da boca','130d14');lingua=tinta('Língua','b55a46')
xt=np.linspace(-1.,1.,65);lx=labio*xt;curv=np.maximum(0.,1-xt**2)**.71
def boca(k):
 linha0=-77.2+.83*xt-1.24*xt**2
 if k=='Cantos':linha0+=-3.1*curv+8.6*xt*xt+.97
 if k=='Alarme':linha0-=2.*xt*xt
 a=linha0+(16.85*np.maximum(0.,1.-xt**4)**.56-11.8*xt**6)*(k=='Boca')
 b0=linha0-.64*curv-(16.71-4.91*xt**2)*(k=='Boca')
 return a,b0
def comp(nome,fn,material):
 ob=grade(nome,fn(0),material)
 for k in ('Boca','Cantos','Alarme'):chave(ob,k,fn(k))
 return ob
def faixa(k,tag):
 a,b0=boca(k);t=np.linspace(0,1,14)[:,None]
 if tag=='alto':z=a+t*curv*((6.6 if ID in ("CAIO","BENTO","MUSASHI","KOJIRO") else 9.12)+1.37*np.sin(np.abs(xt)*6.2))
 if tag=='baixo':z=b0-t*curv*(7.7 if ID in ("CAIO","BENTO","MUSASHI","KOJIRO") else 11.4)
 if tag=='dentro':z=b0+t*(a-b0)
 if tag=='dentes':z=a-(a-b0)*t*.227*curv
 if tag=='lingua':z=b0+(a-b0)*t*.24*curv*(.82+.43*np.sin(np.abs(xt)*5.4))
 # O centro avança mais que os cantos.
 u={'alto':2.4,'baixo':2.33,'dentro':2.2,'dentes':2.98,'lingua':2.73}[tag]
 return pontos(lx*(.879 if k=='Boca' else 1.),z,u+(.9*np.sin(t*pi) if tag in ('alto','baixo') else 0.))
for nome,tag,mat0 in [('Lábio superior','alto',up),('Lábio inferior','baixo',lo),('Fenda','dentro',cav),('Dentes','dentes',dente),('Língua','lingua',lingua)]:
 comp(nome,lambda k:faixa(k,tag),mat0)
comp('Contorno da boca',lambda k:cinto(pontos(lx*(.879 if k=='Boca' else 1.),boca(k)[0],3.38),.85,False),ink)
comp('Sombra sob o lábio',lambda k:cinto(pontos(xt*8.54,-95.5-19*(k=='Boca')+.34*xt**2,.85),.69,False),ink)
for s in [-1,1]:
 # Concha da orelha orientada para a têmpora. A margem externa tem luz e perfil próprios.
 def pos(x,z,d):
  return [s*(99.+(.83 if ID=='CAIO' else .68)*x+.32*d),32.5-.77*x+d,z-29.+.24*x]
 q=np.array([[-9,-16],[-10,6],[1,17],[12,26],[23,33],[34,31],[42,21],[41,5],[35,-12],[29,-19],[16,-30],[1,-26]])
 shapes=[]
 for i in range(len(q)):
  a,b1,c,d=[q[k%len(q)] for k in (i-1,i,i+1,i+2)]
  for t in np.arange(5)/5.:shapes.append(b1+.5*t*(c-a+t*(2*a-5*b1+4*c-d+t*(-a+3*b1-3*c+d))))
 rows=[[pos(13+(x-13)*f,z*f,y) for x,z in shapes] for f,y in [(.02,-7),(.6,-5),(.92,-3),(1.,1),(.94,4),(.77,7),(.63,7),(.47,3.82),(.15,3),(.01,4)]]
 grade('Pavilhão',rows,orelha,fechar=True,rev=s>0,cont=1.37)
 for c in [[(2,2),(14,15),(34,20),(33,10)],[(24,14),(23,11),(25,7),(25,5)],[(10,16),(22,6),(32,-7),(9,-14)],[(10,9),(-1,3),(10,-3),(12,-4)],[(4,11),(3,3),(14,-10),(12,-26)],[(14,13),(12,7),(8,2),(6,-2)]]:
  linha('Hélice • linha',[pos(x,z,8.36) for x,z in bez(*c)],1.18)
