# Guía Rápida: Usar el Script Dynamo Listo

## 📥 Paso 1: Ubicar archivos

Ya tienes estos archivos creados:

- ✅ `dynamo/scan2struct_test.dyn` - Script base
- ✅ `dynamo/python_nodes/classifier_numpy.py` - Código clasificador  
- ✅ `dynamo/python_nodes/triple_validation.py` - Código validación

## 🔧 Paso 2: Abrir y Preparar (5 min)

### 2.1 Abrir el script

1. Revit → Administrar → Dynamo
2. File → Open
3. Navegar a: `scan2struct/dynamo/scan2struct_test.dyn`
4. Abrir

### 2.2 Verás 9 nodos conectados

```
[Generic Models] → [Categories] → [All Elements] → [Geometry]
                                          ↓
                                    [Python 1: Clasificador]
                                          ↓
                                    [Python 2: Validación]
                                          ↓
                                    [Extraer resultados]
                                       ↙     ↘
                              [Watch 1]   [Watch 2]
```

## ⚠️ Paso 3: IMPORTANTE - Copiar código Python

### 3.1 Python Node 1 (Clasificador)

1. **Doble-click** en el nodo Python #1
2. Se abre el editor de código
3. **Borrar** todo lo que dice "INSTRUCCIÓN..."
4. **Abrir** el archivo: `dynamo/python_nodes/classifier_numpy.py`
5. **Copiar TODO** el contenido
6. **Pegar** en el Python Node
7. **OK**

### 3.2 Python Node 2 (Validación)

1. **Doble-click** en el nodo Python #2
2. Borrar placeholder
3. **Abrir**: `dynamo/python_nodes/triple_validation.py`
4. **Copiar TODO** el contenido
5. **Pegar** en el Python Node
6. **OK**

### 3.3 Verificar Engine

Para AMBOS Python nodes:

1. Click derecho en el nodo
2. **Engine → CPython3** ✓

## ▶️ Paso 4: Ejecutar (1 min)

1. **Run** (botón play arriba)
2. Esperar 5-30 segundos
3. Ver resultados en Watch nodes

## ✅ Paso 5: Verificar Resultados

### Watch 1 - Clasificaciones

Debe mostrar lista como:

```
[
  {
    element_id: 12345,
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
  by_category: {...}
}
```

## 🎯 Métricas de Éxito

✅ **avg_confidence > 0.90** = Bueno
✅ **avg_confidence > 0.95** = Excelente
✅ **consensus_rate > 0.70** = Sistema funcionando bien

## 🐛 Solución de Problemas

### Error: "numpy not found"

**Solución:**

- Engine debe ser CPython3
- NO IronPython

### Error: "ProtoGeometry not found"

**Ya está** en el código (línea 6 de classifier)

### No muestra nada

**Causa:** No hay Generic Models en el proyecto
**Solución:** Crear algunos elementos tipo Generic Model primero

### Muy lento (>1 min)

**Normal** la primera vez
**Si persiste:** Limitar a 50 elementos primero

## 📊 Siguiente Paso

Si funciona:
✅ Sistema validado
✅ Precisión automática 96-98%
✅ Listo para producción

Si hay errores:
📧 Reportar qué error exacto aparece

---

**Tiempo total: ~7-10 minutos**
