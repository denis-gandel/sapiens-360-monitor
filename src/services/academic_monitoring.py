from typing import List, Dict, Union
import statistics
from datetime import datetime

from src.models.subject import Subject
from src.models.student_data import StudentData
from src.models.subject_statistics import SubjectStatistics
from src.models.analysis_subject import AnalysisSubject
from src.models.distribution_notes import DistributionNotes
from src.models.general_report import GeneralReport
from src.models.recommended_actions import RecommendedActions
from src.models.complete_report import CompleteReport
from src.services.ml_predictor import MLPredictor


class AcademicMonitoring:

    def __init__(self):
        self.ml_predictor = MLPredictor()
        
        self.resources_by_subject = {
            # Matemáticas
            "matematicas": {
                "libros": [
                    {
                        "titulo": "Álgebra de Baldor",
                        "type": "libro",
                        "level": "secundaria",
                    },
                    {
                        "titulo": "Cálculo de Stewart",
                        "type": "libro",
                        "level": "universidad",
                    },
                    {
                        "titulo": "Aritmética de Repetto",
                        "type": "libro",
                        "level": "primaria",
                    },
                ],
                "videos": [
                    {
                        "titulo": "Canal Khan Academy - Matemáticas",
                        "type": "video",
                        "url": "khanacademy.org",
                    },
                    {
                        "titulo": "Profesor Particular",
                        "type": "video",
                        "url": "youtube.com/c/ProfesorParticular",
                    },
                ],
                "plataformas": [
                    {
                        "titulo": "Photomath",
                        "type": "app",
                        "description": "Resolver problemas matemáticos paso a paso",
                    }
                ],
            },
            # Lengua y Literatura
            "lengua": {
                "libros": [
                    {
                        "titulo": "Gramática Española - RAE",
                        "type": "libro",
                        "level": "general",
                    },
                    {
                        "titulo": "Literatura Boliviana - Carlos Medinaceli",
                        "type": "libro",
                        "level": "secundaria",
                    },
                ],
                "videos": [
                    {
                        "titulo": "Lengua y Literatura - Educatina",
                        "type": "video",
                        "url": "educatina.com",
                    }
                ],
            },
            # Ciencias
            "ciencias": {
                "libros": [
                    {
                        "titulo": "Física General - Sears",
                        "type": "libro",
                        "level": "universidad",
                    },
                    {
                        "titulo": "Química General - Petrucci",
                        "type": "libro",
                        "level": "secundaria",
                    },
                ],
                "videos": [
                    {
                        "titulo": "CienciaNet",
                        "type": "video",
                        "url": "youtube.com/ciencianet",
                    }
                ],
            },
            # Historia
            "historia": {
                "libros": [
                    {
                        "titulo": "Historia de Bolivia - Mesa, Gisbert y Mesa",
                        "type": "libro",
                        "level": "general",
                    }
                ]
            },
        }

    def classify_performance(self, nota: float) -> str:
        """Clasifica el rendimiento según el sistema boliviano"""
        if nota >= 85:
            return "Excelente"
        elif nota >= 70:
            return "Bueno"
        elif nota >= 51:
            return "Regular"
        else:
            return "Deficiente"

    def obtain_resources_subject(self, subject_name: str) -> List[Dict[str, str]]:
        name_lower = subject_name.lower()
        resources = []

        for key, value in self.resources_by_subject.items():
            if key in name_lower or any(
                palabra in name_lower for palabra in key.split()
            ):
                if "libros" in value:
                    resources.extend(value["libros"])
                if "videos" in value:
                    resources.extend(value["videos"])
                if "plataformas" in value:
                    resources.extend(value["plataformas"])
                break

        if not resources:
            resources = [
                {
                    "title": "Khan Academy",
                    "type": "plataforma",
                    "description": "Recursos educativos gratuitos",
                },
                {
                    "title": "Biblioteca Virtual Miguel de Cervantes",
                    "type": "biblioteca",
                    "description": "Recursos académicos digitales",
                },
            ]

        return resources

    def process_teacher_feedback(
        self, feedback: str
    ) -> Dict[str, Union[str, List[str]]]:
        feedback_lower = feedback.lower()

        positive_aspects = []
        if any(
            word in feedback_lower
            for word in ["excelente", "muy bien", "sobresaliente", "domina"]
        ):
            positive_aspects.append("rendimiento_destacado")
        if any(
            word in feedback_lower
            for word in ["participativo", "participa", "colaborativo"]
        ):
            positive_aspects.append("participacion_activa")
        if any(
            word in feedback_lower
            for word in ["comprende", "entiende", "conceptos claros"]
        ):
            positive_aspects.append("comprension_conceptual")

        areas_improvement = []
        if any(
            word in feedback_lower
            for word in ["mejorar", "falta", "necesita", "dificultad"]
        ):
            areas_improvement.append("requiere_refuerzo")
        if any(
            word in feedback_lower
            for word in ["no participa", "silencioso", "poco activo"]
        ):
            areas_improvement.append("aumentar_participacion")
        if any(
            word in feedback_lower for word in ["ejercicios", "práctica", "aplicación"]
        ):
            areas_improvement.append("necesita_practica")

        alerts = []
        if any(
            word in feedback_lower
            for word in ["grave", "serio", "preocupante", "crítico"]
        ):
            alerts.append("situacion_critica")
        if any(word in feedback_lower for word in ["no asiste", "faltas", "ausente"]):
            alerts.append("problema_asistencia")

        return {
            "sentiment": (
                "positivo"
                if len(positive_aspects) > len(areas_improvement)
                else (
                    "neutro"
                    if len(positive_aspects) == len(areas_improvement)
                    else "negativo"
                )
            ),
            "positive_aspects": positive_aspects,
            "areas_improvement": areas_improvement,
            "alerts": alerts,
            "original_text": feedback,
        }

    def calculate_improvement_priority(self, grade: float, feedback_data: Dict) -> int:
        priority = 1

        if grade < 30:
            priority = 5
        elif grade < 51:
            priority = 4
        elif grade < 70:
            priority = 3
        elif grade < 85:
            priority = 2

        if "situacion_critica" in feedback_data.get("alertas", []):
            priority = min(5, priority + 1)
        if "problema_asistencia" in feedback_data.get("alertas", []):
            priority = min(5, priority + 1)

        return priority

    def generate_structured_recommendations(
        self, subject: Subject, grade: str, level: str, priority: int
    ) -> List[Dict[str, Union[str, int]]]:
        recommendations = []
        grade = subject.final_grade

        if grade < 51:  # Deficiente
            recommendations.extend(
                [
                    {
                        "action": "reforzar_conceptos_fundamentales",
                        "description": f"Reforzar conceptos básicos de {subject.name}",
                        "type": "estudio",
                        "weekly_time_hours": 5,
                        "duration_weeks": 4,
                        "priority": 5,
                    },
                    {
                        "action": "buscar_tutoria",
                        "description": "Obtener apoyo de tutor especializado",
                        "type": "external_support",
                        "weekly_time_hours": 2,
                        "duration_weeks": 8,
                        "priority": 4,
                    },
                ]
            )
        elif grade < 70:  # Regular
            recommendations.extend(
                [
                    {
                        "action": "practica_adicional",
                        "description": f"Realizar ejercicios adicionales de {subject.name}",
                        "type": "practica",
                        "weekly_time_hours": 3,
                        "duration_weeks": 6,
                        "priority": 3,
                    }
                ]
            )
        elif grade < 85:  # Bueno
            recommendations.extend(
                [
                    {
                        "action": "ejercicios_avanzados",
                        "description": f"Resolver problemas más complejos en {subject.name}",
                        "type": "desafio",
                        "weekly_time_hours": 2,
                        "duration_weeks": 4,
                        "priority": 2,
                    }
                ]
            )
        else:  # Excelente
            recommendations.extend(
                [
                    {
                        "action": "mentoria_companeros",
                        "description": f"Ayudar a compañeros en {subject.name}",
                        "type": "liderazgo",
                        "weekly_time_hours": 1,
                        "duration_weeks": 12,
                        "priority": 1,
                    }
                ]
            )

        return recommendations

    def analyze_subject(
        self, subject: Subject, grade: str, level: str
    ) -> AnalysisSubject:
        """Analiza una materia individual con estructura JSON"""
        status = self.classify_performance(subject.final_grade)
        feedback_processed = self.process_teacher_feedback(subject.teacher_feedback)
        priority = self.calculate_improvement_priority(
            subject.final_grade, feedback_processed
        )

        strong_points = []
        improvement_areas = []

        if subject.final_grade >= 85:
            strong_points.extend(["dominio_conceptual", "aplicacion_practica"])
        elif subject.final_grade >= 70:
            strong_points.append("comprension_basica")
            improvement_areas.append("profundizacion_temas")
        else:
            improvement_areas.extend(["conceptos_fundamentales", "practica_ejercicios"])

        strong_points.extend(feedback_processed.get("aspectos_positivos", []))
        improvement_areas.extend(feedback_processed.get("areas_mejora", []))

        statistics = SubjectStatistics(
            achievement_percentage=subject.final_grade,
            domain_level=status.lower(),
            strong_points=list(set(strong_points)),
            areas_for_improvement=list(set(improvement_areas)),
        )

        recommendations = self.generate_structured_recommendations(
            subject, grade, level, priority
        )
        recursos = self.obtain_resources_subject(subject.name)

        return AnalysisSubject(
            name=subject.name,
            grade=subject.final_grade,
            status=status,
            performance_category=(
                "critico"
                if subject.final_grade < 30
                else (
                    "bajo"
                    if subject.final_grade < 51
                    else "medio" if subject.final_grade < 85 else "alto"
                )
            ),
            statistics=statistics,
            feedback_processed=feedback_processed,
            recommendations=recommendations,
            resources=recursos,
            requires_attention=subject.final_grade < 51
            or "situacion_critica" in feedback_processed.get("alertas", []),
            improvement_priority=priority,
        )

    def generate_general_report(self, subjects: List[Subject]) -> GeneralReport:
        grades = [s.final_grade for s in subjects]
        average = statistics.mean(grades)
        median_grade = statistics.median(grades)

        excellent_subjects = sum(1 for grade in grades if grade >= 85)
        good_subjects = sum(1 for grade in grades if 70 <= grade < 85)
        regular_subjects = sum(1 for grade in grades if 51 <= grade < 70)
        deficient_subjects = sum(1 for grade in grades if grade < 51)

        passed_subjects = sum(1 for grade in grades if grade >= 51)
        failed_subjects = len(grades) - passed_subjects

        if average >= 85:
            overall_status = "Excellent"
            risk_level = "low"
        elif average >= 70:
            overall_status = "Good"
            risk_level = "low"
        elif average >= 51:
            overall_status = "Regular"
            risk_level = "medium"
        else:
            overall_status = "Deficient"
            risk_level = "high"

        trend = "stable"
        if deficient_subjects > excellent_subjects:
            trend = "needs_attention"
        elif excellent_subjects > deficient_subjects:
            trend = "positive"

        distribution = DistributionNotes(
            excellent=excellent_subjects,
            good=good_subjects,
            regular=regular_subjects,
            deficiencies=deficient_subjects,
        )

        return GeneralReport(
            overall_average=round(average, 2),
            median=round(median_grade, 2),
            highest_grade=max(grades),
            lowest_grade=min(grades),
            total_subjects=len(subjects),
            passed_subjects=passed_subjects,
            failed_subjects=failed_subjects,
            grade_distribution=distribution,
            overall_status=overall_status,
            risk_level=risk_level,
            trend=trend,
            pass_percentage=round((passed_subjects / len(subjects)) * 100, 1),
        )

    def generate_recommended_actions(
        self, report: GeneralReport, subjects_analysis: List[AnalysisSubject]
    ) -> RecommendedActions:
        immediate = []
        short_term = []
        medium_term = []

        critical_subjects = [m for m in subjects_analysis if m.requires_attention]
        if critical_subjects:
            immediate.append(
                {
                    "action": "reunion_padres_profesores",
                    "description": "Programar reunión urgente con padres y profesores",
                    "priority": 5,
                    "estimated_time_days": 3,
                }
            )
            immediate.append(
                {
                    "action": "plan_recuperacion",
                    "description": "Implementar plan de recuperación académica",
                    "priority": 5,
                    "estimated_time_days": 7,
                }
            )

        if report.risk_level in ["medio", "alto"]:
            short_term.extend(
                [
                    {
                        "action": "refuerzo_academico",
                        "description": "Iniciar programa de refuerzo académico",
                        "priority": 4,
                        "duration_weeks": 4,
                    },
                    {
                        "action": "evaluacion_metodos_estudio",
                        "description": "Evaluar y mejorar métodos de estudio",
                        "priority": 3,
                        "duration_weeks": 2,
                    },
                ]
            )

        medium_term.extend(
            [
                {
                    "action": "seguimiento_progreso",
                    "description": "Establecer sistema de seguimiento continuo",
                    "priority": 3,
                    "duration_months": 3,
                },
                {
                    "action": "desarrollo_habitos",
                    "description": "Programa de desarrollo de hábitos de estudio",
                    "priority": 2,
                    "duration_months": 2,
                },
            ]
        )

        return RecommendedActions(
            immediate=immediate, short_term=short_term, medium_term=medium_term
        )

    def generate_alerts(
        self, subjects_analysis: List[AnalysisSubject]
    ) -> List[Dict[str, Union[str, int]]]:
        alerts = []

        critical_subjects = [m for m in subjects_analysis if m.grade < 30]
        if critical_subjects:
            alerts.append(
                {
                    "type": "rendimiento_critico",
                    "level": "alto",
                    "description": f"{len(critical_subjects)} materias en estado crítico",
                    "affected_subjects": [m.name for m in critical_subjects],
                    "action_required": "intervencion_inmediata",
                }
            )

        risk_subjects = [m for m in subjects_analysis if 30 <= m.grade < 51]
        if risk_subjects:
            alerts.append(
                {
                    "type": "riesgo_reprobacion",
                    "level": "medio",
                    "description": f"{len(risk_subjects)} materias en riesgo de reprobación",
                    "affected_subjects": [m.name for m in risk_subjects],
                    "action_required": "refuerzo_academico",
                }
            )

        feedback_alerts = []
        for subject in subjects_analysis:
            if "situacion_critica" in subject.feedback_processed.get("alerts", []):
                feedback_alerts.append(subject.name)

        if feedback_alerts:
            alerts.append(
                {
                    "type": "alerta_profesores",
                    "level": "alto",
                    "description": "Profesores reportan situaciones preocupantes",
                    "affected_subjects": feedback_alerts,
                    "action_required": "contacto_profesores",
                }
            )

        return alerts

    def calculate_metrics_tracking(
        self, report: GeneralReport, analysis_subjects: List[AnalysisSubject]
    ) -> Dict[str, Union[float, int]]:
        return {
            "general_risk_index": round(
                (report.failed_subjects / report.total_subjects) * 100, 1
            ),
            "priority_subjects_attention": len(
                [m for m in analysis_subjects if m.improvement_priority >= 4]
            ),
            "recommended_weekly_study_time": sum(
                [
                    sum([rec.get("weekly_time_hours", 0) for rec in m.recommendations])
                    for m in analysis_subjects
                ]
            ),
            "motivational_score": min(
                100,
                max(
                    0,
                    report.overall_average
                    + (
                        len(
                            [
                                m
                                for m in analysis_subjects
                                if len(m.statistics.strong_points) > 0
                            ]
                        )
                        * 5
                    ),
                ),
            ),
            "subjects_require_tutor": len(
                [
                    m
                    for m in analysis_subjects
                    if any(
                        rec.get("type") == "external_support"
                        for rec in m.recommendations
                    )
                ]
            ),
        }

    def process_complete_analysis(self, data: StudentData) -> CompleteReport:
        subjects_analysis = []
        for subject in data.subjects:
            analysis_subject = self.analyze_subject(
                subject, data.academic_grade.value, data.specific_level
            )
            subjects_analysis.append(analysis_subject)

        general_report = self.generate_general_report(data.subjects)

        ml_prediction = self.ml_predictor.predict_risk(data.subjects)
        
        ml_recommendations = self.ml_predictor.generate_ml_recommendations(
            data.subjects,
            ml_prediction
        )
        
        if ml_prediction.risk_level == "critico" and general_report.risk_level != "high":
            general_report.risk_level = "high"
        elif ml_prediction.risk_level == "alto" and general_report.risk_level == "low":
            general_report.risk_level = "medium"

        actions = self.generate_recommended_actions(general_report, subjects_analysis)

        alertas = self.generate_alerts(subjects_analysis)
        
        if ml_prediction.risk_level in ["critico", "alto"]:
            alertas.insert(0, {
                "type": "prediccion_ml_riesgo_alto",
                "level": "alto" if ml_prediction.risk_level == "critico" else "medio",
                "description": f"El modelo ML predice un riesgo {ml_prediction.risk_level} de pérdida del año ({ml_prediction.risk_probability*100:.1f}%)",
                "affected_subjects": [],
                "action_required": "revisar_recomendaciones_ml",
                "key_factors": ml_prediction.key_risk_factors
            })

        metrics = self.calculate_metrics_tracking(general_report, subjects_analysis)
        
        metrics["ml_risk_probability"] = round(ml_prediction.risk_probability * 100, 1)
        metrics["ml_predicted_average"] = ml_prediction.predicted_final_average

        metadata = {
            "analysis_date": datetime.now().isoformat(),
            "algorithm_version": "2.0.0",
            "ml_enabled": "true",
            "academic_grade": data.academic_grade.value,
            "specific_level": data.specific_level,
            "total_subjects_analyzed": str(len(data.subjects)),
        }

        return CompleteReport(
            metadata=metadata,
            general_report=general_report,
            subject_analysis=subjects_analysis,
            recommended_actions=actions,
            alerts=alertas,
            tracking_metrics=metrics,
            ml_prediction=ml_prediction,
            ml_recommendations=ml_recommendations,
        )
