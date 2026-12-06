from pydantic import BaseModel
from typing import List, Dict, Any, Optional

class KpiCard(BaseModel):
    activePlans: int = 0
    weeklyExecutions: int = 0
    pendingDefects: int = 0
    feeAccuracyRate: float = 0.0

class DashboardOut(BaseModel):
    kpiCards: Dict[str, Any]
    executionTrend: List[Dict[str, Any]]
    deptDistribution: List[Dict[str, Any]]
    coverageRadar: Dict[str, Any]
    defectDistribution: List[Dict[str, Any]]
