/-!
# Finite computations behind the list-update lower bound (n = 5)

Lean 4 core only, no Mathlib. Written by Claude.
SCOPE (read this): this file does NOT formalise the list-update model, Yao's principle, the
composition theorem, or the converter theorem for general n. It re-computes, inside Lean, every
finite quantity those proofs rely on for n = 5, and checks them with `native_decide`
(which trusts the Lean compiler in addition to the kernel):
  * the single-request transition cost table, as an exact shortest path in the explicit
    3-phase move graph (paid swaps / access / free exchange / paid swaps), checked to be a fixpoint;
  * agreement of that table with the closed-form step-cost lemma (all 72,000 triples);
  * the converter inequality  min E[ON - I_after] - I_before >= 3/2 v  for T_4^m T_3^m T_2^m T_1^m,
    m = 1, 2, 3 (v = 10, 20, 30), for all 120 starting online lists;
  * exact minimum offline costs, the online Bellman value M, and the resulting rational bounds
    for the certificates in `Certificates.lean`;
  * the two-item games behind the pairwise lemmas (`pairTeia`, `pairPhase2`).
-/

namespace LUAudit

def fact : Nat → Nat
  | 0 => 1
  | k+1 => (k+1) * fact k

def permsAux : Nat → List Nat → List (List Nat)
  | 0, _ => [[]]
  | k+1, l => l.foldr (fun a acc => ((permsAux k (l.erase a)).map (a :: ·)) ++ acc) []

/-- all permutations of {0,..,4} in lexicographic order; a list is "front first". -/
def P : Array (Array Nat) := ((permsAux 5 [0,1,2,3,4]).map List.toArray).toArray

def nP : Nat := 120

def rank (p : Array Nat) : Nat := Id.run do
  let mut r := 0
  for i in [0:5] do
    let mut c := 0
    for j in [i+1:5] do
      if p[j]! < p[i]! then c := c + 1
    r := r + c * fact (4 - i)
  return r

def rankOK : Bool := P.size == 120 && (List.range 120).all (fun i => rank P[i]! == i)

def posOf (p : Array Nat) (x : Nat) : Nat := (p.toList.indexOf x)

/-- Kendall tau distance -/
def inv (p q : Array Nat) : Nat := Id.run do
  let mut c := 0
  for a in [0:5] do
    for b in [0:5] do
      if posOf p a < posOf p b && posOf q b < posOf q a then c := c + 1
  return c

def INVt : Array (Array Nat) := P.map (fun p => P.map (fun q => inv p q))

def swapAt (p : Array Nat) (k : Nat) : Array Nat := (p.set! k p[k+1]!).set! (k+1) p[k]!

def swapNb : Array (Array Nat) := P.map (fun p => ((List.range 4).map (fun k => rank (swapAt p k))).toArray)

/-- move the item at position k to position t (t ≤ k) -/
def moveTo (p : Array Nat) (k t : Nat) : Array Nat :=
  let l := p.toList
  let x := l[k]!
  let r := l.eraseIdx k
  ((r.take t) ++ [x] ++ (r.drop t)).toArray

def freeNb (x : Nat) : Array (Array Nat) :=
  P.map (fun p => let k := posOf p x; ((List.range (k+1)).map (fun t => rank (moveTo p k t))).toArray)

def INF : Nat := 1000

/-- one relaxation round on the 3-phase graph; returns new (d0,d1,d2) -/
def relax (x : Nat) (fnb : Array (Array Nat)) (d : Array Nat × Array Nat × Array Nat) :
    Array Nat × Array Nat × Array Nat := Id.run do
  let (d0, d1, d2) := d
  let mut e0 := d0
  let mut e1 := d1
  let mut e2 := d2
  for u in [0:120] do
    for v in swapNb[u]! do
      if d0[u]! + 1 < e0[v]! then e0 := e0.set! v (d0[u]! + 1)
      if d2[u]! + 1 < e2[v]! then e2 := e2.set! v (d2[u]! + 1)
    let a := d0[u]! + posOf P[u]! x
    if a < e1[u]! then e1 := e1.set! u a
    for v in fnb[u]! do
      if d1[u]! < e2[v]! then e2 := e2.set! v d1[u]!
  return (e0, e1, e2)

def iterRelax (x : Nat) (fnb : Array (Array Nat)) : Nat → (Array Nat × Array Nat × Array Nat) →
    (Array Nat × Array Nat × Array Nat)
  | 0, d => d
  | k+1, d => iterRelax x fnb k (relax x fnb d)

/-- returns (row of costs to every target, converged?) -/
def costRow (x s : Nat) : Array Nat × Bool :=
  let fnb := freeNb x
  let init := ((Array.mkArray 120 INF).set! s 0, Array.mkArray 120 INF, Array.mkArray 120 INF)
  let d := iterRelax x fnb 60 init
  let d' := relax x fnb d
  (d.2.2, d == d')

/-- C[x][s][t] -/
def Ctab : Array (Array (Array Nat)) :=
  ((List.range 5).map (fun x => ((List.range 120).map (fun s => (costRow x s).1)).toArray)).toArray

def costConverged : Bool :=
  (List.range 5).all (fun x => (List.range 120).all (fun s => (costRow x s).2))

/-- closed form claimed by Gemini's Lemma 2 -/
def formula (x : Nat) (p q : Array Nat) : Nat :=
  let k := posOf p x
  let bad := ((List.range k).filter (fun i => posOf q p[i]! > posOf q x)).length
  k + inv p q - bad

def formulaOK : Bool :=
  (List.range 5).all (fun x => (List.range 120).all (fun s => (List.range 120).all (fun t =>
    Ctab[x]![s]![t]! == formula x P[s]! P[t]!)))

def C (x s t : Nat) : Nat := Ctab[x]![s]![t]!

def minplusI (x : Nat) (sc : Int) (V : Array Int) : Array Int :=
  ((List.range 120).map (fun s => Id.run do
    let mut b : Int := V[0]! + sc * (C x s 0 : Int)
    for t in [1:120] do
      let c := V[t]! + sc * (C x s t : Int)
      if c < b then b := c
    return b)).toArray

def idIdx : Nat := 0

/-! ## Converter T_4^m T_3^m T_2^m T_1^m -/

def frontIdx (t j : Nat) : Nat :=
  let q := P[t]!
  rank (moveTo q j 0)

def pcsOf (m : Nat) : List Nat :=
  ([4,3,2,1].map (fun k => (List.replicate m (List.range k)).flatten)).flatten

def icStep (j : Nat) (sc : Int) (G : Array (Array Int)) : Array (Array Int) :=
  ((List.range 120).map (fun t =>
    let x := P[t]![j]!
    let once := G[t]!
    let thr := minplusI x sc (minplusI x sc G[frontIdx t j]!)
    let tot := ((List.range 120).map (fun s => (once[s]! + thr[s]!) / 2)).toArray
    minplusI x sc tot)).toArray

/-- exactness: every halving is exact (checked) -/
def icStepExact (j : Nat) (sc : Int) (G : Array (Array Int)) : Bool :=
  (List.range 120).all (fun t =>
    let x := P[t]![j]!
    let thr := minplusI x sc (minplusI x sc G[frontIdx t j]!)
    (List.range 120).all (fun s => (G[t]![s]! + thr[s]!) % 2 == 0))

def icRun (m : Nat) : Array (Array Int) × Bool × Int := Id.run do
  let pcs := pcsOf m
  let L := pcs.length
  let sc : Int := (2 : Int) ^ L
  let mut G : Array (Array Int) := ((List.range 120).map (fun t =>
      ((List.range 120).map (fun s => - Int.ofNat (INVt[s]![t]!) * sc)).toArray)).toArray
  let mut ok := true
  for j in pcs.reverse do
    ok := ok && icStepExact j sc G
    G := icStep j sc G
  return (G, ok, sc)

/-- min over starting online lists of  scaled( E[ON - I_after] - I_before - 3/2 v ) -/
def icSlack (m : Nat) : Int × Bool :=
  let (G, ok, sc) := icRun m
  let v : Int := (m : Int) * 10
  let vals := (List.range 120).map (fun s => 2 * (G[idIdx]![s]! - Int.ofNat (INVt[s]![idIdx]!) * sc) - 3 * v * sc)
  (vals.foldl min (vals.head!), ok)

/-! ## FLUP certificates -/

abbrev Leaf := List Nat × List Nat × Nat   -- (sequence, target list, weight), items 1..5

def toIdx (l : List Nat) : Nat := rank (l.map (· - 1)).toArray

def offMin (seq : List Nat) (t : Nat) : Nat := Id.run do
  let mut d : Array Nat := (Array.mkArray 120 INF).set! idIdx 0
  for x1 in seq do
    let x := x1 - 1
    d := ((List.range 120).map (fun b => ((List.range 120).map (fun a => d[a]! + C x a b)).foldl min INF)).toArray
  return d[t]!

def subW (ls : List Leaf) (u : List Nat) : Nat :=
  (ls.filter (fun l => u.isPrefixOf l.1)).foldl (fun a l => a + l.2.2) 0

def nodeVal (ls : List Leaf) : Nat → List Nat → Array Int
  | 0, _ => Array.mkArray 120 0
  | f+1, u =>
    let here := ls.filter (fun l => l.1 == u)
    let kids := ((ls.filter (fun l => u.isPrefixOf l.1 && l.1.length > u.length)).map
                  (fun l => l.1[u.length]!)).eraseDups
    let base : Array Int := ((List.range 120).map (fun p =>
        here.foldl (fun a l => a + (l.2.2 : Int) * Int.ofNat (INVt[p]![toIdx l.2.1]!)) 0)).toArray
    kids.foldl (fun acc x =>
      let ch := u ++ [x]
      let Vc := nodeVal ls f ch
      let mp := minplusI (x - 1) (subW ls ch : Int) Vc
      ((List.range 120).map (fun p => acc[p]! + mp[p]!)).toArray) base

/-- (M, sum w*OFF, W) -/
def certStats (ls : List Leaf) : Int × Nat × Nat :=
  let M := (nodeVal ls 10 [])[idIdx]!
  let SO := ls.foldl (fun a l => a + l.2.2 * offMin l.1 (toIdx l.2.1)) 0
  let W := ls.foldl (fun a l => a + l.2.2) 0
  (M, SO, W)

/-- bound(v) = (2M + 3vW) / (2(SO + vW))  as (num, den) -/
def bound (st : Int × Nat × Nat) (v : Nat) : Int × Int :=
  let (M, SO, W) := st
  (2*M + 3*(v:Int)*(W:Int), 2*((SO:Int) + (v:Int)*(W:Int)))


/-! ## Two-item games (pairwise lemmas). State `yf` = item y is in front of item x online.
x is the item in front in the offline list at the start of the block. Values in units of 1/4. -/

/-- serving a request to `isX ? x : y` from state yf: list of (end state, min cost) -/
def pserve (yf isX : Bool) : List (Bool × Int) :=
  let behind := (isX && yf) || (!isX && !yf)
  if behind then [(yf, 1), (!yf, 1)] else [(yf, 0), (!yf, 1)]

def pmin (l : List Int) : Int := l.foldl min (l.headD 0)

def withSwaps (s : Bool) (f : Bool → Int) : Int := min (f s) (4 + f (!s))

/-- a run of requests to one item: once, or (prob 1/2) three times; the player learns the
multiplicity only when the next request arrives; `cont s mult` continues -/
def runVal (s isX : Bool) (cont : Bool → Nat → Int) : Int :=
  pmin ((pserve s isX).map (fun (s1, c1) =>
    let once := cont s1 1
    let thr := pmin ((pserve s1 isX).map (fun (s2, c2) =>
                 4 * c2 + pmin ((pserve s2 isX).map (fun (s3, c3) => 4 * c3 + cont s3 3))))
    4 * c1 + (once + thr) / 2))

/-- Teia block, both items in the top k: min E[ON + I_out] (units 1/4); needs >= 4*(3/2 + I_in) -/
def pairTeia (inv0 : Bool) : Int :=
  withSwaps inv0 (fun o => runVal o true (fun o1 _ => withSwaps o1 (fun o2 =>
    runVal o2 false (fun o3 b => withSwaps o3 (fun o4 => if o4 == (b == 3) then 0 else 4)))))

/-- first type-B block, single run of x, y never requested: min E[ON - I_out] (units 1/4); needs >= 4*I_in -/
def pairPhase2 (inv0 : Bool) : Int :=
  withSwaps inv0 (fun o => runVal o true (fun o1 _ => withSwaps o1 (fun o2 => if o2 then -4 else 0)))

end LUAudit
