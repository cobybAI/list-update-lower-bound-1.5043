import LUAudit
import Certificates
/-! Finite facts, checked with `native_decide` (compiled code: `precompileModules := true`).
These certify computations only. They are NOT a formalisation of the list-update game, Yao's principle,
the composition theorem, or the converter theorem for general n (see docs/LIMITATIONS.md). -/
namespace LUAudit

theorem rank_ok : rankOK = true := by native_decide
/-- the transition-cost table is the exact shortest-path fixpoint of the explicit move graph -/
theorem cost_table_is_exact_fixpoint : costConverged = true := by native_decide
/-- Lemma (single-step cost identity), all 72,000 triples for n = 5 -/
theorem step_cost_lemma_n5 : formulaOK = true := by native_decide

/-- converter inequality  min E[ON - I_after] - I_before - 3/2 v = 0  (so ≥ 0), exact halvings,
    for T_4^m T_3^m T_2^m T_1^m, all 120 starting online lists -/
theorem converter_single_run_v10 : icSlack 1 = (0, true) := by native_decide
theorem converter_double_run_v20 : icSlack 2 = (0, true) := by native_decide
theorem converter_triple_run_v30 : icSlack 3 = (0, true) := by native_decide

/-- pairwise lemmas (units of 1/4): Teia block needs 6 / 10; single-run first B block needs 0 / 4 -/
theorem pair_teia : (pairTeia false, pairTeia true) = (6, 10) := by native_decide
theorem pair_phase2_single_run : (pairPhase2 false, pairPhase2 true) = (0, 4) := by native_decide

/-- published offline costs of the baselines are exact minima -/
theorem agvs_off : AGvS.map (fun l => offMin l.1 (toIdx l.2.1)) = AGvS_publishedOFF := by native_decide
theorem thesis_off : Thesis.map (fun l => offMin l.1 (toIdx l.2.1)) = Thesis_publishedOFF := by native_decide

theorem D5_stats : certStats D5 = (1835, 1216, 164) := by native_decide
theorem D8_stats : certStats D8 = (4153318, 2750312, 362479) := by native_decide
theorem R45_stats : certStats R45 = (113718597, 75299961, 10000001) := by native_decide

/-! exact fractions: (2M + 3vW) * den = num * 2(SO + vW) -/
theorem main_bound_R45_v10 : (bound (certStats R45) 10).1 * 175299971 = 263718612 * (bound (certStats R45) 10).2 := by native_decide
theorem R45_v20 : (bound (certStats R45) 20).1 * 275299981 = 413718627 * (bound (certStats R45) 20).2 := by native_decide
theorem D8_v20 : (bound (certStats D8) 20).1 * 2499973 = 3756922 * (bound (certStats D8) 20).2 := by native_decide
theorem D8_v30 : (bound (certStats D8) 30).1 * 13624682 = 20464873 * (bound (certStats D8) 30).2 := by native_decide
theorem D8_v10 : (bound (certStats D8) 10).1 * 6375102 = 9590503 * (bound (certStats D8) 10).2 := by native_decide
theorem D5_v20 : (bound (certStats D5) 20).1 * 4496 = 6755 * (bound (certStats D5) 20).2 := by native_decide
theorem D5_v30 : (bound (certStats D5) 30).1 * 6136 = 9215 * (bound (certStats D5) 30).2 := by native_decide
theorem baseline_AGvS_v30 : (bound (certStats AGvS) 30).1 * 1184 = 1777 * (bound (certStats AGvS) 30).2 := by native_decide
theorem baseline_Thesis_v20 : (bound (certStats Thesis) 20).1 * 864 = 1297 * (bound (certStats Thesis) 20).2 := by native_decide
/-- the main bound exceeds the previous record 1297/864 -/
theorem main_beats_record : (263718612 : Int) * 864 > 1297 * 175299971 := by native_decide

end LUAudit
