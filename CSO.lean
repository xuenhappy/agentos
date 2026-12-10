import Lean

/-! AgentOS: finite typed relational skeleton and observable CSO calculus.
    Core Lean only. No sorry or new axioms. See README for validation scope. -/
namespace CSO
universe u v w

structure Signature where
  VType : Type
  EType : Type
  Role : Type
  roleSort : EType → Role → Option VType

/-- A role is present exactly once when prescribed by the signature.
    Vertex and edge carriers can be finite in an executable refinement. -/
structure Graph (Σ : Signature) where
  V : Type
  E : Type
  vt : V → Σ.VType
  et : E → Σ.EType
  inc : E → Σ.Role → V → Prop
  typed : ∀ e r x, inc e r x → Σ.roleSort (et e) r = some (vt x)
  total : ∀ e r s, Σ.roleSort (et e) r = some s → ∃ x, inc e r x
  unique : ∀ e r x y, inc e r x → inc e r y → x = y

structure Hom {Σ : Signature} (G H : Graph Σ) where
  vmap : G.V → H.V
  emap : G.E → H.E
  vtype : ∀ x, H.vt (vmap x) = G.vt x
  etype : ∀ e, H.et (emap e) = G.et e
  incidence : ∀ e r x, G.inc e r x → H.inc (emap e) r (vmap x)

namespace Hom
variable {Σ : Signature} {G H J : Graph Σ}
def identity (G : Graph Σ) : Hom G G where
  vmap := fun x => x
  emap := fun e => e
  vtype := fun _ => rfl
  etype := fun _ => rfl
  incidence := fun _ _ _ h => h

def comp (g : Hom H J) (f : Hom G H) : Hom G J where
  vmap := fun x => g.vmap (f.vmap x)
  emap := fun e => g.emap (f.emap e)
  vtype := fun x => (g.vtype (f.vmap x)).trans (f.vtype x)
  etype := fun e => (g.etype (f.emap e)).trans (f.etype e)
  incidence := fun e r x h =>
    g.incidence (f.emap e) r (f.vmap x) (f.incidence e r x h)
end Hom

structure Boundary (Σ : Signature) where
  Port : Type
  sort : Port → Σ.VType

structure OpenGraph (Σ : Signature) (B : Boundary Σ) where
  graph : Graph Σ
  attach : B.Port → graph.V
  attachType : ∀ p, graph.vt (attach p) = B.sort p

/-- A concrete set-level pushout for inclusions of a shared part K.
    The chapter proves general typed hypergraph gluing separately. -/
section Glue
variable {K A B Z : Type}
abbrev Glue (K A B : Type) := Sum K (Sum A B)
def leftIn : Sum K A → Glue K A B
  | .inl k => .inl k
  | .inr a => .inr (.inl a)
def rightIn : Sum K B → Glue K A B
  | .inl k => .inl k
  | .inr b => .inr (.inr b)
def glueMap (f : Sum K A → Z) (g : Sum K B → Z) : Glue K A B → Z
  | .inl k => f (.inl k)
  | .inr (.inl a) => f (.inr a)
  | .inr (.inr b) => g (.inr b)
theorem glue_left (f : Sum K A → Z) (g : Sum K B → Z)
    (x : Sum K A) : glueMap f g (leftIn (B := B) x) = f x := by
  cases x <;> rfl
theorem glue_right (f : Sum K A → Z) (g : Sum K B → Z)
    (agree : ∀ k, f (.inl k) = g (.inl k)) (x : Sum K B) :
    glueMap f g (rightIn (A := A) x) = g x := by
  cases x with
  | inl k => exact agree k
  | inr b => rfl
theorem glue_unique (f : Sum K A → Z) (g : Sum K B → Z)
    (h : Glue K A B → Z)
    (hl : ∀ x, h (leftIn (B := B) x) = f x)
    (hr : ∀ x, h (rightIn (A := A) x) = g x) : h = glueMap f g := by
  funext x
  cases x with
  | inl k => exact hl (.inl k)
  | inr ab =>
    cases ab with
    | inl a => exact hl (.inr a)
    | inr b => exact hr (.inr b)
end Glue

section Observation
variable {X : Type u} {Q : Type v} {Y : Type w}
def ObsEq (obs : X → Q → Y) (a b : X) : Prop := ∀ q, obs a q = obs b q
theorem obs_refl (obs : X → Q → Y) (a : X) : ObsEq obs a a := fun _ => rfl
theorem obs_symm (obs : X → Q → Y) {a b : X} (h : ObsEq obs a b) : ObsEq obs b a :=
  fun q => (h q).symm
theorem obs_trans (obs : X → Q → Y) {a b c : X}
    (h : ObsEq obs a b) (k : ObsEq obs b c) : ObsEq obs a c :=
  fun q => (h q).trans (k q)
def obsSetoid (obs : X → Q → Y) : Setoid X where
  r := ObsEq obs
  iseqv := ⟨obs_refl obs, fun h => obs_symm obs h, fun h k => obs_trans obs h k⟩

/-- Observation factors through an abstraction, not necessarily injective. -/
def Sufficient {Z : Type} (obs : X → Q → Y) (p : X → Z) : Prop :=
  ∃ readout : Z → Q → Y, ∀ x q, readout (p x) q = obs x q

theorem sufficient_fiber {Z : Type} (obs : X → Q → Y) (p : X → Z)
    (h : Sufficient obs p) {x y : X} (hxy : p x = p y) : ObsEq obs x y := by
  obtain ⟨r, hr⟩ := h
  intro q
  calc
    obs x q = r (p x) q := (hr x q).symm
    _ = r (p y) q := congrArg (fun z => r z q) hxy
    _ = obs y q := hr y q

/-- The canonical profile is sufficient and is the coarsest exact partition. -/
def profile (obs : X → Q → Y) : X → (Q → Y) := obs
theorem profile_fiber (obs : X → Q → Y) (x y : X) :
    profile obs x = profile obs y ↔ ObsEq obs x y := by
  constructor
  · intro h q
    exact congrArg (fun f => f q) h
  · intro h
    exact funext h

theorem profile_minimal {Z : Type} (obs : X → Q → Y) (p : X → Z)
    (h : Sufficient obs p) : ∃ f : Z → (Q → Y), ∀ x, f (p x) = profile obs x := by
  obtain ⟨r, hr⟩ := h
  exact ⟨r, fun x => funext (hr x)⟩

theorem test_restrict {Q' : Type} (obs : X → Q → Y) (ι : Q' → Q)
    {a b : X} (h : ObsEq obs a b) :
    ObsEq (fun x q => obs x (ι q)) a b := fun q => h (ι q)

/-- Contextual equivalence is preserved by contexts closed under composition. -/
def ContextEq (obs : X → Q → Y) (allowed : (X → X) → Prop) (a b : X) : Prop :=
  ∀ c, allowed c → ObsEq obs (c a) (c b)
theorem context_congruence (obs : X → Q → Y) (allowed : (X → X) → Prop)
    (closed : ∀ c d, allowed c → allowed d → allowed (fun x => c (d x)))
    {a b : X} (h : ContextEq obs allowed a b) (d : X → X) (hd : allowed d) :
    ContextEq obs allowed (d a) (d b) := by
  intro c hc
  exact h (fun x => c (d x)) (closed c d hc hd)
/-- If identity is allowed, contextual equivalence implies isolated equivalence. -/
theorem context_implies_obs (obs : X → Q → Y) (allowed : (X → X) → Prop)
    (hid : allowed (fun x => x)) {a b : X}
    (h : ContextEq obs allowed a b) : ObsEq obs a b :=
  h (fun x => x) hid

/-- Any context-stable relation contained in observational equality is
    contained in contextual equality. No equivalence assumption is needed. -/
theorem context_maximal (obs : X → Q → Y) (allowed : (X → X) → Prop)
    (R : X → X → Prop)
    (sound : ∀ a b, R a b → ObsEq obs a b)
    (stable : ∀ a b, R a b → ∀ c, allowed c → R (c a) (c b))
    {a b : X} (h : R a b) : ContextEq obs allowed a b := by
  intro c hc
  exact sound (c a) (c b) (stable a b h c hc)
end Observation

section Abstraction
variable {X Z U : Type}
theorem collision_no_left_inverse (p : X → Z) {x y : X}
    (hne : x ≠ y) (heq : p x = p y) : ¬ ∃ r : Z → X, ∀ a, r (p a) = a := by
  intro h
  obtain ⟨r, hr⟩ := h
  apply hne
  calc
    x = r (p x) := (hr x).symm
    _ = r (p y) := congrArg r heq
    _ = y := hr y

/-- Exact controlled lumpability on the image of a split surjection. -/
def StableFibers (p : X → Z) (step : X → U → X) : Prop :=
  ∀ x y, p x = p y → ∀ u, p (step x u) = p (step y u)
theorem lumpability (p : X → Z) (step : X → U → X)
    (s : Z → X) (hs : ∀ z, p (s z) = z) :
    StableFibers p step ↔ ∃ F : Z → U → Z, ∀ x u, F (p x) u = p (step x u) := by
  constructor
  · intro h
    refine ⟨fun z u => p (step (s z) u), ?_⟩
    intro x u
    exact h (s (p x)) x (hs (p x)) u
  · intro h
    obtain ⟨F, hF⟩ := h
    intro x y hp u
    calc
      p (step x u) = F (p x) u := (hF x u).symm
      _ = F (p y) u := congrArg (fun z => F z u) hp
      _ = p (step y u) := hF y u
/-- The coarse transition is unique when the projection has a right inverse. -/
theorem coarse_unique (p : X → Z) (step : X → U → X)
    (s : Z → X) (hs : ∀ z, p (s z) = z)
    (F G : Z → U → Z)
    (hF : ∀ x u, F (p x) u = p (step x u))
    (hG : ∀ x u, G (p x) u = p (step x u)) : F = G := by
  funext z u
  calc
    F z u = F (p (s z)) u := congrArg (fun y => F y u) (hs z).symm
    _ = p (step (s z) u) := hF (s z) u
    _ = G (p (s z)) u := (hG (s z) u).symm
    _ = G z u := congrArg (fun y => G y u) (hs z)

def run (step : X → U → X) (x : X) : List U → X
  | [] => x
  | u :: us => run step (step x u) us

theorem trace_preservation (p : X → Z) (step : X → U → X)
    (F : Z → U → Z) (h : ∀ x u, F (p x) u = p (step x u))
    (x : X) (us : List U) : run F (p x) us = p (run step x us) := by
  induction us generalizing x with
  | nil => rfl
  | cons u us ih =>
    change run F (F (p x) u) us = p (run step (step x u) us)
    rw [h x u]
    exact ih (step x u)
end Abstraction

/-- A finite-horizon admission predicate: pointwise validity, not joint survival. -/
def ValidThrough (valid : Nat → Prop) (T : Nat) : Prop := ∀ t, t ≤ T → valid t
theorem horizon_monotone (valid : Nat → Prop) {S T : Nat}
    (hST : S ≤ T) (hT : ValidThrough valid T) : ValidThrough valid S :=
  fun t ht => hT t (Nat.le_trans ht hST)

/-- Separate durable content from placement; migration does not edit content. -/
structure Realization (C P : Type) where
  content : C
  placement : P

def migrate {C P : Type} (z : Realization C P) (p : P) : Realization C P :=
  ⟨z.content, p⟩
theorem migration_preserves_content {C P : Type} (z : Realization C P) (p : P) :
    (migrate z p).content = z.content := rfl

end CSO
