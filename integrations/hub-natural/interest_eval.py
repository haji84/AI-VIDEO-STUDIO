#!/usr/bin/env python3
"""Evidence-led *editorial* scene ranking for HUB NATURAL.

No video detector, no learned popularity prediction, no social-platform API.
Only reviewed, source-hash-bound scene observations may be scored. Ratings are
subjective editorial hypotheses, not verified probabilities of going viral.
Public code never contains actual footage, human identities or review data.
"""
from __future__ import annotations

from collections import defaultdict, deque
import hashlib
import json
from pathlib import Path
import math
import re

SCHEMA = "hub-natural-editorial-reviews-v1"
RESULT_SCHEMA = "hub-natural-interest-ranking-v1"
TAGS = {"discovery", "capture", "observation", "closeup", "other_wildlife", "no_event", "unknown"}
VALID_AXES = {"hook", "clarity", "action", "payoff", "surprise"}
# Editorial design choices, not derived from performance data.
WEIGHTS = {
    "A_challenge": {"hook": .22, "clarity": .24, "action": .21, "payoff": .26, "surprise": .07},
    "B_discovery": {"hook": .33, "clarity": .32, "action": .20, "payoff": .10, "surprise": .05},
    "C_wildlife": {"hook": .16, "clarity": .29, "action": .11, "payoff": .14, "surprise": .30},
}
HEX64 = re.compile(r"^[0-9a-f]{64}$")


class ReviewHold(ValueError):
    """Insufficient semantic evidence. No output can be considered ready."""


def _bounded(v, lo, hi):
    return type(v) in (int, float) and math.isfinite(v) and lo <= v <= hi


def _scene_id(item):
    # Avoid actual video names/paths/user details in generated scorecard IDs.
    return hashlib.sha256((item["sourceSha256"] + "|" +
                           f'{item["start"]:.3f}|{item["end"]:.3f}').encode()).hexdigest()[:20]


def validate_reviews(data):
    if not isinstance(data, dict) or data.get("schema") != SCHEMA:
        raise ReviewHold("REVIEW_SCHEMA_INVALID")
    raw = data.get("scenes")
    if not isinstance(raw, list) or not 1 <= len(raw) <= 5000:
        raise ReviewHold("REVIEW_SCENE_COUNT_INVALID")
    result = []
    seen = set()
    for i, x in enumerate(raw):
        if not isinstance(x, dict):
            raise ReviewHold(f"SCENE_NOT_OBJECT:{i}")
        sha = x.get("sourceSha256")
        if not isinstance(sha, str) or not HEX64.fullmatch(sha):
            raise ReviewHold(f"SOURCE_SHA_INVALID:{i}")
        start, end = x.get("start"), x.get("end")
        if not (_bounded(start, 0, 14400) and _bounded(end, 0, 14400) and
                0 < end-start <= 120):
            raise ReviewHold(f"SCENE_INTERVAL_INVALID:{i}")
        tag = x.get("event")
        if tag not in TAGS:
            raise ReviewHold(f"SCENE_EVENT_INVALID:{i}")
        reviewed = x.get("reviewed") is True
        src = x.get("eventEvidence")
        if src not in ("human_checked", "model_suggestion", "unverified"):
            raise ReviewHold(f"EVENT_EVIDENCE_INVALID:{i}")
        editorial = x.get("editorial")
        if editorial is not None:
            if (not isinstance(editorial, dict) or set(editorial) != VALID_AXES or
                    any(not _bounded(v, 0, 4) for v in editorial.values())):
                raise ReviewHold(f"EDITORIAL_RATINGS_INVALID:{i}")
        visibility = x.get("subjectVisible")
        if visibility is not None and type(visibility) is not bool:
            raise ReviewHold(f"VISIBILITY_INVALID:{i}")
        sid = _scene_id(x)
        if sid in seen:
            raise ReviewHold(f"DUPLICATE_SCENE:{i}")
        seen.add(sid)
        verified = reviewed and src == "human_checked" and tag not in ("unknown", "no_event")
        if visibility is False or visibility is None:
            verified = False
        if editorial is None:
            verified = False
        result.append({"sceneId": sid, "sourceSha256": sha, "start": float(start),
                       "end": float(end), "event": tag, "reviewed": reviewed,
                       "eventEvidence": src, "subjectVisible": visibility,
                       "editorial": editorial, "eligible": verified})
    return result



def _variant_hooks(ranked, scenes):
    """Propose a bounded, rank-priority non-overlapping trio; never approve."""
    themes = {"A_challenge": {"capture"}, "B_discovery": {"discovery"},
              "C_wildlife": {"observation", "closeup", "other_wildlife"}}
    clear = {s["sceneId"] for s in scenes if s["eligible"] and s["editorial"]["clarity"] >= 2}
    modes = list(themes)
    candidates = {mode: [s for s in ranked[mode] if s["event"] in tags and s["sceneId"] in clear]
                  for mode, tags in themes.items()}
    selected = {mode: items[0] if items else None for mode, items in candidates.items()}
    missing = [mode for mode in modes if not candidates[mode]]

    def overlaps(a, b):
        return (a["sourceSha256"] == b["sourceSha256"] and
                max(a["inSeconds"], b["inSeconds"]) < min(a["outSeconds"], b["outSeconds"]))

    # Prefer the highest ranked A, then B, then C, but try alternatives when
    # their intervals conflict. This is not a maximum-total-score search.
    # Cap work for large input sets; exhaustion is HOLD, not infeasibility.
    budget = 100_000
    attempts = 0
    search_status = "MISSING_THEME" if missing else "NO_COMPATIBLE_TRIO"
    if not missing:
        def find(depth, prefix):
            nonlocal attempts
            if depth == len(modes):
                return prefix
            for item in candidates[modes[depth]]:
                if attempts >= budget:
                    return None
                attempts += 1
                if any(overlaps(item, previous) for previous in prefix):
                    continue
                found = find(depth + 1, prefix + [item])
                if found is not None:
                    return found
                if attempts >= budget:
                    return None
            return None

        found = find(0, [])
        if found is not None:
            selected = dict(zip(modes, found))
            search_status = "COMPATIBLE_TRIO"
        elif attempts >= budget:
            search_status = "SEARCH_LIMIT_REACHED"

    conflicts = []
    for i, mode in enumerate(modes):
        a = selected[mode]
        if a is None:
            continue
        for other in modes[i+1:]:
            b = selected[other]
            if b is not None and overlaps(a, b):
                conflicts.append([mode, other])
    return {"status": "CANDIDATES_FOR_HUMAN_REVIEW" if search_status == "COMPATIBLE_TRIO" else "HOLD",
            "openings": selected, "missingThemes": missing, "overlappingThemes": conflicts,
            "searchStatus": search_status,
            "rendered": False, "publishingAllowed": False,
            "note": "EDITORIAL_HYPOTHESIS_ONLY_NOT_SEMANTIC_OR_PRIVACY_QA"}


def rank_reviewed(data):
    scenes = validate_reviews(data)
    ranked = {}
    eligible = [s for s in scenes if s["eligible"]]
    for name, weights in WEIGHTS.items():
        scores = []
        for s in eligible:
            rating = s["editorial"]
            score = 25 * sum(weights[k]*rating[k] for k in VALID_AXES)
            # The subject must be legible to a new viewer. Punish unclear hooks.
            if rating["clarity"] < 2:
                score = max(0, score-25)
            scores.append({"sceneId": s["sceneId"], "sourceSha256": s["sourceSha256"],
                           "inSeconds": s["start"], "outSeconds": s["end"],
                           "event": s["event"], "score": round(score, 2),
                           "rationale": sorted(VALID_AXES, key=lambda k:-(weights[k]*rating[k]))[:2],
                           "note": "SUBJECTIVE_EDITORIAL_RATING_NOT_VIRALITY_FORECAST"})
        scores.sort(key=lambda v: (-v["score"], v["sceneId"]))
        ranked[name] = scores
    return {"schema": RESULT_SCHEMA, "status": "REVIEW_REQUIRED",
            "scenesTotal": len(scenes), "reviewedEligible": len(eligible),
            "needsReview": len(scenes)-len(eligible), "ranked": ranked,
            "variantHooks": _variant_hooks(ranked, scenes),
            "viralityCalibration": "NOT_AVAILABLE_NO_POST_PERFORMANCE",
            "semanticModelAccuracy": "NOT_EVALUATED",
            "privacyCheck": "NOT_PERFORMED",
            "publishingAllowed": False,
            "limitations": ["RATINGS_ARE_HUMAN_EDITORIAL_JUDGMENTS",
                            "NOT_AN_AUTOMATIC_ANIMAL_DETECTOR",
                            "NO_PERFORMANCE_DATA_TO_VALIDATE_INTEREST_SCORE"]}


def _maximum_event_matches(detected, positives, min_overlap):
    # Only compare intervals from the same source and event class.
    truth_groups = defaultdict(list)
    for ti, t in enumerate(positives):
        truth_groups[(t['sourceSha256'], t['event'])].append((ti, t))
    adjacency = []
    for p in detected:
        candidates = []
        for ti, t in truth_groups[(p['sourceSha256'], p['event'])]:
            intersection = max(0, min(p['end'], t['end']) - max(p['start'], t['start']))
            union = max(p['end'], t['end']) - min(p['start'], t['start'])
            score = intersection / union
            if score >= min_overlap:
                candidates.append((score, ti))
        adjacency.append([ti for _, ti in sorted(candidates, key=lambda x: (-x[0], x[1]))])
    # Find augmenting paths, not just the highest individual IoU. Iterative
    # search avoids recursion limits on long chains of overlapping events.
    pred_to_truth = {}
    truth_to_pred = {}
    for root in range(len(detected)):
        pending = deque([root])
        visited = {root}
        parent = {}
        free = None
        while pending and free is None:
            p = pending.popleft()
            for t in adjacency[p]:
                if t in parent:
                    continue
                parent[t] = p
                if t not in truth_to_pred:
                    free = t
                    break
                nxt = truth_to_pred[t]
                if nxt not in visited:
                    visited.add(nxt)
                    pending.append(nxt)
        while free is not None:
            p = parent[free]
            previous = pred_to_truth.get(p)
            pred_to_truth[p] = free
            truth_to_pred[free] = p
            free = previous
    return set(pred_to_truth), set(truth_to_pred)


def evaluated_detections(truth, predictions, *, min_overlap=.4):
    """Measure predictions against human-checked intervals; never call it model accuracy without coverage.

    Records: {sourceSha256, start, end, event}. `truth` may include 'no_event'.
    Maximize the number of 1-to-1 matches by source, event and minimum temporal IoU.
    This is not an optimization of the sum of matched IoUs.
    A short biased holdout yields metrics marked insufficient, not a PASS.
    """
    if not _bounded(min_overlap, 0, 1) or min_overlap == 0:
        raise ReviewHold("IOU_THRESHOLD_INVALID")
    for seq in (truth, predictions):
        if not isinstance(seq, list) or len(seq)>10000:
            raise ReviewHold("EVAL_INPUT_INVALID")
        for x in seq:
            if not isinstance(x,dict) or not isinstance(x.get('sourceSha256'),str) or not HEX64.fullmatch(x['sourceSha256']):
                raise ReviewHold("EVAL_SOURCE_SHA_INVALID")
            if x.get('event') not in TAGS:
                raise ReviewHold("EVAL_EVENT_INVALID")
            if not (_bounded(x.get('start'),0,14400) and _bounded(x.get('end'),0,14400) and x['end'] > x['start']):
                raise ReviewHold("EVAL_INTERVAL_INVALID")
    # A classifier's sampled window is not a temporal event localization.
    # Reject the nested candidate even if the caller dropped its outer envelope.
    for x in predictions:
        if (x.get('eventEvidence') == 'model_window_suggestion' or
                x.get('temporalEventBoundariesVerified') is False):
            raise ReviewHold('EVENT_WINDOW_NOT_LOCALIZED')
    # Human-check declarations are necessary, but cannot prove independence.
    seen_truth = set()
    source_nights = {}
    declared_nights = set()
    missing_nights = 0
    for x in truth:
        if x.get('reviewed') is not True or x.get('eventEvidence') != 'human_checked':
            raise ReviewHold('UNVERIFIED_GROUND_TRUTH')
        key = (x['sourceSha256'], x['start'], x['end'], x['event'])
        if key in seen_truth:
            raise ReviewHold('DUPLICATE_EVAL_TRUTH')
        seen_truth.add(key)
        night = x.get('reviewNight')
        if night is None:
            missing_nights += 1
            continue
        if not isinstance(night, str) or not night.strip() or night != night.strip():
            raise ReviewHold('EVAL_NIGHT_INVALID')
        previous = source_nights.setdefault(x['sourceSha256'], night)
        if previous != night:
            raise ReviewHold('EVAL_SOURCE_NIGHT_CONFLICT')
        if x['event'] != 'unknown':
            declared_nights.add(night)
    positives=[x for x in truth if x['event'] not in ('no_event','unknown')]
    detected=[x for x in predictions if x['event'] not in ('no_event','unknown')]
    seenp, seent = _maximum_event_matches(detected, positives, min_overlap)
    def counts(tp, fp, fn):
        return {
            "truePositive": tp, "falsePositive": fp, "falseNegative": fn,
            "precision": round(tp / (tp + fp), 4) if tp + fp else None,
            "recall": round(tp / (tp + fn), 4) if tp + fn else None,
            "f1": round(2 * tp / (2 * tp + fp + fn), 4) if 2 * tp + fp + fn else None,
        }

    per_event = {}
    for event in sorted(TAGS - {'no_event', 'unknown'}):
        p_indices = [i for i, p in enumerate(detected) if p['event'] == event]
        t_indices = [i for i, t in enumerate(positives) if t['event'] == event]
        tp = sum(i in seenp for i in p_indices)
        per_event[event] = {
            **counts(tp, len(p_indices) - tp, len(t_indices) - tp),
            "labeledPositive": len(t_indices), "predictedPositive": len(p_indices),
        }
    negatives = sum(x['event'] == 'no_event' for x in truth)
    # Count coverage, never certify independent nights from self-reported IDs.
    enough = len(positives) >= 30 and negatives >= 30 and len(declared_nights) >= 5 and missing_nights == 0
    return {
        "status": "COVERAGE_ONLY_INDEPENDENCE_NOT_VERIFIED" if enough else "INSUFFICIENT_INDEPENDENT_HOLDOUT",
        **counts(len(seenp), len(detected) - len(seenp), len(positives) - len(seent)),
        "perEvent": per_event,
        "labeledPositive": len(positives), "labeledNegative": negatives,
        "declaredNights": len(declared_nights), "missingNightLabels": missing_nights,
        "independentNights": None, "holdoutIndependence": "NOT_VERIFIED",
        "speciesPresenceAccuracy": "NOT_EVALUATED",
        "note": "TEMPORAL_IOU_EVENT_MATCH_ONLY_NOT_PROOF_OF_VIRAL_SUCCESS",
    }



def evaluated_species_windows(truth, predictions):
    """Evaluate species presence on predeclared, disjoint reviewed windows.

    habu/not_habu mean presence/absence of a habu in the window, not
    event labels, motion, or a confidence score. Unidentifiable truth is
    unknown; a missed or abstained prediction never earns a correct answer.
    No independent holdout or trained detector is certified by this function.
    """
    labels = ('habu', 'not_habu', 'unknown')

    def index(rows, require_review):
        if not isinstance(rows, list) or len(rows) > 10000:
            raise ReviewHold('SPECIES_INPUT_INVALID')
        result = {}
        for row in rows:
            if not isinstance(row, dict):
                raise ReviewHold('SPECIES_INPUT_INVALID')
            sha = row.get('sourceSha256')
            if not isinstance(sha, str) or not HEX64.fullmatch(sha):
                raise ReviewHold('SPECIES_SOURCE_INVALID')
            start, end = row.get('start'), row.get('end')
            if not (_bounded(start, 0, 14400) and _bounded(end, 0, 14400) and end > start):
                raise ReviewHold('SPECIES_WINDOW_INVALID')
            if row.get('species') not in labels:
                raise ReviewHold('SPECIES_LABEL_INVALID')
            if require_review and (row.get('reviewed') is not True or
                                   row.get('speciesEvidence') != 'human_checked'):
                raise ReviewHold('SPECIES_TRUTH_UNVERIFIED')
            key = (sha, start, end)
            if key in result:
                raise ReviewHold('SPECIES_WINDOW_DUPLICATE')
            result[key] = row
        return result

    gold = index(truth, True)
    predicted = index(predictions, False)
    if predicted.keys() - gold.keys():
        raise ReviewHold('SPECIES_PREDICTION_OUT_OF_SCOPE')
    last_end, nights = {}, {}
    for key in sorted(gold):
        sha, start, end = key
        if start < last_end.get(sha, 0):
            raise ReviewHold('SPECIES_WINDOW_OVERLAP')
        last_end[sha] = end
        night = gold[key].get('reviewNight')
        if not isinstance(night, str) or not night or night.strip() != night:
            raise ReviewHold('SPECIES_NIGHT_INVALID')
        if nights.setdefault(sha, night) != night:
            raise ReviewHold('SPECIES_NIGHT_CONFLICT')

    tp = fp = tn = fn = ap = an = unknown = missing = 0
    known_nights = set()
    for key, row in gold.items():
        actual = row['species']
        guess = predicted[key]['species'] if key in predicted else 'unknown'
        missing += key not in predicted
        if actual == 'unknown':
            unknown += 1
            continue
        known_nights.add(nights[key[0]])
        if actual == 'habu':
            tp += guess == 'habu'
            fn += guess == 'not_habu'
            ap += guess == 'unknown'
        else:
            fp += guess == 'habu'
            tn += guess == 'not_habu'
            an += guess == 'unknown'
    positive = tp + fn + ap
    negative = tn + fp + an
    known = positive + negative
    def ratio(a, b):
        return round(a / b, 4) if b else None
    return {
        'status': 'SPECIES_WINDOW_METRICS_ONLY_INDEPENDENCE_NOT_VERIFIED',
        'truePositive': tp, 'falsePositive': fp, 'trueNegative': tn,
        'falseNegative': fn, 'abstainedPositive': ap, 'abstainedNegative': an,
        'labeledPositive': positive, 'labeledNegative': negative,
        'unknownTruth': unknown, 'missingPredictions': missing,
        'precision': ratio(tp, tp + fp),
        'strictRecall': ratio(tp, positive),
        'strictSpecificity': ratio(tn, negative),
        'strictF1': ratio(2 * tp, 2 * tp + fp + fn + ap),
        'strictAccuracy': ratio(tp + tn, known),
        'knownTruthCoverage': ratio(known - ap - an, known),
        'declaredNights': len(known_nights), 'independentNights': None,
        'holdoutIndependence': 'NOT_VERIFIED', 'productionApproved': False,
        'note': 'SPECIES_WINDOW_ONLY_NOT_EVENT_OR_VIRALITY_EVALUATION',
    }


def model_window_suggestion(window, answer):
    """Bind one untrusted model answer to a caller-selected evaluation window.

    The caller must verify source bytes and select the window before inference.
    An explicit None represents missing inference, not a negative observation.
    Event candidates describe a window, not verified temporal event boundaries.
    Never copy model-supplied provenance, editorial scores or approval fields.
    """
    if not isinstance(window, dict) or set(window) != {'sourceSha256', 'start', 'end'}:
        raise ReviewHold('MODEL_WINDOW_INVALID')
    sha, start, end = window['sourceSha256'], window['start'], window['end']
    if (not isinstance(sha, str) or not HEX64.fullmatch(sha) or
            not (_bounded(start, 0, 14400) and _bounded(end, 0, 14400) and 0 < end-start <= 120)):
        raise ReviewHold('MODEL_WINDOW_INVALID')
    missing = answer is None
    if missing:
        answer = {'species': 'unknown', 'event': 'unknown'}
    if (not isinstance(answer, dict) or set(answer) != {'species', 'event'} or
            not isinstance(answer['species'], str) or answer['species'] not in ('habu', 'not_habu', 'unknown') or
            not isinstance(answer['event'], str) or answer['event'] not in TAGS):
        raise ReviewHold('MODEL_ANSWER_INVALID')
    return {
        'speciesPrediction': {**window, 'species': answer['species'],
                              'reviewed': False, 'speciesEvidence': 'model_suggestion'},
        'eventWindowCandidate': {**window, 'event': answer['event'],
                                 'reviewed': False, 'eventEvidence': 'model_window_suggestion',
                                 'temporalEventBoundariesVerified': False},
        'inferenceMissing': missing,
        'temporalEventBoundariesVerified': False,
        'publishingAllowed': False,
    }


def rank_private_file(input_path, output_path):
    inp=Path(input_path).resolve(strict=True)
    out=Path(output_path).resolve()
    for candidate in (inp, out):
        if any((p / '.git').exists() for p in (candidate,*candidate.parents)):
            raise ReviewHold('PRIVATE_REVIEWS_CANNOT_BE_INSIDE_GIT')
    if inp==out:
        raise ReviewHold("OUTPUT_MUST_NOT_OVERWRITE_SOURCE")
    result=rank_reviewed(json.loads(inp.read_text(encoding='utf8')))
    out.parent.mkdir(parents=True,exist_ok=True)
    if out.exists():
        raise ReviewHold("OUTPUT_ALREADY_EXISTS")
    out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    return result

def evaluated_event_windows(truth, predictions):
    """Score one dominant event per predeclared window, NOT event localization.

    Gold must be independently human-checked in practice; declarations alone
    cannot establish independence. Mixed or unidentifiable windows may be
    labeled unknown. Missing or abstained predictions do not earn credit.
    """
    def index(rows, gold):
        if not isinstance(rows, list) or len(rows) > 10000:
            raise ReviewHold('EVENT_WINDOW_INPUT_INVALID')
        result = {}
        for row in rows:
            if not isinstance(row, dict):
                raise ReviewHold('EVENT_WINDOW_INPUT_INVALID')
            sha, start, end = row.get('sourceSha256'), row.get('start'), row.get('end')
            if (not isinstance(sha, str) or not HEX64.fullmatch(sha) or
                    not (_bounded(start, 0, 14400) and _bounded(end, 0, 14400)
                         and 0 < end-start <= 120)):
                raise ReviewHold('EVENT_WINDOW_INVALID')
            label = row.get('event')
            if not isinstance(label, str) or label not in TAGS:
                raise ReviewHold('EVENT_WINDOW_LABEL_INVALID')
            if gold:
                if row.get('reviewed') is not True or row.get('eventEvidence') != 'human_checked':
                    raise ReviewHold('EVENT_WINDOW_TRUTH_UNVERIFIED')
            elif (row.get('reviewed') is not False or
                  row.get('eventEvidence') != 'model_window_suggestion' or
                  row.get('temporalEventBoundariesVerified') is not False):
                raise ReviewHold('EVENT_WINDOW_PREDICTION_PROVENANCE_INVALID')
            key = (sha, start, end)
            if key in result:
                raise ReviewHold('EVENT_WINDOW_DUPLICATE')
            result[key] = row
        return result

    gold, predicted = index(truth, True), index(predictions, False)
    if predicted.keys() - gold.keys():
        raise ReviewHold('EVENT_WINDOW_OUT_OF_SCOPE')
    last_end, nights = {}, {}
    for sha, start, end in sorted(gold):
        if start < last_end.get(sha, 0):
            raise ReviewHold('EVENT_WINDOW_OVERLAP')
        last_end[sha] = end
        night = gold[sha, start, end].get('reviewNight')
        if not isinstance(night, str) or not night or night.strip() != night:
            raise ReviewHold('EVENT_WINDOW_NIGHT_INVALID')
        if nights.setdefault(sha, night) != night:
            raise ReviewHold('EVENT_WINDOW_NIGHT_CONFLICT')

    labels = sorted(TAGS - {'unknown'})
    confusion = {label: dict.fromkeys(labels + ['unknown'], 0) for label in labels}
    known_nights = set()
    missing = unknown_truth = 0
    for key, row in gold.items():
        actual = row['event']
        missing += key not in predicted
        if actual == 'unknown':
            unknown_truth += 1
            continue
        guess = predicted[key]['event'] if key in predicted else 'unknown'
        confusion[actual][guess] += 1
        known_nights.add(nights[key[0]])

    def ratio(a, b):
        return round(a / b, 4) if b else None

    per_event = {}
    for label in labels:
        tp = confusion[label][label]
        support = sum(confusion[label].values())
        fp = sum(confusion[other][label] for other in labels if other != label)
        fn = support - tp
        per_event[label] = {'truePositive': tp, 'falsePositive': fp, 'falseNegative': fn,
                            'labeledPositive': support, 'abstainedPositive': confusion[label]['unknown'],
                            'precision': ratio(tp, tp + fp), 'strictRecall': ratio(tp, support),
                            'strictF1': ratio(2 * tp, 2 * tp + fp + fn)}
    known = len(gold) - unknown_truth
    correct = sum(confusion[label][label] for label in labels)
    abstained = sum(confusion[label]['unknown'] for label in labels)
    return {'status': 'EVENT_WINDOW_METRICS_ONLY_INDEPENDENCE_NOT_VERIFIED',
            'confusion': confusion, 'perEvent': per_event, 'knownTruth': known,
            'unknownTruth': unknown_truth, 'missingPredictions': missing,
            'abstainedKnown': abstained, 'strictAccuracy': ratio(correct, known),
            'knownTruthCoverage': ratio(known - abstained, known),
            'declaredNights': len(known_nights), 'independentNights': None,
            'holdoutIndependence': 'NOT_VERIFIED', 'temporalEventBoundariesVerified': False,
            'productionApproved': False, 'publishingAllowed': False}

def freeze_holdout_windows(development, windows, model_config_sha256):
    """Commit to exact windows and declared development inventory before inference.

    Keep the returned digest independently in private storage before seeing
    predictions. This checks declared splits, not actual model training history.
    """
    if not isinstance(model_config_sha256, str) or not HEX64.fullmatch(model_config_sha256):
        raise ReviewHold('HOLDOUT_MODEL_CONFIG_INVALID')
    if (not isinstance(development, list) or not 1 <= len(development) <= 10000 or
            not isinstance(windows, list) or not 1 <= len(windows) <= 10000):
        raise ReviewHold('HOLDOUT_INVENTORY_INVALID')

    def identity(row, keys):
        if not isinstance(row, dict) or set(row) != keys:
            raise ReviewHold('HOLDOUT_ROW_INVALID')
        sha, night = row['sourceSha256'], row['reviewNight']
        if (not isinstance(sha, str) or not HEX64.fullmatch(sha) or
                not isinstance(night, str) or not 1 <= len(night) <= 128 or night.strip() != night):
            raise ReviewHold('HOLDOUT_IDENTITY_INVALID')
        return sha, night

    dev = {}
    for row in development:
        sha, night = identity(row, {'sourceSha256', 'reviewNight'})
        if sha in dev:
            raise ReviewHold('HOLDOUT_DEVELOPMENT_DUPLICATE')
        dev[sha] = night
    dev_nights = set(dev.values())
    holdout_nights, normalized = {}, []
    for row in windows:
        sha, night = identity(row, {'sourceSha256', 'reviewNight', 'start', 'end'})
        start, end = row['start'], row['end']
        if not (_bounded(start, 0, 14400) and _bounded(end, 0, 14400) and 0 < end-start <= 120):
            raise ReviewHold('HOLDOUT_INTERVAL_INVALID')
        if sha in dev or night in dev_nights:
            raise ReviewHold('HOLDOUT_DEVELOPMENT_LEAKAGE')
        if holdout_nights.setdefault(sha, night) != night:
            raise ReviewHold('HOLDOUT_NIGHT_CONFLICT')
        normalized.append((sha, float(start) or 0.0, float(end), night))
    normalized.sort()
    last = {}
    for sha, start, end, night in normalized:
        if start < last.get(sha, 0):
            raise ReviewHold('HOLDOUT_WINDOW_OVERLAP')
        last[sha] = end
    payload = {'schema': 'hub-natural-frozen-holdout-v1', 'development': sorted(dev.items()),
               'windows': normalized, 'modelConfigSha256': model_config_sha256}
    digest = hashlib.sha256(json.dumps(payload, sort_keys=True, ensure_ascii=True,
                                       separators=(',', ':'), allow_nan=False).encode('ascii')).hexdigest()
    return {'planSha256': digest, 'windows': len(normalized),
            'declaredHoldoutNights': len(set(holdout_nights.values())),
            'holdoutIndependence': 'NOT_VERIFIED', 'productionApproved': False,
            'publishingAllowed': False}


def evaluate_frozen_holdout(development, windows, model_config_sha256, expected_plan_sha256,
                            truth, answers):
    """Score all committed windows; unknown gold and missing predictions remain visible.

    The expected digest must come from the independent pre-inference record.
    No claim is made that the declared model config was actually executed.
    """
    plan = freeze_holdout_windows(development, windows, model_config_sha256)
    if expected_plan_sha256 != plan['planSha256']:
        raise ReviewHold('HOLDOUT_PLAN_CHANGED')
    if (not isinstance(truth, list) or len(truth) != len(windows) or
            not isinstance(answers, list) or len(answers) > len(windows)):
        raise ReviewHold('HOLDOUT_SUBMISSION_INVALID')
    def key(row):
        return (row['sourceSha256'], row['start'], row['end'])
    expected = {key(row): row['reviewNight'] for row in windows}
    gold_keys = set()
    truth_keys = {'sourceSha256', 'start', 'end', 'reviewNight', 'species', 'event',
                  'reviewed', 'speciesEvidence', 'eventEvidence'}
    for row in truth:
        if (not isinstance(row, dict) or set(row) != truth_keys or
                not isinstance(row['sourceSha256'], str) or
                not (_bounded(row['start'], 0, 14400) and _bounded(row['end'], 0, 14400)) or
                not isinstance(row['species'], str) or not isinstance(row['event'], str)):
            raise ReviewHold('HOLDOUT_TRUTH_INVALID')
        k = key(row)
        if k in gold_keys or k not in expected or row['reviewNight'] != expected[k]:
            raise ReviewHold('HOLDOUT_TRUTH_SCOPE_CHANGED')
        gold_keys.add(k)
    seen, species, events = set(), [], []
    for row in answers:
        if not isinstance(row, dict) or set(row) != {'sourceSha256', 'start', 'end', 'answer'}:
            raise ReviewHold('HOLDOUT_ANSWER_INVALID')
        window = {k: row[k] for k in ('sourceSha256', 'start', 'end')}
        bound = model_window_suggestion(window, row['answer'])
        k = key(window)
        if k in seen or k not in expected:
            raise ReviewHold('HOLDOUT_ANSWER_SCOPE_CHANGED')
        seen.add(k)
        if not bound['inferenceMissing']:
            species.append(bound['speciesPrediction'])
            events.append(bound['eventWindowCandidate'])
    return {**plan, 'status': 'FROZEN_WINDOW_METRICS_ONLY',
            'species': evaluated_species_windows(truth, species),
            'events': evaluated_event_windows(truth, events),
            'modelExecutionVerified': False}
