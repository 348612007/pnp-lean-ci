import Mathlib

namespace PEqualNP.Outside.L_gct_127

lemma digits_two_mul (n : ℕ) : (Nat.digits 2 (2 * n)).sum = (Nat.digits 2 n).sum := by
  by_cases hn : n = 0
  · subst n; simp
  · rw [Nat.digits_of_two_le_of_pos (by norm_num) (by positivity)]
    have hmod : (2 * n) % 2 = 0 := by omega
    have hdiv : (2 * n) / 2 = n := by omega
    rw [hmod, hdiv]
    simp

lemma digits_two_mul_add_one (n : ℕ) :
    (Nat.digits 2 (2 * n + 1)).sum = (Nat.digits 2 n).sum + 1 := by
  rw [Nat.digits_of_two_le_of_pos (by norm_num) (by omega)]
  have hmod : (2 * n + 1) % 2 = 1 := by omega
  have hdiv : (2 * n + 1) / 2 = n := by omega
  rw [hmod, hdiv]
  omega

lemma digits_sum_succ_le (n : ℕ) :
    (Nat.digits 2 (n + 1)).sum ≤ (Nat.digits 2 n).sum + 1 := by
  induction n using Nat.strong_induction_on with
  | _ n ih =>
    rcases Nat.eq_zero_or_pos n with rfl | hn
    · simp
    let m := n / 2
    have hn_eq : n = 2 * m + n % 2 := by
      have h := Nat.div_add_mod n 2
      dsimp [m]
      omega
    have hmod : n % 2 = 0 ∨ n % 2 = 1 := by
      have := Nat.mod_lt n (by norm_num : 0 < 2)
      omega
    rcases hmod with h0 | h1
    · have hn0 : n = 2 * m := by omega
      have hm0 : m ≠ 0 := by
        intro hm; subst m; omega
      have hnm : n + 1 = 2 * m + 1 := by omega
      rw [hnm, digits_two_mul_add_one, hn0, digits_two_mul m]
      try omega
    · have hn1 : n = 2 * m + 1 := by omega
      have hnm : n + 1 = 2 * (m + 1) := by omega
      have hmlt : m < n := by omega
      have hih := ih m hmlt
      rw [hnm, digits_two_mul (m + 1), hn1, digits_two_mul_add_one m]
      try omega

lemma digits_sum_add_le (a b : ℕ) :
    (Nat.digits 2 (a + b)).sum ≤ (Nat.digits 2 a).sum + (Nat.digits 2 b).sum := by
  let N := a + b
  have h : ∀ N, ∀ a b : ℕ, a + b = N →
      (Nat.digits 2 (a + b)).sum ≤ (Nat.digits 2 a).sum + (Nat.digits 2 b).sum := by
    intro N
    induction N using Nat.strong_induction_on with
    | _ N ih =>
      intro a b hab
      rcases Nat.eq_zero_or_pos a with rfl | ha
      · simp
      rcases Nat.eq_zero_or_pos b with rfl | hb
      · simp
      let ma := a / 2
      let mb := b / 2
      have ha_eq : a = 2 * ma + a % 2 := by
        have h := Nat.div_add_mod a 2
        dsimp [ma]
        omega
      have hb_eq : b = 2 * mb + b % 2 := by
        have h := Nat.div_add_mod b 2
        dsimp [mb]
        omega
      have hma : a % 2 = 0 ∨ a % 2 = 1 := by
        have := Nat.mod_lt a (by norm_num : 0 < 2)
        omega
      have hmb : b % 2 = 0 ∨ b % 2 = 1 := by
        have := Nat.mod_lt b (by norm_num : 0 < 2)
        omega
      rcases hma with hpa | hpa <;> rcases hmb with hpb | hpb
      · have ha0 : a = 2 * ma := by omega
        have hb0 : b = 2 * mb := by omega
        have hlt : ma + mb < N := by omega
        have hih := ih (ma + mb) hlt ma mb rfl
        rw [ha0, hb0, ← Nat.mul_add, digits_two_mul (ma + mb),
          digits_two_mul ma, digits_two_mul mb]
        exact hih
      · have ha0 : a = 2 * ma := by omega
        have hb1 : b = 2 * mb + 1 := by omega
        have hlt : ma + (mb + 1) < N := by omega
        have hih := ih (ma + (mb + 1)) hlt ma (mb + 1) (by omega)
        have hb_sum : (Nat.digits 2 b).sum = (Nat.digits 2 mb).sum + 1 := by
          rw [hb1, digits_two_mul_add_one]
        rw [ha0, hb1, show 2 * ma + (2 * mb + 1) = 2 * (ma + mb) + 1 by omega,
          digits_two_mul_add_one, digits_two_mul ma, digits_two_mul_add_one mb]
        try omega
      · have ha1 : a = 2 * ma + 1 := by omega
        have hb0 : b = 2 * mb := by omega
        have hlt : (ma + 1) + mb < N := by omega
        have hih := ih ((ma + 1) + mb) hlt (ma + 1) mb (by omega)
        have ha_sum : (Nat.digits 2 a).sum = (Nat.digits 2 ma).sum + 1 := by
          rw [ha1, digits_two_mul_add_one]
        rw [ha1, hb0, show 2 * ma + 1 + 2 * mb = 2 * (ma + mb) + 1 by omega,
          digits_two_mul_add_one, digits_two_mul_add_one ma, digits_two_mul mb]
        try omega
      · have ha1 : a = 2 * ma + 1 := by omega
        have hb1 : b = 2 * mb + 1 := by omega
        have hlt : ma + (mb + 1) < N := by omega
        have hih := ih (ma + (mb + 1)) hlt ma (mb + 1) (by omega)
        have hb_sum : (Nat.digits 2 b).sum = (Nat.digits 2 mb).sum + 1 := by
          rw [hb1, digits_two_mul_add_one]
        rw [ha1, hb1, show 2 * ma + 1 + (2 * mb + 1) = 2 * (ma + mb + 1) by omega,
          digits_two_mul (ma + mb + 1), digits_two_mul_add_one ma, digits_two_mul_add_one mb]
        -- goal after rewriting: sum digits (ma+mb+1) <= sum digits ma + 1 + (sum digits mb + 1)
        have hsucc := digits_sum_succ_le (ma + mb)
        omega
  exact h N a b rfl

end PEqualNP.Outside.L_gct_127

theorem PEqualNP.Outside.L_gct_127 :
    ∀ a b : ℕ, (Nat.digits 2 (a + b)).sum ≤ (Nat.digits 2 a).sum + (Nat.digits 2 b).sum := by
  intro a b
  exact PEqualNP.Outside.L_gct_127.digits_sum_add_le a b
