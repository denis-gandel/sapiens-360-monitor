from fastapi import FastAPI, HTTPException

from src.models.student_data import StudentData
from src.models.complete_report import CompleteReport
from src.services.academic_monitoring import AcademicMonitoring

app = FastAPI(
    title="Microservicio de Monitoreo Académico",
    description="API para monitorear el rendimiento académico de estudiantes",
    version="1.0.0",
)


# Inicializar el servicio
monitoring_service = AcademicMonitoring()


@app.post(
    "/monitoring/academic-performance",
    response_model=CompleteReport,
    summary="Analizar rendimiento académico",
    description="Analiza el rendimiento académico de un estudiante y proporciona recomendaciones",
)
async def analyze_academic_performance(data: StudentData):
    """
    Endpoint principal para el monitoreo de rendimiento académico.

    Recibe los datos del estudiante y devuelve:
    - Análisis general de todas las materias
    - Análisis detallado por materia
    - Recomendaciones y recursos para materias con bajo rendimiento
    """
    try:
        result = monitoring_service.process_complete_analysis(data)
        return result
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error procesando análisis: {str(e)}"
        )


@app.get(
    "/monitoring/subject/{subject_name}",
    summary="Obtener recursos por materia",
    description="Obtiene recursos específicos para una materia",
)
async def obtain_resources_subject(subject_name: str):
    """Endpoint para obtener recursos específicos de una materia"""
    recursos = monitoring_service.obtain_resources_subject(subject_name)
    return {"materia": subject_name, "recursos": recursos}


@app.get("/health")
async def health_check():
    """Endpoint de salud del servicio"""
    return {"status": "healthy", "service": "Monitoreo Académico", "version": "2.0.0"}


@app.get(
    "/monitoring/model-info",
    summary="Información del modelo ML",
    description="Obtiene información sobre el modelo de Machine Learning actual"
)
async def get_model_info():
    """Endpoint para obtener información del modelo ML"""
    return {
        "model_type": "Random Forest",
        "version": "2.0.0",
        "features": [
            "Predicción de riesgo de pérdida del año",
            "Análisis de importancia de características",
            "Recomendaciones personalizadas basadas en ML",
            "Predicción de promedio final"
        ],
        "trained": monitoring_service.ml_predictor.is_trained,
        "feature_count": len(monitoring_service.ml_predictor.feature_names)
    }


@app.post(
    "/monitoring/predict-risk-only",
    summary="Predicción rápida de riesgo",
    description="Realiza solo la predicción ML de riesgo sin análisis completo"
)
async def predict_risk_only(data: StudentData):
    """Endpoint para predicción rápida de riesgo ML"""
    try:
        prediction = monitoring_service.ml_predictor.predict_risk(data.subjects)
        return {
            "student_data": {
                "grade": data.academic_grade.value,
                "level": data.specific_level,
                "subjects_count": len(data.subjects)
            },
            "ml_prediction": prediction
        }
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error en predicción ML: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=7000)
