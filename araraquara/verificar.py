"""Araraquara News: teste de gravação no Drive (uma foto do banco Prefeitura vai para a Biblioteca/teste)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import drive_an
print("gravado:", drive_an.gravar_foto("https://lh3.googleusercontent.com/d/1hbj_sY8aR3T9xo43OIkaFiW", "teste", "teste-de-gravacao-do-robo"))
