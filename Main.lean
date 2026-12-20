import LUAudit
import Certificates
open LUAudit
def main : IO Unit := do
  IO.println s!"rankOK = {rankOK}"
  IO.println s!"costConverged = {costConverged}"
  IO.println s!"formulaOK = {formulaOK}"
  for m in [1,2,3] do
    IO.println s!"converter m={m} (v={10*m}): (min scaled slack, all halvings exact) = {icSlack m}"
  IO.println s!"pair games (units 1/4): Teia = {(pairTeia false, pairTeia true)}, single-run phase 2 = {(pairPhase2 false, pairPhase2 true)}"
  for (nm, ls) in [("D5", D5), ("D8", D8), ("R45", R45), ("AGvS2001", AGvS), ("Ambuhl2002", Thesis)] do
    let st := certStats ls
    IO.println s!"{nm}: (M, sum w*OFF, W) = {st}; (2M+3vW, 2(SO+vW)) at v=30 {bound st 30}, v=20 {bound st 20}, v=10 {bound st 10}"
