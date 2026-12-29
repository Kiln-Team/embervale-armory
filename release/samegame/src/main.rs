// samegame <folder> <a> <b>: two builds of the game's data (a.kfc + a.kfc_resources, b...): every record's bytes and every content's hash, size and place, whatever order they stand in
use kfc_base::container::KFCReader;
use std::collections::BTreeMap;
fn main() {
    let v: Vec<String> = std::env::args().skip(1).collect();
    let r: Vec<KFCReader> = v[1..3].iter().map(|n| KFCReader::new(&v[0], n).expect("open")).collect();
    let (a, b) = (r[0].file(), r[1].file());
    println!("records {} {}, contents {} {}", a.resources().len(), b.resources().len(), a.contents().len(), b.contents().len());
    let c = |f: &kfc_base::container::KFCFile| f.contents().iter().map(|(k, e)| (*k, format!("{:?}", e))).collect::<BTreeMap<_, _>>();
    let (ca, cb) = (c(a), c(b));
    println!("contents the same: {}", ca == cb);
    for (k, e) in &ca { if cb.get(k) != Some(e) { println!("  content {:?} {} {:?}", k, e, cb.get(k)); } }
    for k in cb.keys() { if !ca.contains_key(k) { println!("  only in b {:?}", k); } }
    let (mut x, mut y) = (r[0].new_cursor().unwrap(), r[1].new_cursor().unwrap());
    let (mut same, mut bad, mut bytes) = (0u64, 0u64, 0u64);
    for id in a.resources().keys() {
        let (p, q) = (x.read_resource(id).expect("a"), y.read_resource(id).expect("b"));
        if p.is_some() && p == q { same += 1; bytes += p.unwrap().len() as u64; }
        else { bad += 1; println!("  record differs {:?}: {:?} {:?} bytes", id, p.map(|v| v.len()), q.map(|v| v.len())); }
    }
    let only = b.resources().keys().iter().filter(|k| !a.resources().contains_key(k)).count();
    println!("records the same: {same} ({bytes} bytes), different: {bad}, only in b: {only}");
}
