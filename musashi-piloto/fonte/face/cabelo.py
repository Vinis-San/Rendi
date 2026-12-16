"""Cortes originais. Calota de implantação, massas secundárias, cachos e fios."""
R=random.Random(3144)
def cel(nome,frontal,sombra,realce):
 m=mat(nome);m.diffuse_color=rgb(frontal)
 n=node(m,'NewGeometry').outputs['Normal']
 v=node(m,'VectorMath',n,(-.41,-.2,.89));v.operation='DOT_PRODUCT'
 p=mix(m,calc(m,'LESS_THAN',v.outputs[1],-.088),rgb(frontal),rgb(sombra))
 p=mix(m,calc(m,'GREATER_THAN',v.outputs[1],.66),p,rgb(realce));out(m,p)
 return m
fios=cel('Cabelo • massas',cast,baixo,reflexo)
meio=tinta('Mechas • sombra',baixo);claro=tinta('Mechas • brilho',luz)
chao=tinta('Mechas • corpo',cast);plano=tinta('Mechas • plano de luz',reflexo)
def bolha(nome,c,raio,m=fios,cont=1.4,v=16,dy=0,dx=0):
 a,u=np.meshgrid(np.arange(v*2)*pi/v,np.linspace(-1.562,1.562,v))
 x,y,z=raio
 X=x*np.cos(u)*np.sin(a);Y=y*np.cos(u)*np.cos(a);Z=z*np.sin(u)
 P=np.stack([X+dy*Z,Y+dx*Z,Z],-1)+np.array(c)
 return grade(nome,P,m,fechar=True,cont=cont)
def mecha(p,r,m=fios,cont=1.32,taper=True,titulo="Mecha"):
 return grade(titulo,cinto(p,r,taper,11),m,fechar=True,rev=True,cont=cont)
def cota_cabelo(a,z,folga=0):
 # Os raios seguem as secções reais da cabeça. A folga evita que o couro
 # cabeludo atravesse as têmporas e que os fios flutuem atrás das orelhas.
 w,d,c,k=secoes(np.minimum(163.,z*.907))
 X=(w*1.08+folga)*np.sin(a)
 Y=c+np.where(np.cos(a)>0,(d-c)*1.095+folga,(c-k)*1.078+folga)*np.cos(a)
 f=1.-np.sqrt(np.clip((189.-z)/9.3,0.,1.))
 return np.stack([X*(1-f),Y*(1-f),z],-1)
def coste(a,t,folga=0):
 B={'MARA':111,'NINA':88,'CAIO':72,'BENTO':104,'MUSASHI':104,'KOJIRO':106}[ID]
 e=B-47*np.sin(a)**2-123*(1-np.cos(a))*.5-6*np.sin(4*a)-5*np.sin(11*a)
 e-=({'BENTO':44,'MARA':39,'CAIO':9,'NINA':18,'MUSASHI':42,'KOJIRO':40}[ID])*np.exp(-((abs(a)-1.11)/.147)**2)
 e-=39*np.exp(-((abs(a)-2.65)/.81)**2)
 return cota_cabelo(a,189.-(189.-e)*(1-np.cos(t*1.571)),folga)
a,t=np.meshgrid(np.linspace(-pi,pi,144,endpoint=False),np.r_[.001,np.linspace(.044,1,35),1.003,1.008])
m=coste(a,t);m[-2:]*=np.array([.94,.69])[:,None,None]
grade('Implantação',m,fios,fechar=True,rev=True,cont=1.5)
for j in range(95):
 a=R.uniform(-pi,pi)
 t=np.linspace(R.uniform(.3,.81),R.uniform(.951,1.006),24)
 q=coste(a+1.26*(1-t)**2+.06*np.sin(7*t+1.5*j)*(1-t),t,1.03)
 linha('Risco de pente',q,R.uniform(.43,1.32),R.choice([ink,meio,meio,plano,claro]))
# Feixes curtos em torno das áreas iluminadas, com interrupções entre os fios.
Risc=random.Random(913)
for trecho in (-2.74,-2.08,-1.62,-.86,.66,1.62,2.23):
 for j in range(11):
  v=trecho+j*.034+Risc.uniform(-.006,.012)
  t=np.linspace(Risc.uniform(.52,.58),Risc.uniform(.63,.84),11)
  a=v+1.15*(1.-t)**2
  linha('Fio de luz',coste(a,t,1.4),Risc.uniform(.64,1.99),Risc.choice([plano,plano,meio,ink,claro]))
def cacho(c,r,volta=0):
 x,y,z=c
 bolha('Cacho • núcleo',c,(r,r*.93,r*1.07),fios,1.0,11)
 # Fita de contorno de cada anel enrolada sobre a superfície exterior.
 u=np.linspace(-1.31,3.78,23)+volta
 for w,mat0 in ((.77,ink),(.92,plano)):
  P=np.stack([x+r*w*np.cos(u),y+r*(sqrt(1-w*w)+.05)*np.ones_like(u),z+r*1.07*w*np.sin(u)],-1)
  linha('Anel de tinta',P,r*.055,mat0)
def fio_solto(s,p,r=2.1):
 q=np.vstack([bez(*p[j:j+4],13)[:-1] for j in range(0,len(p)-3,3)])
 q[:,0]*=s
 linha('Fio solto',q,r,meio)
if ID=='NINA':
 # Massa elevada junto à nuca e contorno quebrado nos dois eixos.
 bolha('Puff alto • centro',(-8,-54,163),(113,108,83),fios,1.35,27,dy=-.08)
 for z,count,r in [(133,15,30),(177,16,34),(215,11,30),(231,6,28)]:
  for j in range(count):
   v=(j+.31*R.random())*2*pi/count
   w=(96 if z<=177 else 72 if z==215 else 43)*R.uniform(.91,1.1)
   cacho((-9+w*sin(v),-54+w*cos(v),z+R.uniform(-9,8)),r*R.uniform(.8,1.26),v)
 faixa=cel('Faixa • coral','ed504d','9e2742','ff8366')
 a,t=np.meshgrid(np.linspace(-pi,pi,122,endpoint=False),np.linspace(0,2*pi,18))
 v=95+15*np.sin(t)-5*np.sin(a+.8)-52*(1-np.cos(a))
 W=1.016+.036*np.cos(t)
 q=cota_cabelo(a,v,5.1+4.6*np.cos(t))
 # Enrolado na diagonal, com borda superior de luz.
 grade('Faixa de tecido',q,faixa,rev=False,cont=1.25)
 for i in (2,15):
  linha('Costura da faixa',q[i]*1.009,1.24,claro if i==10 else ink,False)
 for s in (-1,1):
  for i in range(4):
   cacho((s*(93+5*i),84-i*11,51-i*11),14+R.random()*5,s*i)
  fio_solto(s,[(91,108,71),(118,99,58),(70,111,35),(87,104,14),(105,98,-8),(66,102,-1),(91,81,-27)],3.1)
  bolha('Brinco',(s*106,33,-49),(6,6,6),cel('Ouro','eca34b','a54126','ffde7c'),1.07,12)
elif ID=='CAIO':
 for z,n,w in [(75,18,117),(119,17,112),(149,13,83),(173,8,49)]:
  for j in range(n):
   a=(j+R.uniform(-.11,.21))*2*pi/n
   X=w*.92*sin(a);Y=w*1.25*cos(a)
   Z=z-34*(1-cos(a))*(1.04 if z<88 else .46)
   cacho((X,Y,Z+R.uniform(-12,11)),R.uniform(21.,33.5),a)
 for i in range(6):
  u=i*15
  cacho((u-38,151.-u*.177,85.-u*.124),19+i*1.3,.4*i)
 for s in (-1,1):
  fio_solto(s,[(38,143,92),(49,168,75),(17,150,52),(31,152,45),(49,158,34),(55,146,60),(44,151,56)],3)
elif ID=='MARA':
 # Mechas separadas por uma risca à esquerda do rosto.
 for s in (-1,1):
  for i in range(10):
   t=i/9
   P=bez([-21,123-39*t,136+28*t],[s*38,193-35*t,74+97*t],[s*141,85-88*t,116+19*t],[s*87,19-69*t,-2.+32*t],36)
   mecha(P,16.7-1.7*t,fios,.82)
   for k in (-1,1):
    ligne=P+np.array([0,11.,k*3])
    ligne[:,1]+=4*np.sin(np.linspace(0,pi,len(P)))
    linha('Reflexo',ligne,.93,claro if k==1 else meio)
  fio_solto(s,[(88,103,115),(117,112,48),(78,91,21),(97,77,-8),(112,67,-22),(91,78,-39),(95,59,-46)],3.45)
  fio_solto(s,[(82,110,115),(105,123,78),(109,80,54),(92,84,16)],.81)
  bolha('Ponto de luz',(s*108,30,-50),(4,5,5),tinta('Prata','ffdfc2'),1.,11)
 # Três mechas alternadas e ponta amarrada.
 for j in range(8):
  z=50-j*22
  s=(-1)**j
  x=37+j*11
  r=34-j*1.6
  bolha('Trança',(x+s*r*.43,-139+4*j,z),(r,r,1.32*r),fios,1.48,16,dy=-s*.6)
 bolha('Laço',(116,-109,-118),(19,24,12),meio)
 bolha('Ponta da trança',(121,-102,-137),(18,21,27),fios,1.,16,dy=-.14,dx=-.51)
elif ID=='KOJIRO':
 # Cabelo longo liso penteado para trás com rabo alto de samurai.
 for i in range(14):
  t=i/13
  P=bez([-82+164*t,72,92],[ -68+136*t,112,154],[ -50+100*t,-45,172],[ -24+48*t,-132,126],32)
  mecha(P,21.-2.*t,fios,1.05)
 bolha('Coque • Kojiro',(0,-128,124),(34,38,44),fios,1.3,18)
 for j in range(5):
  P=bez([0,-140,120],[8*sin(j),-162,78-10*j],[12*cos(j),-168,25-12*j],[6*sin(j),-155,-38-10*j],24)
  mecha(P,16.-1.8*j,meio,0.9)
 for s in (-1,1):
  for j in range(4):
   Q=bez([92*s,55-j*6,80],[110*s,68-j*7,54],[108*s,16-j*6,28],[94*s,28-j*5,-14],22)
   mecha(Q,10.-.5*j,meio,1.)
elif ID=='MUSASHI':
 # Cabelo rústico em chonmage + faixa hachimaki clara na testa + barba curta.
 for i in range(15):
  t=i/14
  P=bez([-84+168*t,74,88],[-72+144*t,140,144],[-46+92*t,-35,174],[-20+40*t,-118,136],32)
  mecha(P,22.-2.5*t,fios,1.1)
 bolha('Chonmage • Musashi',(0,-96,158),(36,42,38),fios,1.35,18)
 for s in (-1,1):
  fio_solto(s,[(86,98,82),(108,88,46),(94,76,12),(98,64,-24)],3.2)
 faixa=cel('Hachimaki','efe5d1','b9a892','fff8ec')
 a,t=np.meshgrid(np.linspace(-pi,pi,122,endpoint=False),np.linspace(0,2*pi,18))
 v=78+12*np.sin(t)-4*np.sin(a+.6)-34*(1-np.cos(a))
 q=cota_cabelo(a,v,4.8+4.2*np.cos(t))
 grade('Faixa Hachimaki',q,faixa,rev=False,cont=1.25)
 # Barba curta rústica
 a,t=np.meshgrid(np.linspace(-1.43,1.43,117),np.linspace(0,1,29))
 lim=np.interp(abs(a),[0,.13,.29,.43,.63,.97,1.28,1.43],[-99,-104,-104,-91,-71,-54,-1,14])
 H=-145.28+(lim+145.28)*t
 w,*_=secoes(H)
 X=w*np.sin(a);D=frente(X,H)
 Z=H+apoio_do_queixo(X,D,H)
 Y=D+3.09*suave((-H-99.)/33.)*suave((D-89.)/36.)+3.1*np.exp(-((H+122.)/13.6)**2-((np.abs(X)-39.)/24.)**2)*suave((D-71.)/40.)
 def barb(p):
  x,y,z=np.moveaxis(p,-1,0)
  f=suave((-z-61)/76.)*suave((y+75)/160.)
  return np.stack([x*(1.-.048*f),y-1.7*f,z-9.1*f],-1)
 P=np.stack([X*1.055,Y+7,Z-4],-1)
 ob=grade('Barba curta',P,fios);chave(ob,'Boca',barb(P))
 for i in range(55):
  k=R.randrange(117);j=R.randrange(10,28)
  p=P[j-4:j+2,k]*np.array([1.012,1.012,1.006])
  ob=linha('Pelos da barba',p,.85,R.choice([ink,plano,meio]));chave(ob,'Boca',cinto(barb(p),.85))
else:
 # Cabelo recuado, quiff lateral e costeletas.
 for i in range(17):
  t=i/16
  P=bez([-88+75*t,71-25*t,74+90*t],[-58+82*t,162-76*t,139+47*t],[32+65*t,152-113*t,129+10*t],[95+7*t,55-88*t,53+13*t],39)
  mecha(P,23.-3.*t,fios,1.1)
  linha('Reflexo do topete',P+np.array([0,16,10]),1.6,plano)
 for s in (-1,1):
  for j in range(6):
   Q=bez([94*s,57-j*7,82],[113*s,76-j*8,59],[113*s,19-j*7,33],[98*s,34-j*5,-17],26)
   mecha(Q,11.-.5*j,meio,1.)
  for j in range(3):
   linha('Pé de galinha',arco2(bez((s*48,-17-j*3),(s*56,-21-j*3),(s*62,-19-j*3),(s*76,-11-j*4)),1.4),.63,soft)
 # Barba desenhada sobre uma segunda pele, segue a abertura da mandíbula.
 a,t=np.meshgrid(np.linspace(-1.43,1.43,117),np.linspace(0,1,29))
 lim=np.interp(abs(a),[0,.13,.29,.43,.63,.97,1.28,1.43],[-99,-104,-104,-91,-71,-54,-1,14])
 H=-145.28+(lim+145.28)*t
 w,*_=secoes(H)
 X=w*np.sin(a);D=frente(X,H)
 Z=H+apoio_do_queixo(X,D,H)
 Y=D+3.09*suave((-H-99.)/33.)*suave((D-89.)/36.)+3.1*np.exp(-((H+122.)/13.6)**2-((np.abs(X)-39.)/24.)**2)*suave((D-71.)/40.)
 def barb(p):
  x,y,z=np.moveaxis(p,-1,0)
  f=suave((-z-61)/76.)*suave((y+75)/160.)
  return np.stack([x*(1.-.048*f),y-1.7*f,z-9.1*f],-1)
 P=np.stack([X*1.055,Y+7,Z-4],-1)
 ob=grade('Barba curta',P,fios);chave(ob,'Boca',barb(P))
 for i in range(65):
  k=R.randrange(117);j=R.randrange(10,28)
  p=P[j-4:j+2,k]*np.array([1.012,1.012,1.006])
  ob=linha('Pelos da barba',p,.85,R.choice([ink,plano,meio]));chave(ob,'Boca',cinto(barb(p),.85))
 for s in (-1,1):
  for j in range(4):
   p=arco2(bez([0,-60-j*2],[s*17,-54-j*3],[s*37,-59-j*3],[s*46,-81-j*3],31),3.7)
   ob=mecha(p,5.-j*.34,meio,0)
   moved=p.copy();moved[:,2]+=12*np.linspace(1,0,31)
   chave(ob,'Boca',cinto(moved,5.-j*.34,True,11))
   moved=p.copy();moved[:,2]+=10*np.linspace(0,1,31)**1.7
   chave(ob,'Cantos',cinto(moved,5.-j*.34,True,11))
