"""Baixa a capa de um vídeo do YouTube para o repositório (o site do Araraquara News não aceita a foto direto do YouTube)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import robo_an
url = robo_an.guardar_capa_video(sys.argv[1])
print("Capa guardada:", url or "NÃO BAIXOU")
sys.exit(0 if url else 1)
