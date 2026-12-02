from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable, Dict, List


class GodsStage(str, Enum):
    GENERATE = "generate"
    OPERATE = "operate"
    DELETE = "delete"
    SAVE = "save"


@dataclass
class ModuleManifest:
    module_id: str
    name: str
    version: str = "1.0.0"
    rbac_level: int = 1
    skills: List[str] = field(default_factory=list)


class GodsRuntime:
    """Deterministic four-stage execution runner with RBAC boundary enforcement."""

    def __init__(self, max_allowed_level: int = 2) -> None:
        self.max_allowed_level = max_allowed_level

    def execute(
        self,
        manifest: ModuleManifest,
        payload: Dict[str, Any],
        handlers: Dict[GodsStage, Callable[[Dict[str, Any]], Dict[str, Any]]],
    ) -> Dict[str, Any]:
        if manifest.rbac_level > self.max_allowed_level:
            raise PermissionError(
                f"Module '{manifest.module_id}' requires RBAC level {manifest.rbac_level}, "
                f"exceeding runtime boundary {self.max_allowed_level}."
            )
        state = dict(payload)
        for stage in (GodsStage.GENERATE, GodsStage.OPERATE, GodsStage.DELETE, GodsStage.SAVE):
            if stage in handlers:
                state = handlers[stage](state)
        return state