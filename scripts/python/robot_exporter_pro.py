#!/usr/bin/env python3
"""
Exportador Profesional a Robot Structural Analysis
===================================================
Exporta modelo estructural completo a formato Robot (.RTD) con:
- Parámetros sísmicos E.030
- Casos de carga automáticos
- Combinaciones LRFD
- Datos de mecánica de suelos
- Propiedades de materiales y secciones

Uso:
    python robot_exporter_pro.py --input model.json --output basilica.rtd
    python robot_exporter_pro.py --input model.json --soil suelos.json --seismic e030.json
"""

import argparse
import json
import xml.etree.ElementTree as ET
from xml.dom import minidom
from pathlib import Path
from datetime import datetime
import numpy as np


class RobotExporterPro:
    """Exportador profesional a Robot Structural Analysis."""
    
    def __init__(self):
        self.root = None
        self.structure = None
        self.node_counter = 1
        self.element_counter = 1
        
    def create_rtd_structure(self, project_name="scan2struct Model"):
        """Crear estructura XML base para archivo .RTD."""
        self.root = ET.Element('ROBOT_STRUCTURE')
        self.root.set('version', '2026')
        self.root.set('units', 'metric')  # kg, cm
        
        # Metadata
        metadata = ET.SubElement(self.root, 'METADATA')
        ET.SubElement(metadata, 'PROJECT_NAME').text = project_name
        ET.SubElement(metadata, 'DATE').text = datetime.now().strftime('%Y-%m-%d')
        ET.SubElement(metadata, 'GENERATED_BY').text = 'scan2struct v1.0'
        
        # Secciones principales
        self.nodes_section = ET.SubElement(self.root, 'NODES')
        self.elements_section = ET.SubElement(self.root, 'ELEMENTS')
        self.materials_section = ET.SubElement(self.root, 'MATERIALS')
        self.sections_section = ET.SubElement(self.root, 'SECTIONS')
        self.supports_section = ET.SubElement(self.root, 'SUPPORTS')
        self.loads_section = ET.SubElement(self.root, 'LOADS')
        self.load_cases_section = ET.SubElement(self.root, 'LOAD_CASES')
        self.combinations_section = ET.SubElement(self.root, 'LOAD_COMBINATIONS')
        self.seismic_section = ET.SubElement(self.root, 'SEISMIC_PARAMETERS')
        
    def add_nodes(self, nodes):
        """Agregar nodos al modelo."""
        print(f"Agregando {len(nodes)} nodos...")
        
        for node in nodes:
            node_elem = ET.SubElement(self.nodes_section, 'NODE')
            node_elem.set('id', str(node.get('id', self.node_counter)))
            
            coords = node.get('coords', [0, 0, 0])
            ET.SubElement(node_elem, 'X').text = f"{coords[0]:.3f}"
            ET.SubElement(node_elem, 'Y').text = f"{coords[1]:.3f}"
            ET.SubElement(node_elem, 'Z').text = f"{coords[2]:.3f}"
            
            # Restricciones (apoyos)
            restraints = node.get('restraints', [0, 0, 0, 0, 0, 0])
            if any(restraints):
                rest_elem = ET.SubElement(node_elem, 'RESTRAINTS')
                rest_elem.set('UX', str(restraints[0]))
                rest_elem.set('UY', str(restraints[1]))
                rest_elem.set('UZ', str(restraints[2]))
                rest_elem.set('RX', str(restraints[3]))
                rest_elem.set('RY', str(restraints[4]))
                rest_elem.set('RZ', str(restraints[5]))
            
            self.node_counter += 1
        
        print(f"  ✓ {len(nodes)} nodos agregados")
    
    def add_elements(self, elements):
        """Agregar elementos estructurales."""
        print(f"Agregando {len(elements)} elementos...")
        
        for element in elements:
            elem_type = element.get('type', 'BAR').upper()
            
            if elem_type in ['WALL', 'SLAB']:
                self._add_panel_element(element)
            else:
                self._add_bar_element(element)
            
            self.element_counter += 1
        
        print(f"  ✓ {len(elements)} elementos agregados")
    
    def _add_bar_element(self, element):
        """Agregar elemento tipo barra (columna, viga)."""
        elem = ET.SubElement(self.elements_section, 'BAR')
        elem.set('id', str(element.get('id', self.element_counter)))
        
        # Nodos de inicio y fin
        ET.SubElement(elem, 'NODE_I').text = str(element.get('node_i', 1))
        ET.SubElement(elem, 'NODE_J').text = str(element.get('node_j', 2))
        
        # Tipo de elemento
        elem_type_map = {
            'COLUMN': '1',  # Columna
            'BEAM': '2',    # Viga
            'BRACE': '3'    # Arriostre
        }
        elem_type = element.get('type', 'BEAM').upper()
        ET.SubElement(elem, 'MEMBER_TYPE').text = elem_type_map.get(elem_type, '2')
        
        # Material y sección
        ET.SubElement(elem, 'MATERIAL').text = element.get('material', 'CONC210')
        ET.SubElement(elem, 'SECTION').text = self._get_section_name(element)
        
        # Orientación (gamma angle)
        ET.SubElement(elem, 'GAMMA').text = "0.0"
    
    def _add_panel_element(self, element):
        """Agregar elemento tipo panel (muro, losa)."""
        elem = ET.SubElement(self.elements_section, 'PANEL')
        elem.set('id', str(element.get('id', self.element_counter)))
        elem.set('type', 'SHELL')  # Shell element
        
        # Nodos del panel (4 puntos mínimo)
        # Simplificación: usar 2 nodos y expandir
        node_i = element.get('node_i', 1)
        node_j = element.get('node_j', 2)
        
        nodes_elem = ET.SubElement(elem, 'NODES')
        nodes_elem.text = f"{node_i} {node_j}"  # Robot expandirá automáticamente
        
        # Espesor
        section = element.get('section', {})
        thickness = section.get('thickness', 0.20)  # m
        ET.SubElement(elem, 'THICKNESS').text = f"{thickness*100:.1f}"  # cm
        
        # Material
        ET.SubElement(elem, 'MATERIAL').text = element.get('material', 'CONC210')
    
    def _get_section_name(self, element):
        """Generar nombre de sección basado en dimensiones."""
        section = element.get('section', {})
        
        if section.get('type') == 'rectangular':
            width = section.get('width', 0.40) * 100  # m -> cm
            height = section.get('height', 0.40) * 100
            return f"RECT{int(width)}x{int(height)}"
        else:
            return "DEFAULT_SECTION"
    
    def add_materials(self, materials_dict):
        """Agregar materiales al modelo."""
        print(f"Agregando {len(materials_dict)} materiales...")
        
        for mat_name, mat_props in materials_dict.items():
            mat_elem = ET.SubElement(self.materials_section, 'MATERIAL')
            mat_elem.set('name', mat_name.upper())
            
            # Propiedades mecánicas
            E = mat_props.get('E', 217370)  # kg/cm²
            nu = mat_props.get('poisson', 0.2)
            rho = mat_props.get('density', 2400)  # kg/m³
            
            ET.SubElement(mat_elem, 'E').text = f"{E:.0f}"
            ET.SubElement(mat_elem, 'POISSON').text = f"{nu:.3f}"
            ET.SubElement(mat_elem, 'RO').text = f"{rho/1000:.2f}"  # ton/m³
            
            # Resistencias si existen
            if 'fc' in mat_props:
                ET.SubElement(mat_elem, 'FC').text = f"{mat_props['fc']:.0f}"
            if 'fy' in mat_props:
                ET.SubElement(mat_elem, 'FY').text = f"{mat_props['fy']:.0f}"
        
        print(f"  ✓ {len(materials_dict)} materiales agregados")
    
    def add_load_cases(self, seismic_params=None):
        """Crear casos de carga estándar."""
        print("Creando casos de carga...")
        
        # Caso 1: Carga muerta (Dead)
        dead = ET.SubElement(self.load_cases_section, 'CASE')
        dead.set('id', '1')
        dead.set('name', 'DEAD')
        dead.set('type', 'DEAD_LOAD')
        ET.SubElement(dead, 'SELF_WEIGHT').text = '1.0'  # Factor 1.0
        
        # Caso 2: Carga viva (Live)
        live = ET.SubElement(self.load_cases_section, 'CASE')
        live.set('id', '2')
        live.set('name', 'LIVE')
        live.set('type', 'LIVE_LOAD')
        ET.SubElement(live, 'MAGNITUDE').text = '250.0'  # kg/m²
        
        # Caso 3-4: Sismo X e Y
        if seismic_params:
            # Sismo X
            sx = ET.SubElement(self.load_cases_section, 'CASE')
            sx.set('id', '3')
            sx.set('name', 'SEISMIC_X')
            sx.set('type', 'SEISMIC')
            ET.SubElement(sx, 'DIRECTION').text = 'X'
            ET.SubElement(sx, 'CODE').text = 'E.030'
            
            # Sismo Y
            sy = ET.SubElement(self.load_cases_section, 'CASE')
            sy.set('id', '4')
            sy.set('name', 'SEISMIC_Y')
            sy.set('type', 'SEISMIC')
            ET.SubElement(sy, 'DIRECTION').text = 'Y'
            ET.SubElement(sy, 'CODE').text = 'E.030'
        
        print("  ✓ 4 casos de carga creados")
    
    def add_load_combinations(self):
        """Crear combinaciones de carga LRFD."""
        print("Creando combinaciones LRFD...")
        
        combinations = [
            ("COMB1", "1.4D", [(1, 1.4)]),
            ("COMB2", "1.2D+1.6L", [(1, 1.2), (2, 1.6)]),
            ("COMB3", "1.25D+1.25L+Sx", [(1, 1.25), (2, 1.25), (3, 1.0)]),
            ("COMB4", "1.25D+1.25L+Sy", [(1, 1.25), (2, 1.25), (4, 1.0)]),
            ("COMB5", "1.25D+1.25L-Sx", [(1, 1.25), (2, 1.25), (3, -1.0)]),
            ("COMB6", "1.25D+1.25L-Sy", [(1, 1.25), (2, 1.25), (4, -1.0)]),
            ("COMB7", "0.9D+Sx", [(1, 0.9), (3, 1.0)]),
            ("COMB8", "0.9D+Sy", [(1, 0.9), (4, 1.0)]),
            ("COMB9", "0.9D-Sx", [(1, 0.9), (3, -1.0)]),
            ("COMB10", "0.9D-Sy", [(1, 0.9), (4, -1.0)]),
        ]
        
        for i, (name, desc, factors) in enumerate(combinations, 1):
            comb = ET.SubElement(self.combinations_section, 'COMBINATION')
            comb.set('id', str(i))
            comb.set('name', desc)
            comb.set('type', 'LRFD')
            
            for case_id, factor in factors:
                case_elem = ET.SubElement(comb, 'CASE')
                case_elem.set('id', str(case_id))
                case_elem.set('factor', f"{factor:.2f}")
        
        print(f"  ✓ {len(combinations)} combinaciones LRFD creadas")
    
    def add_seismic_parameters(self, seismic_params, soil_data=None):
        """Agregar parámetros sísmicos E.030."""
        print("Agregando parámetros sísmicos E.030...")
        
        # Zona sísmica
        ET.SubElement(self.seismic_section, 'CODE').text = 'E.030_PERU'
        ET.SubElement(self.seismic_section, 'ZONE').text = str(seismic_params.get('zona_sismica', 3))
        ET.SubElement(self.seismic_section, 'Z').text = f"{seismic_params.get('Z', 0.45):.2f}"
        
        # Factor de uso
        ET.SubElement(self.seismic_section, 'U').text = f"{seismic_params.get('U', 1.5):.2f}"
        
        # Parámetros de suelo
        if soil_data:
            soil_params = self._get_soil_seismic_params(soil_data)
            ET.SubElement(self.seismic_section, 'S').text = f"{soil_params['S']:.2f}"
            ET.SubElement(self.seismic_section, 'Tp').text = f"{soil_params['Tp']:.2f}"
            ET.SubElement(self.seismic_section, 'TL').text = f"{soil_params['TL']:.2f}"
        else:
            ET.SubElement(self.seismic_section, 'S').text = f"{seismic_params.get('S', 1.05):.2f}"
            ET.SubElement(self.seismic_section, 'Tp').text = f"{seismic_params.get('Tp', 0.6):.2f}"
            ET.SubElement(self.seismic_section, 'TL').text = f"{seismic_params.get('TL', 2.0):.2f}"
        
        # Factor de reducción
        ET.SubElement(self.seismic_section, 'R').text = f"{seismic_params.get('R', 3.0):.2f}"
        
        # Espectro de diseño (puntos del espectro)
        spectrum_elem = ET.SubElement(self.seismic_section, 'SPECTRUM')
        spectrum_points = self._calculate_spectrum(seismic_params, soil_data)
        
        for T, Sa in spectrum_points:
            point = ET.SubElement(spectrum_elem, 'POINT')
            ET.SubElement(point, 'T').text = f"{T:.3f}"
            ET.SubElement(point, 'Sa').text = f"{Sa:.4f}"
        
        print("  ✓ Parámetros sísmicos E.030 agregados")
    
    def _get_soil_seismic_params(self, soil_data):
        """Obtener parámetros sísmicos según tipo de suelo."""
        perfil = soil_data.get('tipo_suelo_sismico', {}).get('perfil', 'S2')
        
        params_map = {
            'S0': {'S': 0.80, 'Tp': 0.3, 'TL': 3.0},
            'S1': {'S': 1.00, 'Tp': 0.4, 'TL': 2.5},
            'S2': {'S': 1.05, 'Tp': 0.6, 'TL': 2.0},
            'S3': {'S': 1.10, 'Tp': 0.9, 'TL': 1.6},
        }
        
        for key, params in params_map.items():
            if key in perfil:
                return params
        
        return params_map['S2']  # Default
    
    def _calculate_spectrum(self, seismic_params, soil_data):
        """Calcular espectro de diseño E.030."""
        Z = seismic_params.get('Z', 0.45)
        U = seismic_params.get('U', 1.5)
        R = seismic_params.get('R', 3.0)
        
        if soil_data:
            soil_params = self._get_soil_seismic_params(soil_data)
            S = soil_params['S']
            Tp = soil_params['Tp']
            TL = soil_params['TL']
        else:
            S = seismic_params.get('S', 1.05)
            Tp = seismic_params.get('Tp', 0.6)
            TL = seismic_params.get('TL', 2.0)
        
        # Generar puntos del espectro
        periods = np.concatenate([
            np.linspace(0.0, Tp, 10),
            np.linspace(Tp, TL, 10),
            np.linspace(TL, 4.0, 10)
        ])
        
        spectrum = []
        for T in periods:
            if T < Tp:
                C = 2.5 * (Tp / max(T, 0.01))
            elif T <= TL:
                C = 2.5
            else:
                C = 2.5 * (TL / T)
            
            C = max(C, 2.5 / R)  # C mínimo
            Sa = (Z * U * C * S) / R
            spectrum.append((T, Sa))
        
        return spectrum
    
    def export_to_file(self, filepath):
        """Exportar modelo a archivo .RTD."""
        # Convertir a string XML con formato
        xml_string = ET.tostring(self.root, encoding='unicode')
        dom = minidom.parseString(xml_string)
        pretty_xml = dom.toprettyxml(indent='  ')
        
        # Guardar archivo
        output_path = Path(filepath)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(pretty_xml)
        
        print(f"\n✅ Modelo exportado exitosamente:")
        print(f"   {output_path}")
        print(f"   Tamaño: {output_path.stat().st_size / 1024:.1f} KB")


def main():
    parser = argparse.ArgumentParser(
        description='Exportar modelo estructural a Robot Structural Analysis'
    )
    parser.add_argument('--input', required=True,
                        help='Archivo JSON con modelo estructural')
    parser.add_argument('--output', default='exports/model.rtd',
                        help='Archivo de salida .RTD')
    parser.add_argument('--soil', default=None,
                        help='Archivo JSON con datos de mecánica de suelos')
    parser.add_argument('--seismic', default='config/seismic_parameters_e030.json',
                        help='Archivo JSON con parámetros sísmicos')
    
    args = parser.parse_args()
    
    print("="*70)
    print("  EXPORTADOR PROFESIONAL A ROBOT - scan2struct")
    print("="*70)
    
    # Cargar modelo estructural
    print(f"\nCargando modelo desde {args.input}...")
    with open(args.input, 'r', encoding='utf-8') as f:
        model = json.load(f)
    
    # Cargar parámetros sísmicos
    print(f"Cargando parámetros sísmicos desde {args.seismic}...")
    with open(args.seismic, 'r', encoding='utf-8') as f:
        seismic_params = json.load(f)
    
    # Cargar mecánica de suelos (opcional)
    soil_data = None
    if args.soil:
        print(f"Cargando datos de suelos desde {args.soil}...")
        with open(args.soil, 'r', encoding='utf-8') as f:
            soil_data = json.load(f)
    
    # Crear exportador
    exporter = RobotExporterPro()
    
    # Construir modelo RTD
    project_name = model.get('project', 'scan2struct Model')
    exporter.create_rtd_structure(project_name)
    
    # Agregar componentes
    if 'nodes' in model:
        exporter.add_nodes(model['nodes'])
    
    if 'elements' in model:
        exporter.add_elements(model['elements'])
    
    if 'materials' in model:
        exporter.add_materials(model['materials'])
    
    # Casos de carga y combinaciones
    exporter.add_load_cases(seismic_params)
    exporter.add_load_combinations()
    
    # Parámetros sísmicos
    exporter.add_seismic_parameters(seismic_params, soil_data)
    
    # Exportar a archivo
    exporter.export_to_file(args.output)
    
    print("\n" + "="*70)
    print("  SIGUIENTE PASO:")
    print("  1. Abrir Robot Structural Analysis")
    print("  2. File → Open → Seleccionar el archivo .RTD generado")
    print("  3. Verificar modelo y ejecutar análisis sísmico")
    print("="*70)


if __name__ == '__main__':
    main()
