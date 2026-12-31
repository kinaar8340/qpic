//! Software-fact checker for four QPIC invariants.
//!
//! The formulas are the pic radial differential, the pic winding
//! `(max_depth * twist_rate) / 2π`, the scalar-first Hamilton braiding wrap,
//! and the discrete Gauss linking sum from `flux_hopf_lib` 0.3.1.
//! Geometry stays a theorem in the Python claims. This crate does not
//! promote a Model and does not re-derive the Hopf map.

const INNER_SCALE: f64 = 1.0;
const OUTER_SCALE_SQ: f64 = 3.0;
const NORMALIZE_EPS: f64 = 1e-6;
const Q_NORMALIZE_EPS: f64 = 1e-12;
const LINKING_ABS_TOL: f64 = 1e-9;

/// Mean row norm of the pic ShellCube differential.
///
/// `diff = outer * √3 - inner * 1`, then divide by `max(||diff||, 1e-6)`.
/// A zero differential returns 0, which is not the accepted norm 1.0000.
pub fn shell_norm(inner: &[Vec<f64>], outer: &[Vec<f64>]) -> f64 {
    if inner.is_empty() || inner.len() != outer.len() {
        return f64::NAN;
    }
    let mut sum = 0.0;
    for (inner_row, outer_row) in inner.iter().zip(outer.iter()) {
        if inner_row.is_empty() || inner_row.len() != outer_row.len() {
            return f64::NAN;
        }
        let mut raw = Vec::with_capacity(inner_row.len());
        let mut norm_sq = 0.0;
        for (inner_value, outer_value) in inner_row.iter().zip(outer_row.iter()) {
            if !inner_value.is_finite() || !outer_value.is_finite() {
                return f64::NAN;
            }
            let diff = outer_value * OUTER_SCALE_SQ.sqrt() - inner_value * INNER_SCALE;
            raw.push(diff);
            norm_sq += diff * diff;
        }
        let denom = norm_sq.sqrt().max(NORMALIZE_EPS);
        let mut row_sq = 0.0;
        for value in raw {
            let unit = value / denom;
            row_sq += unit * unit;
        }
        sum += row_sq.sqrt();
    }
    sum / inner.len() as f64
}

/// Pic geometric winding `(max_depth * twist_rate) / (2π)`.
///
/// With the pic defaults 56 and 12.5 this equals `350/π` as a software fact.
pub fn geometric_winding(max_depth: f64, twist_rate: f64) -> f64 {
    (max_depth * twist_rate) / (2.0 * std::f64::consts::PI)
}

/// Pic braiding phase in `[0, 1)`.
///
/// Quaternion multiply is the scalar-first Hamilton product. The curve is
/// `(N, 3)` and columns 0 and 1 are the helix positions.
pub fn braiding_phase(curve: &[Vec<f64>]) -> f64 {
    if curve.is_empty() {
        return f64::NAN;
    }
    let mut total = 0.0;
    for row in curve {
        if row.len() < 2 || !row[0].is_finite() || !row[1].is_finite() {
            return f64::NAN;
        }
        let q = q_normalize([row[0].cos(), row[0].sin(), 0.0, row[1].sin()]);
        let link = q_mult(q, q_mult(q, q_conj(q)));
        if !link[3].is_finite() {
            return f64::NAN;
        }
        total += link[3];
    }
    let phase = total / curve.len() as f64;
    if !phase.is_finite() {
        return f64::NAN;
    }
    // `phase + 1` sits in `[0, 2]` for a mean of a unit-quaternion component.
    // The result is a point on the circle: 0 and 1 are the same phase.
    (phase + 1.0).rem_euclid(1.0)
}

/// True when the discrete Gauss linking integral matches `recorded` within `1e-9`.
pub fn linking_ok(curve_a: &[Vec<f64>], curve_b: &[Vec<f64>], recorded: f64) -> bool {
    let value = linking_number_pair(curve_a, curve_b);
    value.is_finite() && recorded.is_finite() && (value - recorded).abs() <= LINKING_ABS_TOL
}

fn linking_number_pair(curve_a: &[Vec<f64>], curve_b: &[Vec<f64>]) -> f64 {
    if curve_a.is_empty() || curve_b.is_empty() {
        return f64::NAN;
    }
    let mut total = 0.0;
    for i in 0..curve_a.len() {
        let Some(r1) = xyz(&curve_a[i]) else {
            return f64::NAN;
        };
        let Some(r2) = xyz(&curve_a[(i + 1) % curve_a.len()]) else {
            return f64::NAN;
        };
        let dr1 = sub(r2, r1);
        for j in 0..curve_b.len() {
            let Some(s1) = xyz(&curve_b[j]) else {
                return f64::NAN;
            };
            let Some(s2) = xyz(&curve_b[(j + 1) % curve_b.len()]) else {
                return f64::NAN;
            };
            let dr2 = sub(s2, s1);
            let r12 = sub(s1, r1);
            let denom = norm(r12).powi(3) + 1e-12;
            total += dot(r12, cross(dr1, dr2)) / denom;
        }
    }
    total / (4.0 * std::f64::consts::PI)
}

fn q_mult(left: [f64; 4], right: [f64; 4]) -> [f64; 4] {
    let (w1, x1, y1, z1) = (left[0], left[1], left[2], left[3]);
    let (w2, x2, y2, z2) = (right[0], right[1], right[2], right[3]);
    [
        w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2,
        w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2,
        w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
        w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2,
    ]
}

fn q_conj(q: [f64; 4]) -> [f64; 4] {
    [q[0], -q[1], -q[2], -q[3]]
}

fn q_normalize(q: [f64; 4]) -> [f64; 4] {
    let n = (q[0] * q[0] + q[1] * q[1] + q[2] * q[2] + q[3] * q[3]).sqrt();
    if n < Q_NORMALIZE_EPS {
        return [1.0, 0.0, 0.0, 0.0];
    }
    let scale = n.max(Q_NORMALIZE_EPS);
    [q[0] / scale, q[1] / scale, q[2] / scale, q[3] / scale]
}

fn xyz(row: &[f64]) -> Option<[f64; 3]> {
    if row.len() < 3 || !row[0].is_finite() || !row[1].is_finite() || !row[2].is_finite() {
        return None;
    }
    Some([row[0], row[1], row[2]])
}

fn sub(left: [f64; 3], right: [f64; 3]) -> [f64; 3] {
    [left[0] - right[0], left[1] - right[1], left[2] - right[2]]
}

fn dot(left: [f64; 3], right: [f64; 3]) -> f64 {
    left[0] * right[0] + left[1] * right[1] + left[2] * right[2]
}

fn cross(left: [f64; 3], right: [f64; 3]) -> [f64; 3] {
    [
        left[1] * right[2] - left[2] * right[1],
        left[2] * right[0] - left[0] * right[2],
        left[0] * right[1] - left[1] * right[0],
    ]
}

fn norm(value: [f64; 3]) -> f64 {
    dot(value, value).sqrt()
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::Value;
    use std::path::PathBuf;

    const SHELL_TOL: f64 = 5e-5;
    const VALUE_TOL: f64 = 1e-9;

    /// Distance on the phase circle, where 0 and 1 are the same point.
    fn circular_delta(left: f64, right: f64) -> f64 {
        let delta = (left - right).abs() % 1.0;
        delta.min(1.0 - delta)
    }

    fn read_fixture(name: &str) -> Value {
        let path = PathBuf::from(env!("CARGO_MANIFEST_DIR"))
            .join("fixtures")
            .join(name);
        let text = std::fs::read_to_string(&path).unwrap_or_else(|err| {
            panic!("failed to read {}: {err}", path.display())
        });
        serde_json::from_str(&text).unwrap()
    }

    fn matrix(value: &Value) -> Vec<Vec<f64>> {
        value
            .as_array()
            .unwrap()
            .iter()
            .map(|row| {
                row.as_array()
                    .unwrap()
                    .iter()
                    .map(|number| number.as_f64().unwrap())
                    .collect()
            })
            .collect()
    }

    #[test]
    fn cone_matches_python_reference() {
        let fixture = read_fixture("cone_invariants_v1.json");
        assert_eq!(fixture["flux_hopf_lib"], "0.3.1");

        let winding = &fixture["winding"];
        let computed = geometric_winding(
            winding["max_depth"].as_f64().unwrap(),
            winding["twist_rate"].as_f64().unwrap(),
        );
        assert!((computed - winding["value"].as_f64().unwrap()).abs() < VALUE_TOL);
        assert!((computed - winding["wg_from_base_350"].as_f64().unwrap()).abs() < VALUE_TOL);

        let two = &fixture["two_row_shell"];
        let two_norm = shell_norm(&matrix(&two["inner"]), &matrix(&two["outer"]));
        assert!((two_norm - two["shell_norm"].as_f64().unwrap()).abs() < VALUE_TOL);
        assert!((two_norm - 1.0).abs() < SHELL_TOL);

        let blocks = fixture["blocks"].as_array().unwrap();
        assert_eq!(blocks.len(), 3);
        for (index, block) in blocks.iter().enumerate() {
            let norm = shell_norm(&matrix(&block["inner"]), &matrix(&block["outer"]));
            assert!((norm - block["shell_norm"].as_f64().unwrap()).abs() < VALUE_TOL);
            assert!((norm - 1.0).abs() < SHELL_TOL);
            let curve = matrix(&block["curve"]);
            let phase = braiding_phase(&curve);
            let expected = block["braiding_phase"].as_f64().unwrap();
            assert!(
                circular_delta(phase, expected) < VALUE_TOL,
                "block {index} phase {phase} expected {expected}"
            );
            if index == 0 {
                assert!(block["linking"].is_null());
            } else {
                let prior = matrix(&blocks[index - 1]["curve"]);
                let recorded = block["linking"].as_f64().unwrap();
                assert!(linking_ok(&prior, &curve, recorded));
            }
        }
    }

    #[test]
    fn zero_shell_and_discontinuous_winding_fail() {
        let fixture = read_fixture("cone_invariants_v1.json");
        let zero = &fixture["zero_shell"];
        let zero_norm = shell_norm(&matrix(&zero["inner"]), &matrix(&zero["outer"]));
        assert!((zero_norm - zero["shell_norm"].as_f64().unwrap()).abs() < VALUE_TOL);
        assert!((zero_norm - 1.0).abs() >= SHELL_TOL);

        let broken = &fixture["broken_winding"];
        let broken_value = geometric_winding(
            broken["max_depth"].as_f64().unwrap(),
            broken["twist_rate"].as_f64().unwrap(),
        );
        let accepted = fixture["winding"]["value"].as_f64().unwrap();
        assert!((broken_value - broken["value"].as_f64().unwrap()).abs() < VALUE_TOL);
        assert!((broken_value - accepted).abs() > VALUE_TOL);
    }

    #[test]
    fn hurwitz_and_hopf_fixtures_are_the_0_3_1_golden_files() {
        let hurwitz = read_fixture("hurwitz_units_v1.json");
        let units = hurwitz["units"].as_array().unwrap();
        assert_eq!(units.len(), 24);
        assert!(units.iter().any(|unit| {
            let row = matrix(&Value::Array(vec![unit.clone()]));
            row[0] == vec![1.0, 0.0, 0.0, 0.0]
        }));

        let hopf = read_fixture("hopf_hurwitz_v1.json");
        let points = hopf["points"].as_array().unwrap();
        assert_eq!(points.len(), 24);
        for point in points {
            assert_eq!(point["q"].as_array().unwrap().len(), 4);
            assert_eq!(point["y"].as_array().unwrap().len(), 3);
        }
    }
}
