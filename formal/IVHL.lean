import Lean

/-! Discrete threshold semantics for CSO information validity half-life.
    Scores are nonnegative natural numbers on a fixed scale; no analysis
    or statistical model is asserted. FirstHit is a witness predicate,
    not a computation of a continuous infimum. Uncompiled source. -/
namespace CSO.IVHL

def Hit (v : Nat → Nat) (cut n : Nat) : Prop := v n ≤ cut

def HalfHit (v : Nat → Nat) (n : Nat) : Prop := 2 * v n ≤ v 0

def FirstHit (hit : Nat → Prop) (n : Nat) : Prop :=
  hit n ∧ ∀ k, k < n → ¬ hit k

def Through (ok : Nat → Prop) (T : Nat) : Prop :=
  ∀ n, n ≤ T → ok n

theorem first_unique (hit : Nat → Prop) {m n : Nat}
    (hm : FirstHit hit m) (hn : FirstHit hit n) : m = n := by
  apply Nat.le_antisymm
  · by_cases h : m ≤ n
    · exact h
    · exact False.elim (hm.2 n (Nat.lt_of_not_ge h) hn.1)
  · by_cases h : n ≤ m
    · exact h
    · exact False.elim (hn.2 m (Nat.lt_of_not_ge h) hm.1)

/-- A smaller crossing set cannot have an earlier first crossing. -/
theorem first_order (a b : Nat → Prop) {m n : Nat}
    (hab : ∀ k, a k → b k)
    (ha : FirstHit a m) (hb : FirstHit b n) : n ≤ m := by
  by_cases h : n ≤ m
  · exact h
  · exact False.elim (hb.2 m (Nat.lt_of_not_ge h) (hab m ha.1))

theorem threshold_inclusion (v : Nat → Nat) {lo hi : Nat}
    (h : lo ≤ hi) : ∀ n, Hit v lo n → Hit v hi n := by
  intro n hn
  exact Nat.le_trans hn h

theorem threshold_first_order (v : Nat → Nat) {lo hi m n : Nat}
    (h : lo ≤ hi) (hl : FirstHit (Hit v lo) m)
    (hh : FirstHit (Hit v hi) n) : n ≤ m :=
  first_order (Hit v lo) (Hit v hi) (threshold_inclusion v h) hl hh

/-- Pointwise dominance on a common normalized score scale. -/
theorem dominance_first_order (v w : Nat → Nat) (cut : Nat)
    (h : ∀ n, v n ≤ w n) {m n : Nat}
    (hv : FirstHit (Hit v cut) m)
    (hw : FirstHit (Hit w cut) n) : m ≤ n := by
  exact first_order (Hit w cut) (Hit v cut)
    (fun k hk => Nat.le_trans (h k) hk) hw hv

theorem halfHit_initial_false (v : Nat → Nat) (h : 0 < v 0) :
    ¬ HalfHit v 0 := by
  unfold HalfHit
  omega

theorem through_mono (ok : Nat → Prop) {S T : Nat}
    (h : S ≤ T) (ht : Through ok T) : Through ok S :=
  fun n hn => ht n (Nat.le_trans hn h)

theorem through_conj (a b : Nat → Prop) (T : Nat) :
    Through (fun n => a n ∧ b n) T ↔ Through a T ∧ Through b T := by
  constructor
  · intro h
    exact ⟨fun n hn => (h n hn).1, fun n hn => (h n hn).2⟩
  · intro h n hn
    exact ⟨h.1 n hn, h.2 n hn⟩

/-- Endpoint test is sufficient only with a monotone nonincreasing score. -/
theorem endpoint_iff (v : Nat → Nat) (cut T : Nat)
    (mono : ∀ i j, i ≤ j → v j ≤ v i) :
    Through (fun n => cut ≤ v n) T ↔ cut ≤ v T := by
  constructor
  · intro h
    exact h T (Nat.le_refl T)
  · intro h n hn
    exact Nat.le_trans h (mono n T hn)

/-- A first hit beyond the observation horizon proves no hit within it. -/
theorem no_hit_before_first (hit : Nat → Prop) {T n : Nat}
    (h : T < n) (hf : FirstHit hit n) : Through (fun k => ¬ hit k) T :=
  fun k hk => hf.2 k (Nat.lt_of_le_of_lt hk h)

end CSO.IVHL
