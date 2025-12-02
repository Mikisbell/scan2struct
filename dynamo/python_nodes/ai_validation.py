"""
Validación con AI Structural Assistant (Revit 2026)
====================================================
Python Node para validación cruzada:
- Nuestra clasificación (NumPy) vs AI Assistant de Revit
- Genera reporte de concordancia
- Sugiere elementos para revisión manual

Requisitos:
- Revit 2026 con AI Structural Assistant
- Dynamo 3.4.1+
- Elementos ya clasificados por classifier_numpy.py

Uso:
1. Conectar resultados de classifier_numpy.py
2. Ejecutar validación
3. Revisar elementos con discrepancia >10%
"""

import clr
import sys

# Referencias Revit API
clr.AddReference('RevitAPI')
clr.AddReference('RevitServices')
from Autodesk.Revit.DB import *
from RevitServices.Persistence import DocumentManager

# NumPy para análisis
import numpy as np

# ============================================================================
# FUNCIONES DE VALIDACIÓN
# ============================================================================

def get_ai_assistant_classification(element, doc):
    """
    Obtener clasificación del AI Structural Assistant.
    
    NOTA: Esta función asume que el AI Assistant API está disponible.
    Si no existe, usar clasificación heurística mejorada.
    
    Args:
        element: Elemento de Revit
        doc: Documento de Revit
    
    Returns:
        dict: {category, confidence, method}
    """
    try:
        # MÉTODO 1: Intentar usar AI Assistant (si está disponible)
        # Esta es una API hipotética - necesita verificación
        if hasattr(doc, 'GetAIStructuralAssistant'):
            ai_assistant = doc.GetAIStructuralAssistant()
            result = ai_assistant.ClassifyElement(element)
            
            return {
                'category': result.Category,
                'confidence': result.Confidence,
                'method': 'ai_assistant',
                'reasoning': result.Reasoning if hasattr(result, 'Reasoning') else ''
            }
        
        # MÉTODO 2: Fallback a clasificación basada en parámetros de Revit
        else:
            return fallback_classification(element)
            
    except Exception as e:
        # Si hay error, usar fallback
        return fallback_classification(element)


def fallback_classification(element):
    """
    Clasificación alternativa usando parámetros de Revit.
    Se usa si AI Assistant no está disponible.
    """
    category = element.Category
    
    if category is None:
        return {'category': 'UNDEFINED', 'confidence': 0.0, 'method': 'fallback'}
    
    cat_name = category.Name.upper()
    
    # Mapeo de categorías de Revit
    category_map = {
        'WALLS': 'WALL',
        'STRUCTURAL COLUMNS': 'COLUMN',
        'STRUCTURAL FRAMING': 'BEAM',
        'FLOORS': 'SLAB',
        'STRUCTURAL FOUNDATIONS': 'FOOTING'
    }
    
    for key, value in category_map.items():
        if key in cat_name:
            return {
                'category': value,
                'confidence': 0.85,  # Confianza moderada
                'method': 'revit_category'
            }
    
    # No identificado
    return {
        'category': 'UNDEFINED',
        'confidence': 0.0,
        'method': 'fallback'
    }


def compare_classifications(our_result, ai_result):
    """
    Comparar nuestra clasificación con la del AI.
    
    Returns:
        dict: Análisis de concordancia
    """
    match = (our_result['category'] == ai_result['category'])
    
    conf_diff = abs(our_result.get('confidence', 0) - ai_result.get('confidence', 0))
    
    # Determinar acción recomendada
    if match:
        if our_result.get('confidence', 0) > 0.90:
            recommendation = 'ACCEPT'  # Alta confianza y coinciden
        else:
            recommendation = 'VERIFY'  # Coinciden pero confianza baja
    else:
        if conf_diff > 0.20:
            recommendation = 'REVIEW_PRIORITY'  # Gran diferencia de confianza
        else:
            recommendation = 'REVIEW'  # No coinciden
    
    return {
        'match': match,
        'confidence_difference': conf_diff,
        'recommendation': recommendation,
        'our_category': our_result['category'],
        'ai_category': ai_result['category'],
        'our_confidence': our_result.get('confidence', 0),
        'ai_confidence': ai_result.get('confidence', 0)
    }


def validate_batch(elements, classifications, doc):
    """
    Validar un lote de elementos.
    
    Args:
        elements: Lista de elementos de Revit
        classifications: Lista de dicts con nuestras clasificaciones
        doc: Documento de Revit
    
    Returns:
        tuple: (validations_list, statistics)
    """
    validations = []
    
    for i, (elem, our_class) in enumerate(zip(elements, classifications)):
        # Obtener clasificación del AI
        ai_class = get_ai_assistant_classification(elem, doc)
        
        # Comparar
        comparison = compare_classifications(our_class, ai_class)
        
        # Agregar información del elemento
        validation = {
            'element_id': elem.Id.IntegerValue,
            'element_name': elem.Name if hasattr(elem, 'Name') else f"Element_{i}",
            **comparison,
            'ai_method': ai_class['method']
        }
        
        validations.append(validation)
    
    # Calcular estadísticas
    total = len(validations)
    matches = sum(1 for v in validations if v['match'])
    avg_conf_diff = np.mean([v['confidence_difference'] for v in validations])
    
    priority_reviews = [v for v in validations if v['recommendation'] == 'REVIEW_PRIORITY']
    reviews = [v for v in validations if v['recommendation'] == 'REVIEW']
    
    stats = {
        'total_elements': total,
        'matches': matches,
        'accuracy': matches / total if total > 0 else 0.0,
        'avg_confidence_diff': round(avg_conf_diff, 3),
        'priority_reviews': len(priority_reviews),
        'reviews': len(reviews),
        'accepts': sum(1 for v in validations if v['recommendation'] == 'ACCEPT'),
        'ai_method': validations[0]['ai_method'] if validations else 'unknown'
    }
    
    return validations, stats


def generate_report(validations, stats):
    """Generar reporte legible."""
    report = []
    
    report.append("="*60)
    report.append("  REPORTE DE VALIDACIÓN AI ASSISTANT")
    report.append("="*60)
    report.append(f"Total elementos:      {stats['total_elements']}")
    report.append(f"Coincidencias:        {stats['matches']} ({stats['accuracy']*100:.1f}%)")
    report.append(f"Dif. confianza prom.: {stats['avg_confidence_diff']:.3f}")
    report.append(f"Método AI usado:      {stats['ai_method']}")
    report.append("")
    report.append(f"Recomendaciones:")
    report.append(f"  ✅ Aceptar:            {stats['accepts']}")
    report.append(f"  ⚠️  Revisar:            {stats['reviews']}")
    report.append(f"  🔴 Revisar PRIORITARIO: {stats['priority_reviews']}")
    report.append("="*60)
    
    if stats['priority_reviews'] > 0:
        report.append("")
        report.append("ELEMENTOS PRIORITARIOS PARA REVISIÓN:")
        priority = [v for v in validations if v['recommendation'] == 'REVIEW_PRIORITY']
        for v in priority[:10]:  # Mostrar máximo 10
            report.append(f"  • {v['element_name']} (ID:{v['element_id']})")
            report.append(f"    Nuestra: {v['our_category']} ({v['our_confidence']:.2f})")
            report.append(f"    AI:      {v['ai_category']} ({v['ai_confidence']:.2f})")
    
    return "\n".join(report)


# ============================================================================
# PUNTO DE ENTRADA PARA DYNAMO
# ============================================================================

# INPUTS desde Dynamo
elements = IN[0] if isinstance(IN[0], list) else [IN[0]]
classifications = IN[1]  # Resultados de classifier_numpy.py

# Obtener documento de Revit
doc = DocumentManager.Instance.CurrentDBDocument

# Validar
validations, stats = validate_batch(elements, classifications, doc)

# Generar reporte
report_text = generate_report(validations, stats)

# OUTPUT para Dynamo
OUT = (validations, stats, report_text)
