use lnei_policy_oracle::{evaluate, fixtures, Disposition};

fn main() {
    let cases = fixtures();
    let mut passed = 0usize;
    let mut mismatches = 0usize;
    let mut blocked = 0usize;
    let mut unknown = 0usize;
    let mut eligible = 0usize;

    for case in &cases {
        let result = evaluate(&case.profile);
        if result.disposition == case.expected {
            passed += 1;
        } else {
            mismatches += 1;
            eprintln!(
                "{} expected={} actual={} reasons={:?}",
                case.id,
                case.expected.as_str(),
                result.disposition.as_str(),
                result.reason_codes
            );
        }
        match result.disposition {
            Disposition::Blocked => blocked += 1,
            Disposition::Unknown => unknown += 1,
            Disposition::EligibleForProfessionalReview => eligible += 1,
        }
    }

    println!(
        "{{\"passed\":{},\"case_count\":{},\"mismatched_cases\":{},\"blocked\":{},\"unknown\":{},\"eligible_for_professional_review\":{},\"claim_ceiling\":\"synthetic_policy_only\"}}",
        mismatches == 0,
        cases.len(),
        mismatches,
        blocked,
        unknown,
        eligible
    );

    if mismatches != 0 || passed != cases.len() {
        std::process::exit(1);
    }
}
