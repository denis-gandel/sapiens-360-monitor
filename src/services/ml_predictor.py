from typing import List, Dict, Tuple
import numpy as np
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.preprocessing import StandardScaler
import statistics

from src.models.subject import Subject
from src.models.ml_prediction import MLPrediction
from src.models.ml_recommendation import MLRecommendation


class MLPredictor:
    """
    Servicio de predicción con Random Forest para análisis de riesgo académico
    """

    def __init__(self):
        self.risk_classifier = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            class_weight='balanced'
        )
        
        self.grade_regressor = RandomForestRegressor(
            n_estimators=100,
            max_depth=10,
            random_state=42
        )
        
        self.scaler = StandardScaler()
        self.is_trained = False
        
        self.feature_names = [
            'promedio_general',
            'desviacion_estandar',
            'materias_reprobadas',
            'porcentaje_riesgo',
            'nota_minima',
            'nota_maxima',
            'rango_notas',
            'tendencia_rendimiento',
            'feedback_negativo_count',
            'feedback_critico_count',
            'materias_excelentes',
            'materias_regulares'
        ]
        
        self._train_with_synthetic_data()

    def extract_features(self, subjects: List[Subject]) -> np.ndarray:
        """
        Extrae características numéricas de las materias del estudiante
        
        Args:
            subjects: Lista de materias con notas y feedback
            
        Returns:
            Array numpy con las características extraídas
        """
        grades = [s.final_grade for s in subjects]
        
        promedio = statistics.mean(grades)
        desviacion = statistics.stdev(grades) if len(grades) > 1 else 0
        materias_reprobadas = sum(1 for g in grades if g < 51)
        porcentaje_riesgo = (sum(1 for g in grades if g < 70) / len(grades)) * 100
        nota_minima = min(grades)
        nota_maxima = max(grades)
        rango_notas = nota_maxima - nota_minima
        
        mid = len(grades) // 2
        if mid > 0:
            primera_mitad = statistics.mean(grades[:mid])
            segunda_mitad = statistics.mean(grades[mid:])
            tendencia = segunda_mitad - primera_mitad
        else:
            tendencia = 0
        
        feedback_negativo = 0
        feedback_critico = 0
        for subject in subjects:
            feedback_lower = subject.teacher_feedback.lower()
            if any(word in feedback_lower for word in ['mejorar', 'falta', 'necesita', 'dificultad']):
                feedback_negativo += 1
            if any(word in feedback_lower for word in ['grave', 'serio', 'preocupante', 'crítico']):
                feedback_critico += 1
        
        materias_excelentes = sum(1 for g in grades if g >= 85)
        materias_regulares = sum(1 for g in grades if 51 <= g < 70)
        
        features = np.array([
            promedio,
            desviacion,
            materias_reprobadas,
            porcentaje_riesgo,
            nota_minima,
            nota_maxima,
            rango_notas,
            tendencia,
            feedback_negativo,
            feedback_critico,
            materias_excelentes,
            materias_regulares
        ]).reshape(1, -1)
        
        return features

    def _generate_synthetic_training_data(self, n_samples: int = 1000) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Genera datos sintéticos para entrenamiento inicial del modelo
        
        Args:
            n_samples: Número de muestras a generar
            
        Returns:
            Tupla (X, y_risk, y_grade) con características, etiquetas de riesgo y promedios
        """
        np.random.seed(42)
        X = []
        y_risk = []
        y_grade = []
        
        for _ in range(n_samples):
            promedio = np.random.uniform(20, 100)
            
            desviacion = np.random.uniform(5, 25)
            
            prob_reprobar = max(0, (70 - promedio) / 70)
            materias_reprobadas = np.random.binomial(8, prob_reprobar)
            
            porcentaje_riesgo = (materias_reprobadas / 8) * 100 + np.random.uniform(-10, 10)
            porcentaje_riesgo = max(0, min(100, porcentaje_riesgo))
            
            nota_minima = max(0, promedio - desviacion * 1.5 + np.random.uniform(-10, 10))
            nota_maxima = min(100, promedio + desviacion * 1.5 + np.random.uniform(-10, 10))
            rango_notas = nota_maxima - nota_minima
            
            tendencia = np.random.uniform(-15, 15)
            
            prob_feedback_negativo = max(0, (70 - promedio) / 70)
            feedback_negativo = np.random.binomial(8, prob_feedback_negativo)
            feedback_critico = np.random.binomial(feedback_negativo, 0.3)
            
            materias_excelentes = np.random.binomial(8, max(0, (promedio - 70) / 30))
            materias_regulares = np.random.binomial(8, 0.3)
            
            features = [
                promedio, desviacion, materias_reprobadas, porcentaje_riesgo,
                nota_minima, nota_maxima, rango_notas, tendencia,
                feedback_negativo, feedback_critico, materias_excelentes, materias_regulares
            ]
            
            X.append(features)
            
            en_riesgo = 1 if (promedio < 51 or materias_reprobadas >= 3) else 0
            y_risk.append(en_riesgo)
            
            promedio_final = promedio + (tendencia * 0.3)
            y_grade.append(promedio_final)
        
        return np.array(X), np.array(y_risk), np.array(y_grade)

    def _train_with_synthetic_data(self):
        """Entrena el modelo con datos sintéticos"""
        X, y_risk, y_grade = self._generate_synthetic_training_data()
        
        X_scaled = self.scaler.fit_transform(X)
        
        self.risk_classifier.fit(X_scaled, y_risk)
        self.grade_regressor.fit(X_scaled, y_grade)
        
        self.is_trained = True

    def predict_risk(self, subjects: List[Subject]) -> MLPrediction:
        """
        Predice el riesgo de pérdida del año académico
        
        Args:
            subjects: Lista de materias del estudiante
            
        Returns:
            MLPrediction con la predicción completa
        """
        if not self.is_trained:
            raise ValueError("El modelo no ha sido entrenado")
        
        features = self.extract_features(subjects)
        features_scaled = self.scaler.transform(features)
        
        risk_proba = self.risk_classifier.predict_proba(features_scaled)[0]
        risk_probability = risk_proba[1]
        
        if risk_probability >= 0.75:
            risk_level = "critico"
        elif risk_probability >= 0.50:
            risk_level = "alto"
        elif risk_probability >= 0.25:
            risk_level = "medio"
        else:
            risk_level = "bajo"
        
        predicted_average = self.grade_regressor.predict(features_scaled)[0]
        
        confidence = max(risk_proba)
        
        feature_importance = dict(zip(
            self.feature_names,
            self.risk_classifier.feature_importances_
        ))
        
        sorted_features = sorted(
            feature_importance.items(),
            key=lambda x: x[1],
            reverse=True
        )
        key_risk_factors = [
            self._translate_feature_name(feat[0])
            for feat in sorted_features[:3]
        ]
        
        return MLPrediction(
            risk_probability=round(risk_probability, 3),
            risk_level=risk_level,
            confidence_score=round(confidence, 3),
            key_risk_factors=key_risk_factors,
            feature_importance={k: round(v, 3) for k, v in feature_importance.items()},
            predicted_final_average=round(predicted_average, 2)
        )

    def _translate_feature_name(self, feature_name: str) -> str:
        """Traduce nombres técnicos de características a descripciones legibles"""
        translations = {
            'promedio_general': 'Promedio general de notas',
            'desviacion_estandar': 'Inconsistencia en el rendimiento',
            'materias_reprobadas': 'Número de materias reprobadas',
            'porcentaje_riesgo': 'Porcentaje de materias en riesgo',
            'nota_minima': 'Nota más baja',
            'nota_maxima': 'Nota más alta',
            'rango_notas': 'Variabilidad entre notas',
            'tendencia_rendimiento': 'Tendencia de mejora/deterioro',
            'feedback_negativo_count': 'Feedback negativo de profesores',
            'feedback_critico_count': 'Alertas críticas de profesores',
            'materias_excelentes': 'Materias con rendimiento excelente',
            'materias_regulares': 'Materias con rendimiento regular'
        }
        return translations.get(feature_name, feature_name)

    def generate_ml_recommendations(
        self,
        subjects: List[Subject],
        prediction: MLPrediction
    ) -> List[MLRecommendation]:
        """
        Genera recomendaciones personalizadas basadas en la predicción ML
        
        Args:
            subjects: Lista de materias del estudiante
            prediction: Predicción del modelo
            
        Returns:
            Lista de recomendaciones ML
        """
        recommendations = []
        grades = [s.final_grade for s in subjects]
        promedio = statistics.mean(grades)
        
        if prediction.risk_level in ['critico', 'alto']:
            recommendations.append(MLRecommendation(
                recommendation_type='intervencion_intensiva',
                description='Plan de recuperación académica urgente con seguimiento semanal',
                priority=5,
                expected_impact='alto',
                target_subjects=[s.name for s in subjects if s.final_grade < 51],
                estimated_improvement=15.0,
                timeframe_weeks=8,
                action_items=[
                    'Reunión inmediata con coordinador académico',
                    'Asignar tutor personalizado para materias críticas',
                    'Establecer horario de estudio estructurado (15-20 horas/semana)',
                    'Evaluaciones de progreso semanales'
                ]
            ))
            
            failed_subjects = [s for s in subjects if s.final_grade < 51]
            if failed_subjects:
                recommendations.append(MLRecommendation(
                    recommendation_type='tutoria_especializada',
                    description=f'Tutoría intensiva en {len(failed_subjects)} materias críticas',
                    priority=5,
                    expected_impact='alto',
                    target_subjects=[s.name for s in failed_subjects],
                    estimated_improvement=20.0,
                    timeframe_weeks=6,
                    action_items=[
                        'Contratar tutor especializado por materia',
                        'Sesiones de 2 horas, 3 veces por semana',
                        'Enfoque en conceptos fundamentales',
                        'Práctica intensiva con ejercicios'
                    ]
                ))
        
        elif prediction.risk_level == 'medio':
            at_risk_subjects = [s for s in subjects if 51 <= s.final_grade < 70]
            recommendations.append(MLRecommendation(
                recommendation_type='refuerzo_preventivo',
                description='Programa de refuerzo para prevenir deterioro académico',
                priority=4,
                expected_impact='medio',
                target_subjects=[s.name for s in at_risk_subjects],
                estimated_improvement=10.0,
                timeframe_weeks=6,
                action_items=[
                    'Identificar temas específicos con dificultad',
                    'Estudio adicional 8-10 horas/semana',
                    'Grupos de estudio con compañeros',
                    'Consultas regulares con profesores'
                ]
            ))
        
        if 'Inconsistencia en el rendimiento' in prediction.key_risk_factors:
            recommendations.append(MLRecommendation(
                recommendation_type='desarrollo_habitos',
                description='Programa para desarrollar hábitos de estudio consistentes',
                priority=3,
                expected_impact='medio',
                target_subjects=[],
                estimated_improvement=8.0,
                timeframe_weeks=8,
                action_items=[
                    'Crear horario de estudio fijo diario',
                    'Técnicas de organización y planificación',
                    'Eliminar distracciones durante estudio',
                    'Seguimiento con agenda académica'
                ]
            ))
        
        if 'Feedback negativo de profesores' in prediction.key_risk_factors:
            recommendations.append(MLRecommendation(
                recommendation_type='comunicacion_profesores',
                description='Mejorar comunicación y seguimiento con profesores',
                priority=4,
                expected_impact='medio',
                target_subjects=[],
                estimated_improvement=7.0,
                timeframe_weeks=4,
                action_items=[
                    'Reuniones quincenales con cada profesor',
                    'Solicitar feedback específico sobre áreas de mejora',
                    'Participar activamente en clase',
                    'Entregar tareas a tiempo y completas'
                ]
            ))
        
        if promedio >= 70:
            strong_subjects = [s for s in subjects if s.final_grade >= 85]
            if strong_subjects:
                recommendations.append(MLRecommendation(
                    recommendation_type='optimizacion_fortalezas',
                    description='Aprovechar materias fuertes para mejorar las débiles',
                    priority=2,
                    expected_impact='medio',
                    target_subjects=[s.name for s in strong_subjects],
                    estimated_improvement=5.0,
                    timeframe_weeks=12,
                    action_items=[
                        'Usar técnicas de estudio exitosas en otras materias',
                        'Tutorear a compañeros (refuerza conocimiento)',
                        'Mantener motivación con logros',
                        'Transferir estrategias efectivas'
                    ]
                ))
        
        return recommendations

    def retrain_model(self, historical_data: List[Dict]) -> Dict[str, float]:
        """
        Reentrena el modelo con datos históricos reales
        
        Args:
            historical_data: Lista de diccionarios con datos históricos
                Cada dict debe tener: 'features' (array) y 'passed' (bool)
        
        Returns:
            Métricas de rendimiento del modelo
        """
        if not historical_data:
            raise ValueError("Se requieren datos históricos para reentrenar")
        
        X = np.array([d['features'] for d in historical_data])
        y_risk = np.array([0 if d['passed'] else 1 for d in historical_data])
        y_grade = np.array([d.get('final_average', 50) for d in historical_data])
        
        X_scaled = self.scaler.fit_transform(X)
        
        self.risk_classifier.fit(X_scaled, y_risk)
        self.grade_regressor.fit(X_scaled, y_grade)
        
        risk_score = self.risk_classifier.score(X_scaled, y_risk)
        grade_score = self.grade_regressor.score(X_scaled, y_grade)
        
        return {
            'risk_accuracy': round(risk_score, 3),
            'grade_r2_score': round(grade_score, 3),
            'samples_used': len(historical_data)
        }
