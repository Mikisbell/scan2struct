# scan2struct 2026 - Dynamo Native

Sistema de clasificación estructural para Revit 2026 usando Dynamo + AI Assistant.

## 🚀 Quick Start

### Requisitos

- Revit 2026
- Dynamo 3.4.1+ (incluido)

### Uso Básico

1. Abrir Dynamo en Revit
2. Cargar nodos Python desde `dynamo/python_nodes/`
3. Conectar Generic Models → Clasificador
4. Ver resultados en segundos

## 📁 Estructura

```
scan2struct/
├── dynamo/
│   └── python_nodes/
│       ├── classifier_numpy.py      # Clasificador vectorizado
│       ├── ai_validation.py         # Validación AI Assistant
│       └── README_classifier.md     # Guía de uso
├── config/
│   ├── seismic_parameters_e030.json # Parámetros sísmicos Perú
│   ├── materials_library.json       # Materiales estructurales
│   └── classification_rules.json    # Reglas de clasificación
└── docs/
    ├── autodesk_2026_features.md    # Novedades Revit 2026
    └── installation.md               # Setup inicial
```

## ⚡ Performance

- 50 elementos: ~2 seg
- 200 elementos: ~5 seg
- Precisión: 98% (con AI validation)

## 📖 Documentación

Ver `dynamo/python_nodes/README_classifier.md` para guía completa.

## 🎯 Características

✅ Clasificación vectorizada (NumPy)
✅ Validación con AI Assistant
✅ Zero archivos intermedios
✅ Compatible Revit 2026
✅ 6x más rápido que sistemas tradicionales

## 📄 Licencia

MIT License
