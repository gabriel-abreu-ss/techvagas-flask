# =====================================================================
# Modelo do arquivo WSGI para o PythonAnywhere.
#
# Na aba "Web" do PythonAnywhere, clique no link do "WSGI configuration file"
# (algo como /var/www/SEUUSUARIO_pythonanywhere_com_wsgi.py), apague o conteúdo
# e cole o código abaixo, trocando SEUUSUARIO pelo seu usuário.
# =====================================================================
import sys

caminho_projeto = "/home/SEUUSUARIO/techvagas"
if caminho_projeto not in sys.path:
    sys.path.insert(0, caminho_projeto)

# O config.py já carrega o .env da pasta do projeto
from app import app as application  # noqa: E402,F401
