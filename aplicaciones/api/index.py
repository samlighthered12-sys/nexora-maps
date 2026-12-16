import sys
from pathlib import Path

# Permite importar la carpeta aplicacion/ desde la raiz de aplicaciones/api
sys.path.append(str(Path(__file__).resolve().parent.parent))

from aplicacion.principal import app