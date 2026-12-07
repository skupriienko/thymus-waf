#![forbid(unsafe_code)]

use std::collections::{BTreeMap, BTreeSet};

use crate::json::JsonValue;

pub mod json {
    use std::collections::BTreeMap;

    #[derive(Debug, Clone, PartialEq)]
    pub enum JsonValue {
        Null,
        Bool(bool),
        Int(i64),
        Float(f64),
        Str(String),
        Array(Vec<JsonValue>),
        Object(BTreeMap<String, JsonValue>),
    }

    impl JsonValue {
        pub fn as_str(&self) -> Option<&str> {
            match self {
                JsonValue::Str(s) => Some(s.as_str()),
                _ => None,
            }
        }

        pub fn as_bool(&self) -> Option<bool> {
            match self {
                JsonValue::Bool(b) => Some(*b),
                _ => None,
            }
        }

        pub fn as_f64(&self) -> Option<f64> {
            match self {
                JsonValue::Float(f) => Some(*f),
                JsonValue::Int(i) => Some(*i as f64),
                _ => None,
            }
        }

        pub fn as_i64(&self) -> Option<i64> {
            match self {
                JsonValue::Int(i) => Some(*i),
                JsonValue::Float(f) if f.is_finite() && f.fract() == 0.0 => Some(*f as i64),
                _ => None,
            }
        }

        pub fn as_array(&self) -> Option<&[JsonValue]> {
            match self {
                JsonValue::Array(a) => Some(a.as_slice()),
                _ => None,
            }
        }

        pub fn as_object(&self) -> Option<&BTreeMap<String, JsonValue>> {
            match self {
                JsonValue::Object(m) => Some(m),
                _ => None,
            }
        }

        pub fn to_json_string(&self) -> String {
            let mut out = String::new();
            self.write_json(&mut out);
            out
        }

        fn write_json(&self, out: &mut String) {
            match self {
                JsonValue::Null => out.push_str("null"),
                JsonValue::Bool(b) => out.push_str(if *b { "true" } else { "false" }),
                JsonValue::Int(i) => out.push_str(&format!("{i}")),
                JsonValue::Float(n) => {
                    if !n.is_finite() {
                        out.push_str("null");
                    } else if *n == 0.0 {
                        out.push_str("0.0");
                    } else {
                        let s = format!("{n}");
                        out.push_str(&s);
                        if !s.contains('.') && !s.contains('e') && !s.contains('E') {
                            out.push_str(".0");
                        }
                    }
                }
                JsonValue::Str(s) => write_escaped_str(s, out),
                JsonValue::Array(arr) => {
                    out.push('[');
                    for (i, item) in arr.iter().enumerate() {
                        if i > 0 {
                            out.push(',');
                        }
                        item.write_json(out);
                    }
                    out.push(']');
                }
                JsonValue::Object(map) => {
                    out.push('{');
                    for (i, (k, v)) in map.iter().enumerate() {
                        if i > 0 {
                            out.push(',');
                        }
                        write_escaped_str(k, out);
                        out.push(':');
                        v.write_json(out);
                    }
                    out.push('}');
                }
            }
        }
    }

    fn write_escaped_str(s: &str, out: &mut String) {
        out.push('"');
        for ch in s.chars() {
            match ch {
                '"' => out.push_str("\\\""),
                '\\' => out.push_str("\\\\"),
                '\n' => out.push_str("\\n"),
                '\r' => out.push_str("\\r"),
                '\t' => out.push_str("\\t"),
                c if (c as u32) < 0x20 => {
                    out.push_str(&format!("\\u{:04x}", c as u32));
                }
                c => out.push(c),
            }
        }
        out.push('"');
    }

    struct Parser<'a> {
        bytes: &'a [u8],
        pos: usize,
    }

    impl<'a> Parser<'a> {
        fn new(src: &'a str) -> Self {
            Self {
                bytes: src.as_bytes(),
                pos: 0,
            }
        }

        fn skip_ws(&mut self) {
            while self.pos < self.bytes.len() && self.bytes[self.pos].is_ascii_whitespace() {
                self.pos += 1;
            }
        }

        fn peek(&mut self) -> Option<u8> {
            self.skip_ws();
            self.bytes.get(self.pos).copied()
        }

        fn parse_value(&mut self) -> Result<JsonValue, String> {
            match self.peek() {
                Some(b'n') => self.parse_null(),
                Some(b't') | Some(b'f') => self.parse_bool(),
                Some(b'"') => self.parse_string().map(JsonValue::Str),
                Some(b'[') => self.parse_array(),
                Some(b'{') => self.parse_object(),
                Some(b'-') | Some(b'0'..=b'9') => self.parse_number(),
                Some(ch) => Err(format!("Unexpected byte '{}' at {}", ch as char, self.pos)),
                None => Err("Unexpected end of JSON input".to_string()),
            }
        }

        fn parse_null(&mut self) -> Result<JsonValue, String> {
            if self.bytes[self.pos..].starts_with(b"null") {
                self.pos += 4;
                Ok(JsonValue::Null)
            } else {
                Err("Invalid null literal".to_string())
            }
        }

        fn parse_bool(&mut self) -> Result<JsonValue, String> {
            if self.bytes[self.pos..].starts_with(b"true") {
                self.pos += 4;
                Ok(JsonValue::Bool(true))
            } else if self.bytes[self.pos..].starts_with(b"false") {
                self.pos += 5;
                Ok(JsonValue::Bool(false))
            } else {
                Err("Invalid boolean literal".to_string())
            }
        }

        fn parse_string(&mut self) -> Result<String, String> {
            if self.bytes.get(self.pos) != Some(&b'"') {
                return Err("Expected '\"'".to_string());
            }
            self.pos += 1;
            let mut out = String::new();
            while self.pos < self.bytes.len() {
                let b = self.bytes[self.pos];
                if b == b'"' {
                    self.pos += 1;
                    return Ok(out);
                }
                if b == b'\\' {
                    self.pos += 1;
                    let esc = *self
                        .bytes
                        .get(self.pos)
                        .ok_or_else(|| "Unterminated escape".to_string())?;
                    self.pos += 1;
                    match esc {
                        b'"' => out.push('"'),
                        b'\\' => out.push('\\'),
                        b'/' => out.push('/'),
                        b'b' => out.push('\u{0008}'),
                        b'f' => out.push('\u{000C}'),
                        b'n' => out.push('\n'),
                        b'r' => out.push('\r'),
                        b't' => out.push('\t'),
                        b'u' => {
                            if self.pos + 4 > self.bytes.len() {
                                return Err("Invalid \\u escape".to_string());
                            }
                            let hex = std::str::from_utf8(&self.bytes[self.pos..self.pos + 4])
                                .map_err(|_| "Invalid UTF-8 in \\u escape".to_string())?;
                            let code = u32::from_str_radix(hex, 16)
                                .map_err(|_| "Invalid hex in \\u escape".to_string())?;
                            self.pos += 4;
                            if (0xD800..=0xDBFF).contains(&code) {
                                if self.pos + 6 <= self.bytes.len()
                                    && &self.bytes[self.pos..self.pos + 2] == b"\\u"
                                {
                                    let low_hex = std::str::from_utf8(
                                        &self.bytes[self.pos + 2..self.pos + 6],
                                    )
                                    .map_err(|_| "Invalid UTF-8 in surrogate".to_string())?;
                                    let low = u32::from_str_radix(low_hex, 16)
                                        .map_err(|_| "Invalid hex in surrogate".to_string())?;
                                    if (0xDC00..=0xDFFF).contains(&low) {
                                        self.pos += 6;
                                        let combined =
                                            0x10000 + (((code - 0xD800) << 10) | (low - 0xDC00));
                                        let ch = char::from_u32(combined)
                                            .ok_or_else(|| "Invalid surrogate pair".to_string())?;
                                        out.push(ch);
                                        continue;
                                    }
                                }
                                return Err("Unpaired high surrogate".to_string());
                            }
                            let ch = char::from_u32(code)
                                .ok_or_else(|| "Invalid codepoint".to_string())?;
                            out.push(ch);
                        }
                        other => return Err(format!("Invalid escape \\{}", other as char)),
                    }
                } else {
                    let rest = std::str::from_utf8(&self.bytes[self.pos..])
                        .map_err(|_| "Invalid UTF-8 in string".to_string())?;
                    let ch = rest.chars().next().ok_or_else(|| "EOF".to_string())?;
                    out.push(ch);
                    self.pos += ch.len_utf8();
                }
            }
            Err("Unterminated string".to_string())
        }

        fn parse_number(&mut self) -> Result<JsonValue, String> {
            let start = self.pos;
            if self.bytes.get(self.pos) == Some(&b'-') {
                self.pos += 1;
            }
            let mut is_float = false;
            while self.pos < self.bytes.len() && self.bytes[self.pos].is_ascii_digit() {
                self.pos += 1;
            }
            if self.bytes.get(self.pos) == Some(&b'.') {
                is_float = true;
                self.pos += 1;
                while self.pos < self.bytes.len() && self.bytes[self.pos].is_ascii_digit() {
                    self.pos += 1;
                }
            }
            if matches!(self.bytes.get(self.pos), Some(b'e') | Some(b'E')) {
                is_float = true;
                self.pos += 1;
                if matches!(self.bytes.get(self.pos), Some(b'+') | Some(b'-')) {
                    self.pos += 1;
                }
                while self.pos < self.bytes.len() && self.bytes[self.pos].is_ascii_digit() {
                    self.pos += 1;
                }
            }
            let s = std::str::from_utf8(&self.bytes[start..self.pos])
                .map_err(|_| "Invalid UTF-8 in number".to_string())?;
            if is_float {
                let f: f64 = s.parse().map_err(|_| format!("Invalid float: {s}"))?;
                Ok(JsonValue::Float(f))
            } else if let Ok(i) = s.parse::<i64>() {
                Ok(JsonValue::Int(i))
            } else {
                let f: f64 = s.parse().map_err(|_| format!("Invalid number: {s}"))?;
                Ok(JsonValue::Float(f))
            }
        }

        fn parse_array(&mut self) -> Result<JsonValue, String> {
            self.pos += 1;
            let mut items = Vec::new();
            if self.peek() == Some(b']') {
                self.pos += 1;
                return Ok(JsonValue::Array(items));
            }
            loop {
                items.push(self.parse_value()?);
                match self.peek() {
                    Some(b',') => self.pos += 1,
                    Some(b']') => {
                        self.pos += 1;
                        return Ok(JsonValue::Array(items));
                    }
                    _ => return Err("Expected ',' or ']' in array".to_string()),
                }
            }
        }

        fn parse_object(&mut self) -> Result<JsonValue, String> {
            self.pos += 1;
            let mut map = BTreeMap::new();
            if self.peek() == Some(b'}') {
                self.pos += 1;
                return Ok(JsonValue::Object(map));
            }
            loop {
                if self.peek() != Some(b'"') {
                    return Err("Expected string key in object".to_string());
                }
                let key = self.parse_string()?;
                if self.peek() != Some(b':') {
                    return Err("Expected ':' after object key".to_string());
                }
                self.pos += 1;
                let val = self.parse_value()?;
                map.insert(key, val);
                match self.peek() {
                    Some(b',') => self.pos += 1,
                    Some(b'}') => {
                        self.pos += 1;
                        return Ok(JsonValue::Object(map));
                    }
                    _ => return Err("Expected ',' or '}' in object".to_string()),
                }
            }
        }
    }

    pub fn parse_json(src: &str) -> Result<JsonValue, String> {
        let mut p = Parser::new(src);
        let val = p.parse_value()?;
        p.skip_ws();
        if p.pos != p.bytes.len() {
            return Err("Trailing characters after JSON value".to_string());
        }
        Ok(val)
    }
}

fn round2(v: f64) -> f64 {
    (v * 100.0).round() / 100.0
}

fn obj(pairs: Vec<(&str, JsonValue)>) -> JsonValue {
    let mut m = BTreeMap::new();
    for (k, v) in pairs {
        m.insert(k.to_string(), v);
    }
    JsonValue::Object(m)
}

pub fn ok_response(result: JsonValue) -> JsonValue {
    obj(vec![("ok", JsonValue::Bool(true)), ("result", result)])
}

pub fn err_response(msg: &str) -> JsonValue {
    obj(vec![
        ("ok", JsonValue::Bool(false)),
        ("error", JsonValue::Str(msg.to_string())),
    ])
}

fn shannon_entropy(bytes: &[u8]) -> f64 {
    if bytes.is_empty() {
        return 0.0;
    }
    let mut counts = [0usize; 256];
    for &b in bytes {
        counts[b as usize] += 1;
    }
    let n = bytes.len() as f64;
    let mut ent = 0.0;
    for &c in &counts {
        if c > 0 {
            let p = c as f64 / n;
            ent -= p * p.log2();
        }
    }
    ent
}

struct FieldObs {
    path: String,
    type_name: &'static str,
    length: f64,
    entropy: f64,
}

fn flatten_value(val: &JsonValue, prefix: &str, out: &mut Vec<FieldObs>) {
    match val {
        JsonValue::Null => {
            if !prefix.is_empty() {
                out.push(FieldObs {
                    path: prefix.to_string(),
                    type_name: "null",
                    length: 0.0,
                    entropy: 0.0,
                });
            }
        }
        JsonValue::Bool(_) => {
            if !prefix.is_empty() {
                out.push(FieldObs {
                    path: prefix.to_string(),
                    type_name: "bool",
                    length: 1.0,
                    entropy: 0.0,
                });
            }
        }
        JsonValue::Int(_) => {
            if !prefix.is_empty() {
                out.push(FieldObs {
                    path: prefix.to_string(),
                    type_name: "int",
                    length: 1.0,
                    entropy: 0.0,
                });
            }
        }
        JsonValue::Float(_) => {
            if !prefix.is_empty() {
                out.push(FieldObs {
                    path: prefix.to_string(),
                    type_name: "float",
                    length: 1.0,
                    entropy: 0.0,
                });
            }
        }
        JsonValue::Str(s) => {
            if !prefix.is_empty() {
                out.push(FieldObs {
                    path: prefix.to_string(),
                    type_name: "str",
                    length: s.len() as f64,
                    entropy: shannon_entropy(s.as_bytes()),
                });
            }
        }
        JsonValue::Array(arr) => {
            if !prefix.is_empty() {
                out.push(FieldObs {
                    path: prefix.to_string(),
                    type_name: "array",
                    length: arr.len() as f64,
                    entropy: 0.0,
                });
            }
            let elem_path = format!("{prefix}[]");
            for item in arr {
                flatten_value(item, &elem_path, out);
            }
        }
        JsonValue::Object(map) => {
            if !prefix.is_empty() {
                out.push(FieldObs {
                    path: prefix.to_string(),
                    type_name: "object",
                    length: map.len() as f64,
                    entropy: 0.0,
                });
            }
            for (k, v) in map {
                let next_path = if prefix.is_empty() {
                    k.clone()
                } else {
                    format!("{prefix}.{k}")
                };
                flatten_value(v, &next_path, out);
            }
        }
    }
}

struct PathProfile {
    allowed_types: BTreeSet<&'static str>,
    max_len: f64,
    max_entropy: f64,
}

pub fn train_and_screen_self_payloads(payload: &BTreeMap<String, JsonValue>) -> JsonValue {
    let self_samples = payload
        .get("self_samples")
        .and_then(JsonValue::as_array)
        .unwrap_or(&[]);
    let candidates = payload
        .get("candidates")
        .and_then(JsonValue::as_array)
        .unwrap_or(&[]);
    let entropy_margin = payload
        .get("entropy_margin")
        .and_then(JsonValue::as_f64)
        .unwrap_or(1.0)
        .max(0.0);
    let len_margin_ratio = payload
        .get("len_margin_ratio")
        .and_then(JsonValue::as_f64)
        .unwrap_or(1.5)
        .max(1.0);

    let mut profiles: BTreeMap<String, PathProfile> = BTreeMap::new();
    for sample in self_samples {
        let mut obs = Vec::new();
        flatten_value(sample, "", &mut obs);
        for o in obs {
            let entry = profiles.entry(o.path).or_insert_with(|| PathProfile {
                allowed_types: BTreeSet::new(),
                max_len: o.length,
                max_entropy: o.entropy,
            });
            entry.allowed_types.insert(o.type_name);
            if o.length > entry.max_len {
                entry.max_len = o.length;
            }
            if o.entropy > entry.max_entropy {
                entry.max_entropy = o.entropy;
            }
        }
    }

    let mut results: Vec<JsonValue> = Vec::new();
    let mut self_count: i64 = 0;
    let mut non_self_count: i64 = 0;

    for (idx, cand) in candidates.iter().enumerate() {
        let mut obs = Vec::new();
        flatten_value(cand, "", &mut obs);
        let mut violations: Vec<JsonValue> = Vec::new();

        if !self_samples.is_empty() {
            for o in obs {
                if let Some(prof) = profiles.get(&o.path) {
                    if !prof.allowed_types.contains(o.type_name) {
                        violations.push(obj(vec![
                            ("code", JsonValue::Str("TYPE_MASK_MISMATCH".to_string())),
                            ("path", JsonValue::Str(o.path.clone())),
                            ("observed", JsonValue::Str(o.type_name.to_string())),
                        ]));
                    }
                    let max_allowed_len = (prof.max_len * len_margin_ratio).max(16.0);
                    if o.length > max_allowed_len {
                        violations.push(obj(vec![
                            ("code", JsonValue::Str("LENGTH_QUANTILE_BREACH".to_string())),
                            ("path", JsonValue::Str(o.path.clone())),
                            ("observed", JsonValue::Float(o.length)),
                        ]));
                    }
                    if o.entropy > prof.max_entropy + entropy_margin {
                        violations.push(obj(vec![
                            ("code", JsonValue::Str("ENTROPY_BOUND_BREACH".to_string())),
                            ("path", JsonValue::Str(o.path.clone())),
                            ("observed", JsonValue::Float(round2(o.entropy))),
                        ]));
                    }
                } else {
                    violations.push(obj(vec![
                        ("code", JsonValue::Str("UNKNOWN_TOPOLOGY_KEY".to_string())),
                        ("path", JsonValue::Str(o.path.clone())),
                        ("observed", JsonValue::Str(o.type_name.to_string())),
                    ]));
                }
            }
        }

        let is_self = violations.is_empty();
        if is_self {
            self_count += 1;
        } else {
            non_self_count += 1;
        }
        let anomaly_score = round2((violations.len() as f64 * 35.0).clamp(0.0, 100.0));
        results.push(obj(vec![
            ("index", JsonValue::Int(idx as i64)),
            (
                "verdict",
                JsonValue::Str(if is_self { "self" } else { "non_self" }.to_string()),
            ),
            ("anomaly_score_0_100", JsonValue::Float(anomaly_score)),
            ("violations", JsonValue::Array(violations)),
        ]));
    }

    obj(vec![
        (
            "trained_sample_count",
            JsonValue::Int(self_samples.len() as i64),
        ),
        ("learned_path_count", JsonValue::Int(profiles.len() as i64)),
        ("screened_count", JsonValue::Int(candidates.len() as i64)),
        ("self_count", JsonValue::Int(self_count)),
        ("non_self_count", JsonValue::Int(non_self_count)),
        ("results", JsonValue::Array(results)),
        ("backend", JsonValue::Str("rust".to_string())),
    ])
}

pub fn translate_veteran_schema(payload: &BTreeMap<String, JsonValue>) -> JsonValue {
    let input_obj = payload
        .get("payload")
        .and_then(JsonValue::as_object)
        .cloned()
        .unwrap_or_default();
    let rules = payload
        .get("rules")
        .and_then(JsonValue::as_object)
        .cloned()
        .unwrap_or_default();
    let direction = payload
        .get("direction")
        .and_then(JsonValue::as_str)
        .unwrap_or("legacy_to_modern")
        .trim();

    let mut rename_map: BTreeMap<String, String> = BTreeMap::new();
    if let Some(ren_obj) = rules.get("renames").and_then(JsonValue::as_object) {
        for (leg, mod_v) in ren_obj {
            if let Some(mod_k) = mod_v.as_str() {
                if direction == "modern_to_legacy" {
                    rename_map.insert(mod_k.to_string(), leg.clone());
                } else {
                    rename_map.insert(leg.clone(), mod_k.to_string());
                }
            }
        }
    } else if let Some(ren_arr) = rules.get("renames").and_then(JsonValue::as_array) {
        for item in ren_arr {
            if let Some(pair) = item.as_array() {
                if pair.len() >= 2 {
                    if let (Some(leg), Some(mod_k)) = (pair[0].as_str(), pair[1].as_str()) {
                        if direction == "modern_to_legacy" {
                            rename_map.insert(mod_k.to_string(), leg.to_string());
                        } else {
                            rename_map.insert(leg.to_string(), mod_k.to_string());
                        }
                    }
                }
            }
        }
    }

    let deprecations: BTreeSet<String> = rules
        .get("deprecations")
        .and_then(JsonValue::as_array)
        .map(|arr| {
            arr.iter()
                .filter_map(JsonValue::as_str)
                .map(str::to_string)
                .collect()
        })
        .unwrap_or_default();

    let mut translated: BTreeMap<String, JsonValue> = BTreeMap::new();
    let mut renamed_count: i64 = 0;
    let mut deprecation_warnings: Vec<JsonValue> = Vec::new();

    for (k, v) in input_obj {
        if deprecations.contains(&k) {
            deprecation_warnings.push(JsonValue::Str(format!(
                "Deprecated field '{k}' encountered during {direction} translation."
            )));
        }
        if let Some(target_k) = rename_map.get(&k) {
            translated.insert(target_k.clone(), v);
            renamed_count += 1;
        } else {
            translated.insert(k, v);
        }
    }

    let mut defaulted_count: i64 = 0;
    if let Some(defaults) = rules.get("defaults").and_then(JsonValue::as_object) {
        for (dk, dv) in defaults {
            if !translated.contains_key(dk) {
                translated.insert(dk.clone(), dv.clone());
                defaulted_count += 1;
            }
        }
    }

    obj(vec![
        ("direction", JsonValue::Str(direction.to_string())),
        ("translated_payload", JsonValue::Object(translated)),
        ("renamed_count", JsonValue::Int(renamed_count)),
        ("defaulted_count", JsonValue::Int(defaulted_count)),
        (
            "deprecation_warnings",
            JsonValue::Array(deprecation_warnings),
        ),
        ("backend", JsonValue::Str("rust".to_string())),
    ])
}

pub fn dispatch_request(req: &JsonValue) -> JsonValue {
    let Some(map) = req.as_object() else {
        return err_response("Request must be a JSON object");
    };
    let Some(op) = map.get("op").and_then(JsonValue::as_str) else {
        return err_response("Missing string field 'op'");
    };
    let empty_payload = BTreeMap::new();
    let payload = map
        .get("payload")
        .and_then(JsonValue::as_object)
        .unwrap_or(&empty_payload);

    match op {
        "ping" => ok_response(obj(vec![
            ("pong", JsonValue::Bool(true)),
            (
                "worker",
                JsonValue::Str("thymus-immune-worker".to_string()),
            ),
            ("forbid_unsafe", JsonValue::Bool(true)),
        ])),
        "train_and_screen_self_payloads" => ok_response(train_and_screen_self_payloads(payload)),
        "translate_veteran_schema" => ok_response(translate_veteran_schema(payload)),
        other => err_response(&format!("Unknown op '{other}'")),
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::json::parse_json;

    #[test]
    fn test_ping() {
        let req = parse_json(r#"{"op":"ping","payload":{}}"#).unwrap();
        let resp = dispatch_request(&req);
        assert_eq!(resp.as_object().unwrap().get("ok"), Some(&JsonValue::Bool(true)));
    }

    #[test]
    fn test_train_and_screen_self_payloads() {
        let req = parse_json(
            r#"{"op":"train_and_screen_self_payloads","payload":{"self_samples":[{"user":"alice","role":"viewer","count":5},{"user":"bob","role":"editor","count":10}],"candidates":[{"user":"carol","role":"viewer","count":7},{"user":"carol","role":"viewer","count":7,"__proto__":{"admin":true}}]}}"#,
        )
        .unwrap();
        let res = dispatch_request(&req).as_object().unwrap().get("result").unwrap().as_object().unwrap().clone();
        assert_eq!(res.get("self_count"), Some(&JsonValue::Int(1)));
        assert_eq!(res.get("non_self_count"), Some(&JsonValue::Int(1)));
    }

    #[test]
    fn test_translate_veteran_schema() {
        let req = parse_json(
            r#"{"op":"translate_veteran_schema","payload":{"direction":"legacy_to_modern","payload":{"usr_id":"u1","legacy_flag":true},"rules":{"renames":{"usr_id":"user_id"},"defaults":{"schema_version":"v2"},"deprecations":["legacy_flag"]}}}"#,
        )
        .unwrap();
        let res = dispatch_request(&req).as_object().unwrap().get("result").unwrap().as_object().unwrap().clone();
        assert_eq!(res.get("renamed_count"), Some(&JsonValue::Int(1)));
        assert_eq!(res.get("defaulted_count"), Some(&JsonValue::Int(1)));
        assert_eq!(
            res.get("deprecation_warnings").and_then(JsonValue::as_array).map(|a| a.len()),
            Some(1)
        );
    }
}
