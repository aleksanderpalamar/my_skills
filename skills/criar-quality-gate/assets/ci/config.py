from dataclasses import dataclass
from pathlib import Path
import tomllib


@dataclass(frozen=True)
class Config:
    branch: str
    line_limit: int
    extensions: frozenset
    names: frozenset
    vendored: tuple
    checks: tuple
    required_jobs: tuple
    audit: bool
    review: frozenset
    sensitive: tuple
    formats: tuple


def parse(source):
    data = tomllib.loads(source)
    gate, security = data["gate"], data["seguranca"]
    return Config(
        branch=gate["branch"],
        line_limit=gate["limite_linhas"],
        extensions=frozenset(gate["extensoes"]),
        names=frozenset(gate["nomes"]),
        vendored=tuple(gate["terceiros"]),
        checks=tuple(gate["checklist"]),
        required_jobs=tuple(gate["jobs_obrigatorios"]),
        audit=security["auditoria"],
        review=frozenset(security["revisao"]),
        sensitive=tuple(security["caminhos_sensiveis"]),
        formats=tuple(data.get("formato", [])),
    )


CONFIG = parse(Path(__file__).with_name("gate.toml").read_text())
