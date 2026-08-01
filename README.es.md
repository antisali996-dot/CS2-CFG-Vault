<p align="center">
  <a href="README.md">简体中文</a> · <a href="README.en.md">English</a> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.es.md">Español</a> · <a href="README.ru.md">Русский</a>
</p>

<p align="center">
  <img src="icon256.png" alt="CS2 CFG Vault" width="120">
</p>

<h1 align="center">CS2 CFG Vault</h1>

<p align="center">Una herramienta de escritorio para gestionar los archivos de configuración CFG de varias cuentas de CS2</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.12+">
  <img src="https://img.shields.io/badge/PyQt6-6.5+-41CD52?style=flat-square&logo=qt&logoColor=white" alt="PyQt6">
  <img src="https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white" alt="SQLite">
  <img src="https://img.shields.io/badge/Platform-Windows-0078D6?style=flat-square&logo=windows&logoColor=white" alt="Windows">
  <img src="https://img.shields.io/badge/License-MIT-green?style=flat-square" alt="MIT License">
</p>

## Introducción

CS2 CFG Vault es una herramienta de escritorio creada con Python y PyQt6 para gestionar los archivos de configuración CFG de varias cuentas de CS2. Crea categorías por cuenta o escenario, guarda, edita y busca archivos CFG, cópialos al portapapeles con un clic o exporta copias de seguridad ZIP para migrar a otro dispositivo.

## Características

- Gestión de categorías: crear, renombrar y eliminar categorías con notas; se crean categorías de ejemplo al primer inicio
- Gestión de archivos: importación múltiple, renombrar, eliminar y ver información; arrastra una carpeta para empaquetarla automáticamente como ZIP
- Copia rápida: copia un archivo CFG o combina y copia una categoría completa al portapapeles
- Editor integrado: fuente monoespaciada, números de línea, resaltado de sintaxis CS2 CFG, guardar y cancelar
- Búsqueda de texto completo: busca por nombre y contenido de archivo
- Importar/exportar: exporta categorías como ZIP e importa ZIP para restaurar

## Flujo de uso

```mermaid
flowchart TD
    A[Iniciar CS2 CFG Vault] --> B[Crear o seleccionar una categoría]
    B --> C[Importar archivos CFG]
    B --> C2[Arrastrar una carpeta para empaquetarla en ZIP]
    C --> D[Editar, renombrar, buscar y gestionar archivos]
    C2 --> D
    D --> E[Copiar al portapapeles]
    E --> F[Pegar en la carpeta cfg de CS2]
    D --> G[Exportar categoría como ZIP]
    G --> H[Hacer copia de seguridad o compartir con otro dispositivo]
    H --> I[Importar ZIP en otro dispositivo]
    I --> B
```

## Instrucciones de uso

### Primer inicio

1. La aplicación crea `configs/cfg_vault.db` y las categorías de ejemplo: 主号, 小号1, 小号2, 训练, 测试
2. Puedes eliminar las categorías de ejemplo y crear las tuyas

### Crear una categoría

1. Haz clic en “+ 新建分类” (Nueva categoría) a la izquierda
2. Introduce el nombre de la categoría y, opcionalmente, una nota
3. La categoría aparece en la lista izquierda y su carpeta es `configs/<nombre de la categoría>/`

### Importar CFG

1. Selecciona una categoría a la izquierda
2. Haz clic en “导入 CFG” (Importar CFG) en el panel central
3. Elige uno o varios archivos `.cfg`
4. Los archivos se copian a la carpeta de la categoría y se registran en la base de datos; los nombres duplicados reciben un número

También puedes arrastrar una carpeta completa a la lista central. La aplicación la empaqueta automáticamente como ZIP en `configs/<nombre de la categoría>/zips/`.

### Editar CFG

1. Selecciona un archivo CFG
2. Haz doble clic en el archivo o haz clic en “编辑文件” (Editar archivo) a la derecha
3. Edita en el editor integrado, que incluye números de línea y resaltado de sintaxis
4. Haz clic en “保存” (Guardar) o “取消” (Cancelar)

### Copiar CFG

1. Selecciona un archivo CFG
2. Haz clic en “复制文件” (Copiar archivo) para copiar su contenido al portapapeles
3. Pégalo en la carpeta `cfg` de CS2 en tu biblioteca de Steam

Haz clic en “复制整个分类” (Copiar categoría completa) para combinar y copiar todos los archivos, separados por marcadores `// === nombre del archivo ===`.

### Búsqueda

1. Escribe una palabra clave en el cuadro de búsqueda superior
2. Los resultados coinciden con nombres y contenidos de archivos
3. Vacía el cuadro de búsqueda para volver a la categoría actual

### Exportar e importar ZIP

Exportar:

1. Selecciona una categoría
2. Haz clic en “导出 ZIP” (Exportar ZIP) a la derecha
3. Elige una ubicación para generar un ZIP con todos los archivos CFG

Importar:

1. Haz clic en “导入 ZIP” (Importar ZIP) o usa el menú “文件 -> 导入 ZIP...” (Archivo -> Importar ZIP...)
2. Elige un archivo ZIP exportado anteriormente
3. La aplicación crea una categoría con el nombre del ZIP y restaura los archivos; los duplicados reciben una marca de importación

## Requisitos

- Python 3.12+
- PyQt6

## Instalación y ejecución

```bash
git clone https://github.com/antisali996-dot/CS2-CFG-Vault.git
cd CS2-CFG-Vault
pip install -r requirements.txt
python main.py
```

## Compilar EXE

Ejecuta `build_exe.bat` directamente. El script instala dependencias, genera el icono, empaqueta la aplicación con PyInstaller y crea un acceso directo en el escritorio.

También puedes compilar manualmente:

```bash
pip install pyinstaller
pyinstaller CS2_CFG_Vault.spec
```

## Estructura del proyecto

```
CS2_CFG_Vault
├── main.py              # Punto de entrada del programa
├── ui/
│   ├── main_window.py   # Ventana principal
│   └── widgets.py       # Componentes personalizados
├── core/
│   ├── cfg_manager.py   # Lógica de gestión de configuraciones
│   └── file_manager.py  # Operaciones de archivos
├── database/
│   └── database.py      # Capa de base de datos SQLite
├── configs/             # Almacenamiento de CFG (creado automáticamente)
├── resources/           # Archivos de recursos
├── generate_icon.py     # Script de generación de iconos
├── requirements.txt     # Dependencias
└── README.md            # Este documento
```

## Almacenamiento de datos

- Base de datos SQLite: `configs/cfg_vault.db`
- Archivos CFG: `configs/<nombre de la categoría>/`
- ZIP de carpetas arrastradas: `configs/<nombre de la categoría>/zips/`

## Licencia

Este proyecto se distribuye bajo la [MIT License](LICENSE).
