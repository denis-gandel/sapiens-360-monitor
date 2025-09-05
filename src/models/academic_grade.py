from enum import Enum


class AcademicGrade(str, Enum):
    PRIMARY = ("primaria",)
    SECONDARY = ("secundaria",)
    UNIVERSITY = "universidad"
