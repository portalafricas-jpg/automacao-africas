"""Roda a página de vagas em modo de teste (não publica)."""
import os, runpy, sys
sys.argv = ["vagas.py", "teste"]
runpy.run_path(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "araraquara", "vagas.py"), run_name="__main__")
