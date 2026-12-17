use lnei_bench_contract::{Disposition, validate_json};
use std::{env, fs, process};

fn main() {
    let mut args = env::args().skip(1);
    let Some(path) = args.next() else {
        eprintln!("usage: lnei-bench-contract <campaign-manifest.json>");
        process::exit(64);
    };
    if args.next().is_some() {
        eprintln!("expected exactly one manifest path");
        process::exit(64);
    }
    let input = match fs::read_to_string(&path) {
        Ok(value) => value,
        Err(error) => {
            eprintln!("cannot read manifest: {error}");
            process::exit(66);
        }
    };
    let report = match validate_json(&input) {
        Ok(result) => serde_json::json!({
            "disposition": result.disposition.as_str(),
            "reason_codes": result.reason_codes,
            "claim_ceiling": "declared_benchmark_completeness_only",
            "superiority_claim": "not_evaluated"
        }),
        Err(error) => serde_json::json!({
            "disposition": "blocked",
            "reason_codes": ["strict_json_deserialization_failed"],
            "detail": error.to_string(),
            "claim_ceiling": "declared_benchmark_completeness_only",
            "superiority_claim": "not_evaluated"
        }),
    };
    println!(
        "{}",
        serde_json::to_string_pretty(&report).expect("report serializes")
    );
    if report["disposition"].as_str() == Some(Disposition::Blocked.as_str()) {
        process::exit(1);
    }
}
