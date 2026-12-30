import json,os,sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[R]; import robo
L=json.load(open(R+"/ferramentas/teste_reescrita.json"))+[[m["titulo"],m["imagem"]] for m in json.load(open(R+"/estado/publicadas.json"))[-40:-9]]
for t,u in L: print("@@@",t[:55],robo.foto_feita_por_ia(u))
