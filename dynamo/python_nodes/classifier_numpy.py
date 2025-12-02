"""
Clasificador Vectorizado NumPy para Dynamo
===========================================
Python Node para Dynamo 3.4.1+ con PythonNet3

Características:
- Clasificación vectorizada ultra-rápida con NumPy
- Compatible con PythonNet3 en Dynamo 2026
- Sin dependencias de archivos externos
- Output directo a Dynamo nodes

Uso en Dynamo:
1. Crear Python Script node
2. Copiar este código
3. Input: Lista de geometrías de Dynamo
4. Output: DataFrame con clasificaciones

Requisitos:
- Dynamo 3.4.1+
- Revit 2026
- PythonNet3 (incluido)
"""

import clr
import sys

# Referencias necesarias para Dynamo
clr.AddReference('ProtoGeometry')
from Autodesk.DesignScript.Geometry import *

# NumPy y Pandas (disponibles con PythonNet3)
import numpy as np
import pandas as pd

# ============================================================================
# FUNCIONES AUXILIARES
# ============================================================================

def extract_geometry_features(geometry):
    """
    Extraer características geométricas de objetos Dynamo.
    
    Args:
        geometry: Objeto de geometría de Dynamo (Solid, Surface, etc.)
    
    Returns:
        dict: Características extraídas
    """
    try:
        # Obtener BoundingBox
        bbox = geometry.BoundingBox
        
        # Dimensiones
        dims = [
            bbox.MaxPoint.X - bbox.MinPoint.X,
            bbox.MaxPoint.Y - bbox.MinPoint.Y,
            bbox.MaxPoint.Z - bbox.MinPoint.Z
        ]
        
        # Centroide
        centroid = geometry.Centroid if hasattr(geometry, 'Centroid') else bbox.MinPoint
        
        # Volumen (si existe)
        volume = geometry.Volume if hasattr(geometry, 'Volume') else 0.0
        
        # Área de superficie
        area = geometry.Area if hasattr(geometry, 'Area') else 0.0
        
        return {
            'dims': dims,
            'centroid': [centroid.X, centroid.Y, centroid.Z],
            'volume': volume,
            'area': area,
            'bbox_min': [bbox.MinPoint.X, bbox.MinPoint.Y, bbox.MinPoint.Z],
            'bbox_max': [bbox.MaxPoint.X, bbox.MaxPoint.Y, bbox.MaxPoint.Z]
        }
    except Exception as e:
        # Objeto sin geometría válida
        return None


def classify_element_vectorized(features):
    """
    Clasificar elemento usando vectorización NumPy.
    
    Args:
        features: Dict con características del elemento
    
    Returns:
        tuple: (category, confidence)
    """
    dims = np.array(features['dims'])
    sorted_dims = np.sort(dims)
    min_d, mid_d, max_d = sorted_dims
    
    centroid = np.array(features['centroid'])
    elevation = centroid[2]
    
    # Evitar división por cero
    mid_d = max(mid_d, 0.01)
    min_d = max(min_d, 0.01)
    
    # Determinar orientación
    is_vertical = (max_d > 1.5 * mid_d) and (dims[2] == max_d)
    
    # Clasificación
    if is_vertical:
        # MURO: vertical, delgado, extenso
        if min_d < 0.60 and mid_d > 2.0 and max_d > 2.0:
            aspect_ratio = mid_d / min_d
            if aspect_ratio > 3.5:
                return ('WALL', 0.95)
        
        # COLUMNA: vertical, sección compacta
        if max(min_d, mid_d) < 1.0 and max_d > 2.0:
            aspect_ratio = mid_d / min_d
            if 0.5 <= aspect_ratio <= 2.5:
                return ('COLUMN', 0.96)
    
    else:  # Horizontal
        # VIGA: horizontal, elevada, rectangular
        if elevation > 1.8 and min_d < 0.80 and max(mid_d, max_d) > 1.5:
            return ('BEAM', 0.93)
        
        # LOSA: horizontal, delgada, extensa
        area_estimate = mid_d * max_d
        if min_d < 0.40 and area_estimate > 4.0 and elevation > 0.5:
            return ('SLAB', 0.94)
        
        # ZAPATA: horizontal, baja, robusta
        if elevation < 0.5 and min_d > 0.30:
            return ('FOOTING', 0.92)
    
    # No clasificado
    return ('UNDEFINED', 0.0)


# ============================================================================
# FUNCIÓN PRINCIPAL
# ============================================================================

def classify_geometries(geometries):
    """
    Clasificar múltiples geometrías de forma vectorizada.
    
    Args:
        geometries: Lista de objetos de geometría de Dynamo
    
    Returns:
        pd.DataFrame: DataFrame con resultados
    """
    # Extraer características de todas las geometrías
    features_list = []
    valid_indices = []
    
    for i, geom in enumerate(geometries):
        features = extract_geometry_features(geom)
        if features is not None:
            features_list.append(features)
            valid_indices.append(i)
    
    if not features_list:
        # No hay geometrías válidas
        return pd.DataFrame()
    
    # Crear DataFrame
    df = pd.DataFrame(features_list)
    
    # Clasificar cada elemento
    classifications = []
    confidences = []
    
    for idx, row in df.iterrows():
        category, confidence = classify_element_vectorized(row.to_dict())
        classifications.append(category)
        confidences.append(confidence)
    
    # Agregar resultados al DataFrame
    df['category'] = classifications
    df['confidence'] = confidences
    df['element_index'] = valid_indices
    df['method'] = 'numpy_vectorized'
    
    # Calcular métricas adicionales
    df['dims_sorted'] = df['dims'].apply(lambda x: sorted(x))
    df['aspect_ratio'] = df['dims_sorted'].apply(
        lambda x: x[1] / max(x[0], 0.01)
    )
    
    return df


def generate_summary(df):
    """Generar resumen de clasificación."""
    if df.empty:
        return {
            'total': 0,
            'by_category': {},
            'avg_confidence': 0.0,
            'undefined_count': 0
        }
    
    summary = {
        'total': len(df),
        'by_category': df['category'].value_counts().to_dict(),
        'avg_confidence': df['confidence'].mean(),
        'undefined_count': (df['category'] == 'UNDEFINED').sum()
    }
    
    return summary


# ============================================================================
# PUNTO DE ENTRADA PARA DYNAMO
# ============================================================================

# INPUT desde Dynamo
geometries = IN[0] if isinstance(IN[0], list) else [IN[0]]

# Clasificar
results_df = classify_geometries(geometries)

# Generar resumen
summary = generate_summary(results_df)

# OUTPUT para Dynamo
# Convertir DataFrame a lista de diccionarios para Dynamo
if not results_df.empty:
    results_list = results_df.to_dict('records')
else:
    results_list = []

# OUT es una tupla: (lista de resultados, resumen)
OUT = (results_list, summary)
