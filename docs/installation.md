# Guía de Instalación

## Requisitos Previos

Antes de comenzar, asegúrate de tener:

- **Windows 10/11** con WSL2 habilitado
- **Autodesk Revit 2026** o superior
- **Privilegios de administrador** para la instalación de WSL

## Paso 1: Configuración de WSL2

### Habilitar WSL2

Abre PowerShell como Administrador y ejecuta:

```powershell
wsl --install
```

Reinicia tu computadora cuando se te solicite.

### Instalar Ubuntu

```powershell
wsl --install -d Ubuntu-22.04
```

Crea un nombre de usuario y contraseña cuando se te solicite.

## Paso 2: Configuración del Entorno Python

### Opción A: Usando venv (Recomendado)

```bash
# Actualizar paquetes del sistema
sudo apt update && sudo apt upgrade -y

# Instalar dependencias de Python
sudo apt install python3-pip python3-venv -y

# Crear entorno virtual
python3 -m venv ~/basilica-env

# Activar entorno
source ~/basilica-env/bin/activate

# Instalar dependencias del proyecto
pip install -r requirements.txt
```

### Opción B: Usando Conda

```bash
# Descargar Miniconda
wget https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh

# Instalar Miniconda
bash Miniconda3-latest-Linux-x86_64.sh

# Crear entorno desde archivo
conda env create -f environment.yml

# Activar entorno
conda activate basilica-env
```

## Paso 3: Configuración de Dynamo

1. Abre **Autodesk Revit 2026**
2. Navega a la pestaña **Administrar** → **Dynamo**
3. Haz clic en **Abrir** → Navega a `scripts/dynamo/`
4. Carga `import_classified_elements.dyn`

## Paso 4: Verificar la Instalación

Prueba el entorno Python:

```bash
python3 -c "import open3d; import sklearn; print('¡Instalación exitosa!')"
```

## Solución de Problemas

### Problemas con WSL

Si WSL falla al iniciar:

```powershell
wsl --update
wsl --shutdown
wsl
```

### Errores de Importación de Python

Asegúrate de que el entorno virtual esté activado:

```bash
source ~/basilica-env/bin/activate
```

### Errores de Scripts de Dynamo

Verifica la compatibilidad de la versión de Dynamo (Revit 2026 incluye Dynamo 2.19+)

## Siguientes Pasos

Continúa con [workflow.md](workflow.md) para instrucciones de uso.
