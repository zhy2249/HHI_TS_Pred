import TSPred.BorderCodec
open TSPred.BorderCodec

def main (args : List String) : IO Unit := do
  let [path]:=args | throw <| IO.userError "missing native events"
  let f ← IO.FS.Handle.mk path .read
  let mut fee : Array (Nat × Nat):=#[]
  let mut mant : Array Nat:=#[]
  let mut current : Int:= -1
  let mut s : Int:=0
  let mut windows:=0
  let mut n:=0
  let mut active:=0
  let mut changed:=0
  let mut sum : Int:=0
  repeat
    let line ← f.getLine
    if line.isEmpty then break
    let some t:=(line.trimAscii.toString.splitOn " ").mapM String.toInt? | throw <| IO.userError "parse"
    match t with
    | [0,a,b] =>
      unless fee.size<512 && 0≤a && a≤2^31 && 0≤b && b≤2^31 do throw <| IO.userError "price"
      fee:=fee.push (a.toNat,b.toNat)
    | 1::items =>
      unless items.length=128 && mant.size=0 do throw <| IO.userError "weights"
      mant:=(items.map Int.toNat).toArray
    | [2] =>
      unless mant.size=128 && fee.size=512 do throw <| IO.userError "tables"
      windows:=windows+1
      current:= -1
    | [3,poc,id,x,y,w,h,l,t,k,j,m,alternative,before,afterScore,b,q,r] =>
      unless windows>0 && 0≤poc && poc≤64 && 0≤x && x<1024 && 0≤y && y<1024 &&
          w>0 && h>0 && w*h≤1024 && -1≤l && l≤3 && -1≤t && t≤3 &&
          (l<0)=(x=0) && (t<0)=(y=0) && id=25+k && k≥0 && k≤2 && j≥0 && j<512 &&
          (b=0 || b=1) do throw <| IO.userError "invalid domain"
      if poc≠current then
        current:=poc
        s:=0
      let i:Input:=⟨142,(l+1).toNat,(t+1).toNat,k.toNat,j.toNat⟩
      let p (a : Nat) (v : Bool):=if v then fee[a]!.2 else fee[a]!.1
      let base:=i.base
      let full:=alt i
      let o:=output (fun x=>mant[x]!) s i
      let v:=decide (b=1)
      let u:=next p s i v
      let d:=(p o v:Int)-p base v
      unless before=s && m=count i.left i.top i.k && alternative=full && o=q && d=r &&
         afterScore=u && -(2^63)≤u && u<2^63 && o<512 && full<512 do
        throw <| IO.userError s!"production state mismatch at {n}"
      s:=u
      sum:=sum+d
      n:=n+1
      if full≠base then active:=active+1
      if o≠base then changed:=changed+1
    | _ => throw <| IO.userError "arity"
  unless windows>0 && n>0 do throw <| IO.userError "no events"
  IO.println s!"windows={windows} n={n} active={active} changed={changed} delta={sum}"
