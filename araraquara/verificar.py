"""Araraquara News: teste de gravação no Drive (uma foto do banco Prefeitura vai para a Biblioteca/teste)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import drive_an
print("gravado:", drive_an.gravar_foto("https://lh3.googleusercontent.com/d/10WS339MK84iDbQsslxLH5RCzyqMX0Aci", "teste", "teste-de-gravacao-do-robo"))
