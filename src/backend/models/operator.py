"""
Operator Data Models

Data structures for representing OpenShift operators.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional
from datetime import datetime


@dataclass
class Dependency:
    """Operator dependency"""
    type: str  # "required" or "optional"
    name: str
    version: Optional[str] = None


@dataclass
class Operator:
    """OpenShift Operator"""
    name: str
    version: str
    namespace: str
    phase: str  # Succeeded, Failed, Pending, etc.
    csv_name: str

    # Optional fields
    dependencies: List[Dependency] = field(default_factory=list)
    owned_crds: List[str] = field(default_factory=list)
    required_crds: List[str] = field(default_factory=list)
    api_services: List[str] = field(default_factory=list)

    # Metadata
    created_at: Optional[str] = None
    conditions: List[Dict] = field(default_factory=list)

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization"""
        return {
            "name": self.name,
            "version": self.version,
            "namespace": self.namespace,
            "phase": self.phase,
            "csv_name": self.csv_name,
            "dependencies": [
                {"type": d.type, "name": d.name, "version": d.version}
                for d in self.dependencies
            ],
            "owned_crds": self.owned_crds,
            "required_crds": self.required_crds,
            "api_services": self.api_services,
            "created_at": self.created_at,
            "conditions": self.conditions
        }

    @property
    def is_healthy(self) -> bool:
        """Check if operator is healthy"""
        return self.phase == "Succeeded"

    @property
    def is_degraded(self) -> bool:
        """Check if operator is degraded"""
        return self.phase in ["Failed", "Degraded"]


@dataclass
class ClusterState:
    """Complete cluster state"""
    ocp_version: str
    operators: List[Operator]
    upload_id: str
    extracted_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization"""
        return {
            "ocp_version": self.ocp_version,
            "upload_id": self.upload_id,
            "extracted_at": self.extracted_at,
            "operators": [op.to_dict() for op in self.operators],
            "stats": {
                "total": len(self.operators),
                "healthy": sum(1 for op in self.operators if op.is_healthy),
                "degraded": sum(1 for op in self.operators if op.is_degraded)
            }
        }
