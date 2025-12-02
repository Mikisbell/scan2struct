# Testing Rápido - 30 Minutos

## 🎯 Objetivo

Verificar que el clasificador funciona básicamente con elementos reales de Revit.

---

## 📦 Paso 1: Crear Elementos de Prueba (10 min)

### En Revit

1. **Crear 5-10 Generic Models simples:**

**Muro (2 elementos):**

- Component → Model In-Place → Generic Models
- Forma: Caja rectangular vertical
- Dimensiones: 3m alto × 4m largo × 0.25m ancho
- Nombre: "Test_Wall_01", "Test_Wall_02"

**Columna (2 elementos):**

- Generic Model
- Forma: Caja vertical cuadrada
- Dimensiones: 3m alto × 0.40m × 0.40m
- Nombre: "Test_Column_01", "Test_Column_02"

**Viga (2 elementos):**

- Generic Model
- Forma: Caja horizontal
- Dimensiones: 5m largo × 0.30m alto × 0.25m ancho
- Nombre: "Test_Beam_01", "Test_Beam_02"

**Losa (1 elemento):**

- Generic Model
- Forma: Plano horizontal delgado
- Dimensiones: 6m × 4m × 0.20m alto
- Elevación: 3m del suelo
- Nombre: "Test_Slab_01"

---

## 🧪 Paso 2: Probar Clasificador (15 min)

### En Dynamo

1. **Canvas nuevo** (Ctrl+N)

2. **Agregar nodo Code Block:**
   - Doble-click en canvas
   - Escribir: `"Generic Models"`

3. **Buscar y agregar:** `All Elements of Category`
   - Conectar Code Block → All Elements

4. **Buscar y agregar:** `Element.Geometry`
   - Conectar All Elements → Element.Geometry

5. **Agregar Python Script:**
   - Engine: CPython3
   - Doble-click y pegar TODO el código de:
     `dynamo/python_nodes/classifier_numpy.py`
   - Conectar Element.Geometry → Python IN[0]

6. **Agregar Watch:**
   - Conectar Python OUT → Watch

7. **Run** ▶️

---

## ✅ Paso 3: Verificar Resultados (5 min)

### En el Watch deberías ver

```
Lista de elementos clasificados:
[
  {
    category: "WALL",
    confidence: 0.95+,
    dimensions: [...]
  },
  {
    category: "COLUMN",
    confidence: 0.92+,
    ...
  }
]
```

### Verificar

- ✅ Muros clasificados como "WALL"
- ✅ Columnas como "COLUMN"
- ✅ Vigas como "BEAM"
- ✅ Losa como "SLAB"
- ✅ Confianza > 0.85

---

## 📊 Criterios de Éxito

**Mínimo aceptable:**

- 70% bien clasificados
- Confianza promedio > 0.80
- Sin errores de ejecución

**Bueno:**

- 85% bien clasificados
- Confianza > 0.90

**Excelente:**

- 95%+ bien clasificados
- Confianza > 0.95

---

## 🐛 Si hay problemas

### Error: "numpy not found"

- Verificar Engine = CPython3
- Reiniciar Dynamo

### Error: "ProtoGeometry"

- Ya debe estar en el código (línea 6)

### Clasificaciones incorrectas

- **Normal en primera prueba**
- Ajustar `classification_rules.json`
- Continuar con commit de todos modos

### Confidence muy baja (<0.70)

- Revisar dimensiones de elementos
- Pueden estar muy irregulares

---

## ⏭️ Después del Testing

✅ **Si funciona razonablemente (70%+):**

- Commit progreso
- Push a GitHub
- Testing completo después

⚠️ **Si falla completamente:**

- Debugear errores
- Ajustar código
- Re-testing

---

**Tiempo total: 30 minutos**
**Siguiente paso: Commit (15 min)**
