"""One immutable input to the local TCE calculation in section 49A.5.4.

Ticks share a monotone integer clock. This fixture has one receipt and one
bridge dependency. Episode records are verified by the caller and close
exactly one named dependency. AHC never supplies an event or evidence.
"""
from dataclasses import dataclass
from navigation import Scene, decay, generate


@dataclass(frozen=True)
class Scope:
    subject: str
    task: str
    goal_version: int


@dataclass(frozen=True)
class SPC:
    scope: Scope
    start: int
    end: int
    published: int
    receipt_key: str | None
    bridge_key: str | None
    cue: int
    missing: tuple[str, ...] = ()


@dataclass(frozen=True)
class AHC:
    scope: Scope
    last_stimulus: int
    published: int
    level_at_publication: float
    half_life: float


@dataclass(frozen=True)
class Episode:
    scope: Scope
    event: str
    source: str
    occurred: int
    arrived: int
    version: int
    key: str
    branch: str


@dataclass(frozen=True)
class Snapshot:
    spc: SPC
    ahc: AHC
    cutoff: int
    memory_version: int
    preread: tuple[Episode, ...]
    scene: Scene

    def propose(self, weights):
        # Comparing another candidate cannot advance the AHC clock.
        return generate(self.scene, weights)


def capture(scope, goal, cutoff, spc, ahc, version, *, paid_reads=()):
    """Use only certified prereads. A new request is not part of paid_reads."""
    if (spc.scope != scope or ahc.scope != scope or spc.missing or
            not spc.start <= spc.end <= spc.published <= cutoff or
            not ahc.last_stimulus <= ahc.published <= cutoff):
        raise ValueError("incompatible or incomplete control input")
    h = decay(ahc.level_at_publication, cutoff-ahc.published, ahc.half_life)
    pending = {'R':spc.receipt_key, 'B':spc.bridge_key}
    seen = {}
    for e in paid_reads:
        if (e.scope != scope or not e.source or not e.event or not e.key or
                not e.occurred <= e.arrived <= cutoff or e.version != version):
            continue
        identity = (e.source,e.event)
        if identity in seen and seen[identity] != e:
            raise ValueError("conflicting event copies")
        seen[identity] = e
    used = []
    for e in sorted(seen.values(), key=lambda x:(x.arrived,x.source,x.event)):
        if pending.get(e.branch) == e.key:
            pending[e.branch] = None
            used.append(e)
    scene = Scene(int(pending['R'] is not None),int(pending['B'] is not None),
                  goal, spc.cue, h)
    return Snapshot(spc,ahc,cutoff,version,tuple(used),scene)
