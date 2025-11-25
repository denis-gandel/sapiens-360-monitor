"""
Script de prueba para verificar la integración del modelo ML
"""
import sys
sys.path.insert(0, '/home/denisgandel/Desktop/Sapiens/Sapiens360/sapiens-monitor')

from src.models.subject import Subject
from src.models.student_data import StudentData
from src.models.academic_grade import AcademicGrade
from src.services.academic_monitoring import AcademicMonitoring
import json


def test_ml_integration():
    """Prueba la integración completa del sistema ML"""
    
    print("="*60)
    print("PRUEBA DE INTEGRACIÓN ML - SISTEMA DE MONITOREO ESTUDIANTIL")
    print("="*60)
    
    # Crear datos de prueba - Estudiante en riesgo
    print("\n📊 Caso 1: Estudiante en RIESGO ALTO")
    print("-" * 60)
    
    subjects_at_risk = [
        Subject(
            name="Matemáticas",
            final_grade=45.0,
            teacher_feedback="Necesita mejorar urgentemente. Dificultad con conceptos básicos."
        ),
        Subject(
            name="Física",
            final_grade=38.0,
            teacher_feedback="Situación preocupante. No asiste regularmente."
        ),
        Subject(
            name="Química",
            final_grade=52.0,
            teacher_feedback="Rendimiento regular, puede mejorar con práctica."
        ),
        Subject(
            name="Lengua",
            final_grade=48.0,
            teacher_feedback="Falta comprensión lectora. Necesita refuerzo."
        ),
        Subject(
            name="Historia",
            final_grade=55.0,
            teacher_feedback="Rendimiento aceptable pero irregular."
        ),
    ]
    
    student_at_risk = StudentData(
        subjects=subjects_at_risk,
        academic_grade=AcademicGrade.SECONDARY,
        specific_level="Tercero de secundaria"
    )
    
    # Procesar análisis
    monitoring = AcademicMonitoring()
    result = monitoring.process_complete_analysis(student_at_risk)
    
    # Mostrar resultados ML
    print(f"\n🤖 PREDICCIÓN ML:")
    print(f"  • Probabilidad de riesgo: {result.ml_prediction.risk_probability*100:.1f}%")
    print(f"  • Nivel de riesgo: {result.ml_prediction.risk_level.upper()}")
    print(f"  • Confianza del modelo: {result.ml_prediction.confidence_score*100:.1f}%")
    print(f"  • Promedio final estimado: {result.ml_prediction.predicted_final_average:.2f}")
    
    print(f"\n🔍 Factores de riesgo clave:")
    for i, factor in enumerate(result.ml_prediction.key_risk_factors, 1):
        print(f"  {i}. {factor}")
    
    print(f"\n💡 Recomendaciones ML ({len(result.ml_recommendations)}):")
    for i, rec in enumerate(result.ml_recommendations[:3], 1):
        print(f"\n  {i}. {rec.description}")
        print(f"     Prioridad: {rec.priority}/5 | Impacto: {rec.expected_impact}")
        print(f"     Mejora estimada: +{rec.estimated_improvement:.1f} puntos")
        print(f"     Plazo: {rec.timeframe_weeks} semanas")
    
    print(f"\n📈 Reporte General:")
    print(f"  • Promedio actual: {result.general_report.overall_average}")
    print(f"  • Estado: {result.general_report.overall_status}")
    print(f"  • Nivel de riesgo: {result.general_report.risk_level}")
    print(f"  • Materias reprobadas: {result.general_report.failed_subjects}/{result.general_report.total_subjects}")
    
    # Caso 2: Estudiante con buen rendimiento
    print("\n\n" + "="*60)
    print("📊 Caso 2: Estudiante con BUEN RENDIMIENTO")
    print("-" * 60)
    
    subjects_good = [
        Subject(
            name="Matemáticas",
            final_grade=88.0,
            teacher_feedback="Excelente dominio de conceptos. Muy participativo."
        ),
        Subject(
            name="Física",
            final_grade=85.0,
            teacher_feedback="Muy bien. Comprende los temas claramente."
        ),
        Subject(
            name="Química",
            final_grade=78.0,
            teacher_feedback="Buen rendimiento, puede profundizar más."
        ),
        Subject(
            name="Lengua",
            final_grade=92.0,
            teacher_feedback="Sobresaliente. Excelente comprensión lectora."
        ),
        Subject(
            name="Historia",
            final_grade=81.0,
            teacher_feedback="Muy bien. Participa activamente."
        ),
    ]
    
    student_good = StudentData(
        subjects=subjects_good,
        academic_grade=AcademicGrade.SECONDARY,
        specific_level="Tercero de secundaria"
    )
    
    result_good = monitoring.process_complete_analysis(student_good)
    
    print(f"\n🤖 PREDICCIÓN ML:")
    print(f"  • Probabilidad de riesgo: {result_good.ml_prediction.risk_probability*100:.1f}%")
    print(f"  • Nivel de riesgo: {result_good.ml_prediction.risk_level.upper()}")
    print(f"  • Confianza del modelo: {result_good.ml_prediction.confidence_score*100:.1f}%")
    print(f"  • Promedio final estimado: {result_good.ml_prediction.predicted_final_average:.2f}")
    
    print(f"\n💡 Recomendaciones ML ({len(result_good.ml_recommendations)}):")
    for i, rec in enumerate(result_good.ml_recommendations[:2], 1):
        print(f"\n  {i}. {rec.description}")
        print(f"     Tipo: {rec.recommendation_type}")
    
    print(f"\n📈 Reporte General:")
    print(f"  • Promedio actual: {result_good.general_report.overall_average}")
    print(f"  • Estado: {result_good.general_report.overall_status}")
    print(f"  • Nivel de riesgo: {result_good.general_report.risk_level}")
    
    print("\n\n" + "="*60)
    print("✅ VERIFICACIÓN DE FUNCIONALIDAD")
    print("="*60)
    
    checks = [
        ("Modelo ML entrenado", monitoring.ml_predictor.is_trained),
        ("Predicción de riesgo generada", result.ml_prediction is not None),
        ("Recomendaciones ML generadas", len(result.ml_recommendations) > 0),
        ("Factores de riesgo identificados", len(result.ml_prediction.key_risk_factors) > 0),
        ("Importancia de características calculada", len(result.ml_prediction.feature_importance) > 0),
        ("Riesgo alto detectado correctamente", result.ml_prediction.risk_level in ['alto', 'critico']),
        ("Riesgo bajo detectado correctamente", result_good.ml_prediction.risk_level in ['bajo', 'medio']),
    ]
    
    all_passed = True
    for check_name, passed in checks:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} - {check_name}")
        if not passed:
            all_passed = False
    
    print("\n" + "="*60)
    if all_passed:
        print("🎉 TODAS LAS PRUEBAS PASARON EXITOSAMENTE")
        print("El sistema ML está funcionando correctamente!")
    else:
        print("⚠️  ALGUNAS PRUEBAS FALLARON")
        print("Revisar la implementación del modelo ML")
    print("="*60)
    
    return all_passed


if __name__ == "__main__":
    try:
        success = test_ml_integration()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
