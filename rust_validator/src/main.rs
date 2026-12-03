//! Číta AISP dokumenty zo stdin oddelené bajtom 0 a každý overí oficiálnou
//! knižnicou `aisp::validate`. Na stdout vypíše súhrn ako JSON.
use std::collections::BTreeMap;
use std::io::{self, BufRead, BufReader};

fn main() {
    let stdin = io::stdin();
    let mut r = BufReader::with_capacity(1 << 20, stdin.lock());
    let mut buf = Vec::new();
    let (mut n, mut valid) = (0u64, 0u64);
    let mut tiers: BTreeMap<String, u64> = BTreeMap::new();
    let mut errors: BTreeMap<String, u64> = BTreeMap::new();
    let (mut dsum, mut dmin, mut dmax) = (0f64, f64::MAX, f64::MIN);
    loop {
        buf.clear();
        let k = r.read_until(0, &mut buf).expect("stdin");
        if k == 0 { break; }
        if buf.last() == Some(&0) { buf.pop(); }
        if buf.iter().all(|b| b.is_ascii_whitespace()) { continue; }
        let doc = String::from_utf8_lossy(&buf);
        let res = aisp::validate(&doc);
        n += 1;
        if res.valid { valid += 1; }
        *tiers.entry(format!("{:?}", res.tier)).or_default() += 1;
        if let Some(e) = res.error { *errors.entry(e.to_string()).or_default() += 1; }
        let d = res.delta as f64; dsum += d; dmin = dmin.min(d); dmax = dmax.max(d);
    }
    let fmt = |m: &BTreeMap<String, u64>| m.iter().map(|(k, v)| format!("\"{}\":{}", k, v)).collect::<Vec<_>>().join(",");
    println!("{{\"dokumentov\":{},\"valid\":{},\"tier\":{{{}}},\"chyby\":{{{}}},\"delta_min\":{:.3},\"delta_avg\":{:.3},\"delta_max\":{:.3}}}",
        n, valid, fmt(&tiers), fmt(&errors), if n > 0 { dmin } else { 0.0 }, if n > 0 { dsum / n as f64 } else { 0.0 }, if n > 0 { dmax } else { 0.0 });
}
