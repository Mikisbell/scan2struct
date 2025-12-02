# Scripts de Dynamo

## Descripci\u00f3n General

Estos scripts de Dynamo automatizan la importaci\u00f3n y creaci\u00f3n de elementos BIM en Revit a partir de datos de nubes de puntos clasificados.

## Scripts

### 1. `import_classified_elements.dyn`

**Prop\u00f3sito:** Importar elementos de nubes de puntos clasificados desde JSON

**Entradas:**

- Ruta del archivo JSON (de la exportaci\u00f3n de Python)

**Salidas:**

- Visualizaci\u00f3n de nube de puntos en Revit
- Vista previa de elementos

**Uso:**

1. Abrir en Dynamo
2. Establecer nodo de ruta de archivo
3. Hacer clic en Ejecutar

---

### 2. `create_revit_elements.dyn`

**Prop\u00f3sito:** Crear familias reales de Revit a partir de elementos clasificados

**Entradas:**

- Elementos clasificados (del script de importaci\u00f3n)
- Plantillas de familias

**Salidas:**

- Elementos de muros
- Elementos de pisos/techos
- Elementos de columnas
- Elementos de techos
- Componentes adaptativos de b\u00f3vedas

**Uso:**

1. Ejecutar `import_classified_elements.dyn` primero
2. Abrir este script
3. Seleccionar plantillas de familias
4. Hacer clic en Ejecutar

---

## Crear Scripts de Dynamo

Dado que Dynamo utiliza una interfaz de programaci\u00f3n visual con archivos `.dyn` que son gr\u00e1ficos de nodos basados en JSON, estos archivos deben crearse a trav\u00e9s de la interfaz de Dynamo en Revit.

### Pasos para Crear Scripts

1. Abrir Revit \u2192 Administrar \u2192 Dynamo
2. Crear el gr\u00e1fico de nodos manualmente
3. Guardar como archivo `.dyn` en este directorio

### Nodos Recomendados

**Para Script de Importaci\u00f3n:**

- `File Path` - Seleccionar archivo JSON
- `File.ReadText` - Leer contenido JSON
- `String.FromObject` - Analizar JSON
- Operaciones `List` - Extraer datos de elementos
- `Point.ByCoordinates` - Crear puntos
- `PolyCurve.ByPoints` - Crear geometr\u00eda

**Para Script de Crear Elementos:**

- `Categories` - Seleccionar categor\u00edas de Revit
- `FamilyInstance.ByPoint` - Colocar familias
- `Wall.ByCurveAndHeight` - Crear muros
- `Floor.ByOutlineTypeAndLevel` - Crear pisos
- `AdaptiveComponent.ByPoints` - Crear elementos adaptativos

---

## Estructura de Plantilla

### Formato de Entrada JSON

```json
{
  "muros": [
    {
      "puntos": [[x, y, z], ...],
      "centroide": [x, y, z],
      "dimensiones": [ancho, largo, alto]
    }
  ],
  "losas": [...],
  "columnas": [...],
  "techos": [...],
  "bovedas": [...]
}
```

---

## Soluci\u00f3n de Problemas

### El script no se ejecuta

- Verificar versi\u00f3n de Dynamo (recomendado 2.19+)
- Verificar que la ruta del archivo JSON sea correcta
- Asegurarse de que el proyecto de Revit est\u00e9 abierto

### Elementos no creados

- Verificar que las plantillas de familias est\u00e9n cargadas
- Verificar asignaciones de categor\u00edas
- Revisar advertencias en Dynamo

---

## Mejoras Futuras

- [ ] Mapeo de par\u00e1metros (materiales, dimensiones)
- [ ] Soporte multi-nivel
- [ ] Generaci\u00f3n de familias personalizadas
- [ ] Procesamiento por lotes de m\u00faltiples edificios
