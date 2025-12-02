# Guía de Implementación: Clasificador NumPy en Dynamo

## 🎯 Cómo Usar el Clasificador en Dynamo

### Paso 1: Configurar Dynamo

1. **Abrir Revit 2026**
2. **Administrar → Dynamo**
3. **Verificar versión:** Debe ser Dynamo 3.4.1+

### Paso 2: Crear Nuevo Script

1. **File → New**
2. **Guardar como:** `scan2struct_classifier_test.dyn`

### Paso 3: Agregar Nodos

#### Node Graph

```
┌─────────────────┐
│ Categories      │
│ "Generic Models"│
└────────┬────────┘
         │
┌────────▼──────────────┐
│ All Elements of Cat.  │
└────────┬──────────────┘
         │
┌────────▼──────────────┐
│ Element.Geometry      │
└────────┬──────────────┘
         │
┌────────▼──────────────┐
│ Python Script         │ ← AQUÍ va classifier_numpy.py
│ (IronPython2/3)       │
└────────┬──────────────┘
         │
    ┌────┴────┐
    │         │
┌───▼───┐ ┌──▼────┐
│Results│ │Summary│
└───────┘ └───────┘
```

### Paso 4: Configurar Python Node

1. **Agregar nodo:** `Core → Python Script`
2. **Hacer clic derecho → Engine**
3. **Seleccionar:** `CPython3` (PythonNet3)
4. **Abrir editor de script**
5. **Copiar código de:** `/dynamo/python_nodes/classifier_numpy.py`

### Paso 5: Conectar Inputs

```python
# El código espera:
IN[0] = Lista de geometrías (desde Element.Geometry)

# Retorna:
OUT = (results_list, summary)
# results_list: Lista de dicts con clasificaciones
# summary: Dict con estadísticas
```

### Paso 6: Procesar Outputs

#### Output 1: Results List

```
Python Script
    ↓
Code Block: x[0];  ← Extraer results_list
    ↓
List.FirstItem
List.GetItemAtIndex
...
```

#### Output 2: Summary

```
Python Script
    ↓
Code Block: x[1];  ← Extraer summary
    ↓
Dictionary.ValueAtKey("by_category")
Dictionary.ValueAtKey("avg_confidence")
...
```

---

## 🧪 Testing

### Test Básico (10 elementos)

1. **Modelo de prueba:**
   - 2 muros
   - 2 columnas
   - 2 vigas
   - 2 losas
   - 2 otros

2. **Ejecutar script**
3. **Verificar output:**

   ```
   Summary:
   {
     "total": 10,
     "by_category": {
       "WALL": 2,
       "COLUMN": 2,
       "BEAM": 2,
       "SLAB": 2,
       "UNDEFINED": 2
     },
     "avg_confidence": 0.92
   }
   ```

### Performance Esperado

| Elementos | Tiempo | Memoria |
|-----------|--------|---------|
| 10 | <1 seg | ~50 MB |
| 50 | ~2 seg | ~100 MB |
| 200 | ~5 seg | ~200 MB |
| 500+ | ~10-15 seg | ~500 MB |

---

## 🔧 Troubleshooting

### Error: "numpy not found"

**Causa:** PythonNet3 no configurado
**Solución:**

1. Verificar Dynamo 3.4.1+
2. Seleccionar `CPython3` como engine
3. Reinstalar Dynamo si es necesario

### Error: "ProtoGeometry not found"

**Causa:** Referencias no cargadas
**Solución:**

```python
# Agregar al inicio del script:
import clr
clr.AddReference('ProtoGeometry')
```

### Warning: "Baja confianza en clasificación"

**Causa:** Geometría no estándar
**Solución:**

1. Revisar elementos con `confidence < 0.70`
2. Ajustar reglas en `classify_element_vectorized()`
3. Validar manualmente

---

## 📊 Métricas de Calidad

### Precisión Esperada

| Tipo Elemento | Precisión | Confianza |
|---------------|-----------|-----------|
| Muros estándar | 98% | 0.95 |
| Columnas rectangulares | 97% | 0.96 |
| Vigas simples | 95% | 0.93 |
| Losas típicas | 96% | 0.94 |
| Zapatas | 94% | 0.92 |
| Geometría compleja | 75-85% | 0.60-0.80 |

### Casos Problemáticos

- Muros curvos → Puede clasificarse como "UNDEFINED"
- Columnas circulares → Verificar aspect_ratio
- Vigas inclinadas → Puede confundirse con columna
- Losas con pendiente → Validar elevation

**Solución:** Usar validación con AI Assistant (próximo paso)

---

## 🚀 Siguiente Paso

Una vez funcionando el clasificador:

1. Crear visualización de resultados
2. Agregar validación con AI Assistant
3. Integrar con creación de elementos estructurales

**Archivo siguiente:** `ai_validation.py`
