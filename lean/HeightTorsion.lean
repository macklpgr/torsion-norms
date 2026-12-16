import Mathlib.Algebra.BigOperators.Group.Finset.Basic
import Mathlib.GroupTheory.OrderOfElement
import Mathlib.Tactic.Ring

/-!
Quadratic maps on finite abelian groups. The expansion is stated for
natural representatives. The last identities implement the exponents
used to prescribe diagonal coefficients by resultants.
-/
namespace Heights.Torsion
variable {T : Type*} [AddCommGroup T]

private theorem kill_gcd (c : T) (m n : ℕ) :
    m.gcd n • c = 0 ↔ m • c = 0 ∧ n • c = 0 := by
  simp only [← addOrderOf_dvd_iff_nsmul_eq_zero, Nat.dvd_gcd_iff]

/-- A square term on a cyclic group, including the factor of two. -/
theorem square_period (c : T) (m : ℕ) :
    (∀ a : ℕ, (a + m)^2 • c = a^2 • c) ↔ (m * m.gcd 2) • c = 0 := by
  rw [← Nat.gcd_mul_left, kill_gcd]
  constructor
  · intro h
    have h0 : (m * m) • c = 0 := by simpa only [zero_add, sq, zero_mul, zero_smul] using h 0
    refine ⟨h0, ?_⟩
    have h1 := h 1
    rw [show (1 + m)^2 = 1^2 + (m * 2 + m * m) by ring, add_smul, add_smul,
      h0, add_zero] at h1
    exact add_left_cancel (h1.trans (add_zero _).symm)
  · rintro ⟨h0, h1⟩ a
    rw [show (a + m)^2 = a^2 + (a * (m * 2) + m * m) by ring,
      add_smul, add_smul, mul_smul a, h1, smul_zero, h0, add_zero, add_zero]

/-- The two periods of a mixed term are tested independently. -/
theorem mixed_period (c : T) (m n : ℕ) :
    ((∀ a b : ℕ, ((a + m) * b) • c = (a * b) • c) ∧
     (∀ a b : ℕ, (a * (b + n)) • c = (a * b) • c)) ↔ m.gcd n • c = 0 := by
  rw [kill_gcd]
  constructor
  · rintro ⟨hm, hn⟩
    exact ⟨by simpa using hm 0 1, by simpa using hn 1 0⟩
  · rintro ⟨hm, hn⟩
    constructor
    · intro a b
      rw [add_mul, add_smul, mul_comm m b, mul_smul b, hm, smul_zero, add_zero]
    · intro a b
      rw [mul_add, add_smul, mul_smul a n, hn, smul_zero, add_zero]

theorem order_bound {B : Type*} [AddCommGroup B] (q : B → T)
    (h : ∀ (a : ℕ) (x : B), q (a • x) = a^2 • q x) (x : B) (m : ℕ)
    (hx : m • x = 0) : addOrderOf (q x) ∣ m * m.gcd 2 := by
  rw [addOrderOf_dvd_iff_nsmul_eq_zero, ← square_period]
  intro a
  rw [← h, ← h, add_smul, hx, add_zero]

open Finset

/-- Expand any finite list, indexing mixed coefficients by the later term first. -/
theorem expansion {B : Type*} [AddCommGroup B] (q : B → T) (b : B → B →+ T)
    (h : ∀ (a : ℕ) (x : B), q (a • x) = a^2 • q x)
    (hadd : ∀ x y, q (x + y) = q x + q y + b y x)
    (hpol : ∀ (a : ℕ) (y x : B), b (a • y) x = a • b y x)
    (x : ℕ → B) (a : ℕ → ℕ) (s : ℕ) :
    q (∑ i ∈ range s, a i • x i) =
      ∑ j ∈ range s, ((a j)^2 • q (x j) +
        ∑ i ∈ range j, (a j * a i) • b (x j) (x i)) := by
  induction s with
  | zero => simpa using (h 0 0)
  | succ s ih =>
    rw [sum_range_succ, sum_range_succ, hadd, ih, h, add_assoc, map_sum]
    simp only [hpol, map_nsmul, mul_smul]

/-- When m = 2k, the multiplier 1-m is its own inverse modulo 2m. -/
theorem even_multiplier (k : ℤ) :
    (1 - 2*k)^2 = 1 + 4*k*(k-1) := by ring

/-- When m = 2k+1, the multiplier -k has inverse 2 modulo m. -/
theorem odd_multiplier (k : ℤ) :
    (-k)*2 = 1 - (2*k+1) := by ring

#print axioms square_period
#print axioms mixed_period
#print axioms order_bound
#print axioms expansion
#print axioms even_multiplier
#print axioms odd_multiplier
end Heights.Torsion
