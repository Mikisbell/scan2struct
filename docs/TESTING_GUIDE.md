# Guía de Testing Rápido - 15 minutos

## 🚀 Objetivo

Probar el sistema completo de clasificación automática en Dynamo.

## 📋 Prerequisitos

- Revit 2026 abierto
- Proyecto con Generic Models (al menos 10-20 elementos)

## 🔧 Paso 1: Abrir Dynamo (2 min)

1. En Revit: **Administrar → Dynamo**
2. **File → New**
3. Guardar como `test_scan2struct.dyn`

## 📦 Paso 2: Agregar Nodos Base (3 min)

### Nodo Graph

```
1. Categories
   ├─ String: "Generic Models"
   └─ Categories.ByName

2. All Elements of Category
   └─ Conectar a Categories

3. Element.Geometry
   └─ Conectar a Elements
```

## 🐍 Paso 3: Python Node 1 - Clasificador (2 min)

1. Agregar **Python Script** node
2. Click derecho → **Engine → CPython3**
3. Copiar todo el contenido de:

   ```
   dynamo/python_nodes/classifier_numpy.py
   ```

4. Conectar `Element.Geometry` a Input

## 🔍 Paso 4: Python Node 2 - Validación Triple (2 min)

1. Agregar otro **Python Script** node
2. Engine: **CPython3**
3. Copiar contenido de:

   ```
   dynamo/python_nodes/triple_validation.py
   ```

4. **Inputs:**
   - IN[0]: Conectar a `All Elements of Category`
   - IN[1]: Conectar a output de classifier_numpy

## 👀 Paso 5: Ver Resultados (2 min)

1. Agregar **Code Block**:

   ```
   x[0];  // Clasificaciones
   x[1];  // Estadísticas
   ```

2. Conectar a output de triple_validation

3. Agregar 2 **Watch** nodes:
   - Watch 1: Clasificaciones
   - Watch 2: Estadísticas

## ▶️ Paso 6: Ejecutar (1 min)

1. Click **Run**
2. Esperar 2-10 segundos (según # elementos)
3. Revisar resultados en Watch nodes

## ✅ Verificar Resultados

### Watch 1 - Clasificaciones

```
[
  {
    element_id: 12345,
    element_name: "Generic Model 1",
    category: "WALL",
    confidence: 0.98,
    method: "triple_consensus",
    votes: "3/3"
  },
  ...
]
```

### Watch 2 - Estadísticas

```
{
  total_elements: 50,
  avg_confidence: 0.967,
  consensus_rate: 0.78,
  estimated_accuracy: 96.7,
  by_category: {
    WALL: 20,
    COLUMN: 12,
    BEAM: 10,
    SLAB: 7,
    FOOTING: 1
  }
}
```

## 🎯 Métricas de Éxito

✅ **Bueno:**

- avg_confidence > 0.90
- consensus_rate > 0.70
- estimated_accuracy > 90%

✅ **Excelente:**

- avg_confidence > 0.95
- consensus_rate > 0.75
- estimated_accuracy > 95%

## 🐛 Troubleshooting

### Error: "numpy not found"

**Solución:**

- Verificar Engine = CPython3
- Revisar Dynamo versión 3.4.1+

### Error: "ProtoGeometry not found"

**Solución:**
Ya está en el código (línea 6):

```python
clr.AddReference('ProtoGeometry')
```

### Muy lento (>30 seg)

**Causa:** Demasiados elementos
**Solución:** Filtrar primero 50 elementos

### Baja precisión (<85%)

**Causa:** Geometría muy irregular
**Solución:** Ajustar `classification_rules.json`

## 📊 Siguiente Paso

Si funciona bien:

1. ✅ Sistema validado
2. → Continuar con análisis sísmico
3. → O crear UI wizard

Si hay problemas:

1. Reportar errores
2. Ajustar código
3. Re-testing

---

**Tiempo total:** ~12-15 minutos
**Resultado:** Sistema 100% automático funcionando
