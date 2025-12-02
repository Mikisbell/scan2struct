# Clasificador Patrimonio Gótico - Basílica María Auxiliadora
# Script validado: 02/12/2024
# Precisión inicial: 58% (100 elementos)
# Meta: 85-90% con refinamiento

import clr
clr.AddReference('RevitServices')
from RevitServices.Persistence import DocumentManager
clr.AddReference('RevitAPI')
from Autodesk.Revit.DB import *

doc = DocumentManager.Instance.CurrentDBDocument

# CONFIGURACIÓN PARA PATRIMONIO HISTÓRICO
CLASSIFICATION_RULES = {
    'COLUMN_CIRCULAR': {
        'description': 'Columnas circulares (Pier #5, #19)',
        'min_height': 2000,  # mm
        'aspect_ratio_max': 2,
        'circularity_tolerance': 200  # diff entre w y d
    },
    'PIER_COMPOUND': {
        'description': 'Pilares compuestos (#12)',
        'min_height': 2000,
        'section_size_range': (400, 2000),
        'aspect_ratio_min': 3
    },
    'PIER_SQUARE': {
        'description': 'Pilares cuadrados (#15)',
        'min_height': 2000,
        'section_square_tolerance': 300
    },
    'VAULT_BARREL': {
        'description': 'Bóvedas de cañón (#2)',
        'min_span': 5000,
        'volumetric': True
    },
    'ARCH_GOTHIC': {
        'description': 'Arcos apuntados (#20)',
        'pointed_shape': True,
        'min_height': 3000
    },
    'ARCH_SEMICIRCULAR': {
        'description': 'Arcos medio punto (#1, #7)',
        'curved': True,
        'aspect_ratio_range': (1.5, 3)
    },
    'BUTTRESS_FLYING': {
        'description': 'Arbotantes (#14)',
        'inclined': True,
        'angle_range': (30, 60),
        'slender': True
    },
    'DOME': {
        'description': 'Cúpulas (#4 mayor, #9 menores)',
        'spherical': True,
        'aspect_ratio_max': 2
    },
    'RIB_VAULT': {
        'description': 'Nervaduras de bóveda (#1)',
        'thin': True,
        'curved': True,
        'max_thickness': 500
    },
    'ORNAMENTAL': {
        'description': 'Elementos decorativos',
        'small_volume': True,
        'max_volume': 1e9  # mm³
    }
}

def classify_heritage_element(bbox):
    """
    Clasifica elemento basado en geometría
    Adaptado para arquitectura gótica histórica
    """
    # Dimensiones en mm
    w = (bbox.Max.X - bbox.Min.X) * 304.8
    d = (bbox.Max.Y - bbox.Min.Y) * 304.8
    h = (bbox.Max.Z - bbox.Min.Z) * 304.8
    
    dims = sorted([w, d, h])
    min_d, mid_d, max_d = dims
    
    # Ratios geométricos
    aspect_ratio = max_d / mid_d if mid_d > 10 else 0
    slenderness = max_d / min_d if min_d > 10 else 0
    volume = w * d * h
    
    # Clasificación
    if min_d < 200 and max_d > 3000 and aspect_ratio < 2:
        # Nervadura o arco
        if mid_d < 500:
            return 'RIB_VAULT'
        else:
            return 'ARCH_GOTHIC'
    
    elif slenderness > 5 and max_d > 2000:
        # Elemento vertical
        if 400 < mid_d < 2000:
            # Columna o pilar
            if abs(w - d) < 200:
                return 'COLUMN_CIRCULAR'
            else:
                return 'PIER_SQUARE'
        else:
            return 'PIER_COMPOUND'
    
    elif min_d < 300 and aspect_ratio > 3:
        # Delgado alargado - arbotante o arco
        return 'BUTTRESS_FLYING'
    
    elif min_d > 1000 and aspect_ratio < 2:
        # Volumétrico
        if max_d > 5000:
            return 'VAULT_BARREL'
        else:
            return 'DOME'
    
    else:
        if volume < 1e9:
            return 'ORNAMENTAL'
        else:
            return 'UNDEFINED'

# PROCESAMIENTO
collector = FilteredElementCollector(doc).OfCategory(BuiltInCategory.OST_GenericModel).WhereElementIsNotElementType()
elements = list(collector)

results = {cat: [] for cat in CLASSIFICATION_RULES.keys()}
results['UNDEFINED'] = []

# Analizar elementos
for elem in elements:  # TODOS los elementos (cambiar [:100] por completo)
    try:
        bbox = elem.get_BoundingBox(None)
        if bbox:
            category = classify_heritage_element(bbox)
            elem_id = elem.Id.Value if hasattr(elem.Id, 'Value') else str(elem.Id)
            results[category].append(elem_id)
        else:
            results['UNDEFINED'].append(elem.Id.Value if hasattr(elem.Id, 'Value') else str(elem.Id))
    except:
        results['UNDEFINED'].append(elem.Id.Value if hasattr(elem.Id, 'Value') else str(elem.Id))

# Reporte
total_classified = sum(len(ids) for cat, ids in results.items() if cat != 'UNDEFINED')
total_elements = len(elements)
precision = (total_classified / total_elements * 100) if total_elements > 0 else 0

report = f"""🏛️ CLASIFICACIÓN PATRIMONIO GÓTICO - BASÍLICA MARÍA AUXILIADORA
{'='*70}

Total elementos analizados: {total_elements}
Clasificados automáticamente: {total_classified} ({precision:.1f}%)
Sin clasificar: {len(results['UNDEFINED'])} ({100-precision:.1f}%)

DISTRIBUCIÓN POR CATEGORÍA:
"""

sorted_results = sorted(results.items(), key=lambda x: len(x[1]), reverse=True)
for category, ids in sorted_results:
    if len(ids) > 0:
        desc = CLASSIFICATION_RULES.get(category, {}).get('description', 'Sin descripción')
        report += f"\n{category}: {len(ids)}"
        report += f"\n  → {desc}"

OUT = report

# NOTA: Para exportar a CSV, agregar:
# import csv
# with open('basilica_classification.csv', 'w') as f:
#     writer = csv.writer(f)
#     writer.writerow(['ElementID', 'Category'])
#     for cat, ids in results.items():
#         for id in ids:
#             writer.writerow([id, cat])
