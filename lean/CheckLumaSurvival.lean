import TSPred.LumaSurvival
open TSPred.LumaSurvival
open TSPred.ExposureShift (variance)

structure Model where
  g : Gram
  first : Int
  second : Int
  jointX : Int
  jointY : Int
  deriving Inhabited

def scalar (u v k : Int) : Bool :=
  0≤k && k≤2^24 && ((k=0 && u≤0 && 0≤v) ||
    (0<v && v*(2*k-1)≤2*4294967296*u && 2*4294967296*u≤v*(2*k+1)))

def flush (m : Array Moment) (s : Array Gram) : Array Gram := Id.run do
  let mut out:=s
  for g in [:3] do
    for k in [:11] do
      out:=out.set! g (plus out[g]! (terms m[11*g+k]!))
  return out

def main (args : List String) : IO Unit := do
  let [path]:=args | throw <| IO.userError "expected luma exposure witness"
  let input ← IO.FS.Handle.mk path .read
  let mut prices : Array (Int × Int) := #[]
  let mut models : Array Model := #[]
  let mut stats := Array.replicate 33 ({}:Moment)
  let mut sums := Array.replicate 3 (⟨0,0,0,0,0⟩:Gram)
  let mut states := Array.replicate 33 ({}:State)
  let mut learn:=false
  let mut pic : Int := -1
  let mut events:=0
  let mut sites:=0
  let mut totals:=Array.replicate 3 (0:Int)
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let some vals:=(line.trimAscii.toString.splitOn " ").mapM String.toInt? | throw <| IO.userError "parse"
    if let [1,a,b,c,u,v,d,x,y,r,t,p,q]:=vals then
      let g : Gram:=⟨a,b,c,u,v⟩
      let z : Fit:=⟨d,x,y⟩
      unless 0≤a && 0≤c && b*b≤a*c && 0<d && 0≤x && 0≤y &&
          0≤dx g z && 0≤dy g z && dx g z*x=0 && dy g z*y=0 &&
          scalar u a r && scalar v c t && rounded x d=p && rounded y d=q &&
          0≤p && 0≤q && p≤2^24 && q≤2^24 do throw <| IO.userError "invalid model certificate"
      models:=models.push ⟨g,r,t,p,q⟩
      continue
    unless vals.all (·≥0) do throw <| IO.userError "domain"
    match vals.map Int.toNat with
    | [0,u,v] => prices:=prices.push (u,v)
    | [2,train] =>
      unless models.size=3 && prices.size=512 && train<2 do throw <| IO.userError "table size"
      learn:=train=1
      pic:= -1
    | 3::poc::c::prior::x::y::w::h::pw::ph::sx::sy::ex::ey::n::a::b::mass::m1::m2::j::bit::q1::q2::q3::grid =>
      if pic≠(poc:Int) then
        pic:=poc
        sums:=flush stats sums
        stats:=Array.replicate 33 {}
        states:=Array.replicate 33 {}
      let g:=if c=1 then 0 else 1+prior
      let k:=Nat.log2 w+Nat.log2 h
      let i:=11*g+k
      let wc:=extent pw
      let hc:=extent ph
      unless (c=1 || c=2) && prior≤1 && (c≠1 || prior=0) && w≤32 && h≤32 && w*h=2^k &&
             sx=cell (min x wc) && sy=cell (min y hc) && ex=cell (min (x+w) wc) && ey=cell (min (y+h) hc) &&
             n=(ex-sx)*(ey-sy) && grid.length=n && 0<n && n≤256 && grid.all (·<256) &&
             (grid.map present).sum=a && (grid.map strong).sum=b && b≤a && a≤n &&
             i<33 && bit<2 && j<512 do throw <| IO.userError s!"spatial domain at {events}"
      let prev:=states[i]!
      let m:=models[g]!
      let qa:=(step prev j n a b m.first 0).2
      let qb:=(step prev j n a b 0 m.second).2
      let (next,qc):=step prev j n a b m.jointX m.jointY
      unless qa=q1 && qb=q2 && qc=q3 && q1<512 && q2<512 && q3<512 &&
          next.first.w=mass && next.second.w=mass && next.first.h=m1 && next.second.h=m2 do
        throw <| IO.userError s!"forecast at {events}"
      states:=states.set! i next
      if learn then
        let residual:=1024*(bit:Int)-(2*(j:Int)+1)
        stats:=stats.set! i (observe stats[i]! (density n a) (density n b) (variance j) residual)
      let cost (z : Nat):=if bit=1 then prices[z]!.2 else prices[z]!.1
      let rows:=#[q1,q2,q3]
      for k in [:3] do
        totals:=totals.set! k (totals[k]!+cost rows[k]!-cost j)
      events:=events+1
      sites:=sites+n
    | _ => throw <| IO.userError "arity"
  sums:=flush stats sums
  for g in [:3] do
    let a:=sums[g]!
    let b:=models[g]!.g
    unless a.a=b.a && a.b=b.b && a.c=b.c && a.u=b.u && a.v=b.v do throw <| IO.userError s!"training {g}"
  unless events>0 do throw <| IO.userError "no events"
  IO.println s!"events={events} sites={sites} charges={String.intercalate " " (totals.toList.map toString)}"
