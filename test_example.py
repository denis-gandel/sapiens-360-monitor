# test_example.py
import requests
import json

# URL base del microservicio
BASE_URL = "http://localhost:7000"

def test_monitoreo_academico():
    """Ejemplo de uso del endpoint principal con estructura JSON"""
    
    # Datos de ejemplo para un estudiante de secundaria
    estudiante_data = {
        "subjects": [
            {
                "name": "Matemáticas",
                "final_grade": 45,
                "teacher_feedback": "Necesita mejorar en álgebra y geometría. Falta participación en clase."
            },
            {
                "name": "Lengua y Literatura",
                "final_grade": 78,
                "teacher_feedback": "Buen desempeño en comprensión lectora, mejorar redacción."
            },
            {
                "name": "Historia",
                "final_grade": 65,
                "teacher_feedback": "Conoce los hechos pero falta análisis crítico."
            },
            {
                "name": "Ciencias Naturales",
                "final_grade": 88,
                "teacher_feedback": "Excelente comprensión de los conceptos, muy participativo."
            },
            {
                "name": "Educación Física",
                "final_grade": 92,
                "teacher_feedback": "Sobresaliente en todas las actividades."
            }
        ],
        "academic_grade": "secundaria",
        "specific_level": "Tercero de secundaria"
    }
    
    # Realizar la petición
    response = requests.post(
        f"{BASE_URL}/monitoring/academic-performance",
        json=estudiante_data,
        headers={"Content-Type": "application/json"}
    )
    
    if response.status_code == 200:
        resultado = response.json()
        print("=== ANÁLISIS DE RENDIMIENTO ACADÉMICO (JSON) ===\n")
        
        # Mostrar metadatos
        print("📋 METADATOS DEL ANÁLISIS:")
        metadata = resultado["metadata"]
        print(f"   Análisis ID: {metadata.get('analysis_id', 'N/A')}")
        print(f"   Grado académico: {metadata.get('academic_grade', 'N/A')}")
        print(f"   Nivel específico: {metadata.get('specific_level', 'N/A')}")
        print(f"   Fecha análisis: {metadata.get('analysis_date', 'N/A')}\n")
        
        # Mostrar reporte general estructurado
        general_report = resultado["general_report"]
        print("📊 REPORTE GENERAL:")
        print(f"   Promedio: {general_report['overall_average']}/100 (Mediana: {general_report['median']})")
        print(f"   Estado: {general_report['overall_status']} | Riesgo: {general_report['risk_level']} | Tendencia: {general_report['trend']}")
        print(f"   Aprobación: {general_report['pass_percentage']}% ({general_report['passed_subjects']}/{general_report['total_subjects']})")
        print(f"   Nota más alta: {general_report['highest_grade']} | Nota más baja: {general_report['lowest_grade']}")
        
        # Distribución de notas
        dist = general_report["grade_distribution"]
        print(f"   Distribución: Excelentes({dist['excellent']}) | Buenas({dist['good']}) | Regulares({dist['regular']}) | Deficientes({dist['deficiencies']})\n")
        
        # Mostrar análisis por materia (estructura JSON)
        print("📚 ANÁLISIS POR MATERIA (Estructura JSON):")
        for subject in resultado["subject_analysis"]:
            print(f"\n   📖 {subject['name']}:")
            print(f"      Nota: {subject['grade']}/100 ({subject['status']})")
            print(f"      Categoría: {subject['performance_category']} | Prioridad: {subject['improvement_priority']}/5")
            print(f"      Requiere atención: {'🚨 SÍ' if subject['requires_attention'] else '✅ No'}")
            
            # Estadísticas estructuradas
            stats = subject['statistics']
            print(f"      Dominio: {stats['domain_level']} ({stats['achievement_percentage']}%)")
            if stats['strong_points']:
                print(f"      Fortalezas: {', '.join(stats['strong_points'])}")
            if stats['areas_for_improvement']:
                print(f"      A mejorar: {', '.join(stats['areas_for_improvement'])}")
            
            # Feedback procesado
            feedback = subject['feedback_processed']
            print(f"      Sentiment feedback: {feedback.get('sentiment', 'N/A')}")
            if feedback.get('alerts'):
                print(f"      🚨 Alertas: {', '.join(feedback['alerts'])}")
            
            # Recursos recomendados
            if subject.get('resources'):
                print(f"      📚 Recursos: {len(subject['resources'])} disponibles")
        
        # Mostrar alertas del sistema
        if resultado["alerts"]:
            print(f"\n🚨 ALERTAS DEL SISTEMA:")
            for alert in resultado["alerts"]:
                print(f"   • {alert.get('type', 'N/A')} (Nivel: {alert.get('level', 'N/A')})")
                print(f"     {alert.get('description', 'N/A')}")
                if alert.get('affected_subjects'):
                    print(f"     Materias: {', '.join(alert['affected_subjects'])}")
                print(f"     Acción: {alert.get('required_action', 'N/A')}")
        
        # Mostrar acciones recomendadas estructuradas
        actions = resultado["recommended_actions"]
        print(f"\n🎯 ACCIONES RECOMENDADAS:")
        
        if actions["immediate"]:
            print("   📍 INMEDIATAS:")
            for action in actions["immediate"]:
                print(f"      • {action.get('action', 'N/A')} (Prioridad: {action.get('priority', 'N/A')})")
        
        if actions["short_term"]:
            print("   ⏱️ CORTO PLAZO:")
            for action in actions["short_term"]:
                print(f"      • {action.get('action', 'N/A')} ({action.get('estimated_time', 'N/A')})")
        
        if actions["medium_term"]:
            print("   📅 MEDIANO PLAZO:")
            for action in actions["medium_term"]:
                print(f"      • {action.get('action', 'N/A')} ({action.get('estimated_time', 'N/A')})")
        
        # Mostrar métricas de seguimiento
        tracking = resultado["tracking_metrics"]
        print(f"\n📈 MÉTRICAS DE SEGUIMIENTO:")
        print(f"   Índice de riesgo general: {tracking.get('overall_risk_index', 'N/A')}")
        print(f"   Materias atención prioritaria: {tracking.get('priority_subjects', 'N/A')}")
        print(f"   Tiempo estudio semanal recomendado: {tracking.get('recommended_study_hours', 'N/A')} horas")
        print(f"   Score motivacional: {tracking.get('motivational_score', 'N/A')}")
        print(f"   Materias que requieren tutor: {tracking.get('subjects_needing_tutor', 'N/A')}")
        
        # Mostrar JSON completo (opcional, para debugging)
        print(f"\n🔧 JSON COMPLETO (para integración):")
        print(json.dumps(resultado, indent=2, ensure_ascii=False))
            
    else:
        print(f"Error: {response.status_code} - {response.text}")

def test_recursos_materia():
    """Ejemplo para obtener recursos de una materia específica"""
    response = requests.get(f"{BASE_URL}/monitoring/subject/matemáticas")
    
    if response.status_code == 200:
        resultado = response.json()
        print("\n=== RECURSOS PARA MATEMÁTICAS ===")
        print(f"Materia: {resultado['materia']}")
        print("Recursos disponibles:")
        for recurso in resultado['recursos']:
            print(f"  • {recurso.get('titulo', 'N/A')} ({recurso.get('tipo', 'N/A')})")
    else:
        print(f"Error: {response.status_code}")

def test_health_check():
    """Verificar que el servicio esté funcionando"""
    response = requests.get(f"{BASE_URL}/health")
    if response.status_code == 200:
        print("✅ Servicio funcionando correctamente")
        print(f"Respuesta: {response.json()}")
    else:
        print("❌ El servicio no está respondiendo")

if __name__ == "__main__":
    print("🚀 Probando Microservicio de Monitoreo Académico\n")
    
    try:
        # Verificar que el servicio esté funcionando
        test_health_check()
        
        # Probar análisis completo
        test_monitoreo_academico()
        
        # Probar endpoint de recursos
        test_recursos_materia()
        
    except requests.exceptions.ConnectionError:
        print("❌ No se puede conectar al microservicio.")
        print("   Asegúrate de que esté ejecutándose en http://localhost:7000")
        print("   Ejecuta: python main.py")

# Ejemplo de datos adicionales para diferentes niveles educativos

EJEMPLO_PRIMARIA = {
    "subjects": [
        {
            "name": "Matemáticas",
            "final_grade": 72,
            "teacher_feedback": "Buen manejo de sumas y restas, mejorar en multiplicaciones."
        },
        {
            "name": "Lenguaje",
            "final_grade": 85,
            "teacher_feedback": "Excelente lectura, continuar practicando escritura."
        }
    ],
    "academic_grade": "primaria",
    "specific_level": "Cuarto de primaria"
}

EJEMPLO_UNIVERSIDAD = {
    "subjects": [
        {
            "name": "Cálculo I",
            "final_grade": 91,
            "teacher_feedback": "Domina los conceptos, excelente en exámenes."
        },
        {
            "name": "Programación",
            "final_grade": 43,
            "teacher_feedback": "Dificultades con lógica de programación, necesita más práctica."
        },
        {
            "name": "Física I",
            "final_grade": 67,
            "teacher_feedback": "Comprende teoría pero falla en aplicación práctica."
        }
    ],
    "academic_grade": "universidad",
    "specific_level": "Primer semestre - Ingeniería"
}
