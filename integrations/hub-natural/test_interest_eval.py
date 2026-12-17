"""Synthetic-only editorial evidence and holdout tests."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from interest_eval import (SCHEMA, ReviewHold, rank_reviewed,
                           rank_private_file, evaluated_detections, evaluated_species_windows, model_window_suggestion, evaluated_event_windows,
                           freeze_holdout_windows, evaluate_frozen_holdout)

SHA1=hashlib.sha256(b'fixture-capture').hexdigest()
SHA2=hashlib.sha256(b'fixture-vehicle-road').hexdigest()

def scene(sha=SHA1,start=1,end=4,event='capture',rating=None,reviewed=True,evidence='human_checked',visible=True):
    return {'sourceSha256':sha,'start':start,'end':end,'event':event,
            'reviewed':reviewed,'eventEvidence':evidence,'subjectVisible':visible,
            'editorial':rating if rating is not None else {'hook':4,'clarity':4,'action':4,'payoff':4,'surprise':2}}

class Tests(unittest.TestCase):
    def test_real_event_with_weak_visibility_cannot_outscore_good_clear_hook(self):
        clear=scene(); dark=scene(SHA2,start=5,end=8,rating={'hook':4,'clarity':1,'action':4,'payoff':4,'surprise':4})
        r=rank_reviewed({'schema':SCHEMA,'scenes':[dark,clear]})
        for mode, ranked in r['ranked'].items():
            self.assertEqual(ranked[0]['sourceSha256'], SHA1)
            self.assertGreater(ranked[0]['score'], ranked[1]['score'])
        self.assertEqual(r['publishingAllowed'],False)
        self.assertEqual(r['viralityCalibration'],'NOT_AVAILABLE_NO_POST_PERFORMANCE')

    def test_model_guesses_and_unknowns_are_not_reviewed_evidence(self):
        r=rank_reviewed({'schema':SCHEMA,'scenes':[scene(evidence='model_suggestion'),scene(SHA2,5,8,reviewed=False)]})
        self.assertEqual(r['reviewedEligible'],0)
        self.assertEqual(r['needsReview'],2)
        self.assertTrue(all(v == [] for v in r['ranked'].values()))

    def test_no_event_must_not_be_ranked_as_snake_scene(self):
        r=rank_reviewed({'schema':SCHEMA,'scenes':[scene(event='no_event')]})
        self.assertEqual(r['reviewedEligible'],0)

    def test_invalid_rating_and_bad_range_fail_closed(self):
        doc={'schema':SCHEMA,'scenes':[scene()]}
        changed=copy.deepcopy(doc)
        changed['scenes'][0]['editorial']['clarity']=7
        with self.assertRaisesRegex(ReviewHold,'EDITORIAL'):
            rank_reviewed(changed)
        changed=copy.deepcopy(doc)
        changed['scenes'][0]['end']=0
        with self.assertRaisesRegex(ReviewHold,'INTERVAL'):
            rank_reviewed(changed)

    def test_same_scene_repeated_fails_closed(self):
        with self.assertRaisesRegex(ReviewHold, 'DUPLICATE'):
            rank_reviewed({'schema':SCHEMA,'scenes':[scene(),scene()]})

    def test_file_never_rewrites_review_source_or_previous_output(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); i=root/'review.json';o=root/'score.json'
            i.write_text(json.dumps({'schema':SCHEMA,'scenes':[scene()]}))
            before=i.read_bytes()
            rank_private_file(i,o)
            self.assertEqual(i.read_bytes(),before)
            self.assertEqual(json.loads(o.read_text())['status'],'REVIEW_REQUIRED')
            with self.assertRaisesRegex(ReviewHold,'OUTPUT_ALREADY_EXISTS'):
                rank_private_file(i,o)
            with self.assertRaisesRegex(ReviewHold,'OUTPUT_MUST_NOT_OVERWRITE_SOURCE'):
                rank_private_file(i,i)

    def test_temporal_event_eval_counts_false_positive_and_miss(self):
        truth=[{'sourceSha256':SHA1,'start':10,'end':14,'event':'capture','reviewNight':'night-1','reviewed':True,'eventEvidence':'human_checked'},
               {'sourceSha256':SHA1,'start':20,'end':24,'event':'discovery','reviewNight':'night-1','reviewed':True,'eventEvidence':'human_checked'},
               {'sourceSha256':SHA2,'start':0,'end':9,'event':'no_event','reviewNight':'night-1','reviewed':True,'eventEvidence':'human_checked'}]
        predictions=[{'sourceSha256':SHA1,'start':11,'end':14,'event':'capture'},
                     {'sourceSha256':SHA2,'start':2,'end':5,'event':'capture'}]
        r=evaluated_detections(truth,predictions)
        self.assertEqual((r['truePositive'],r['falsePositive'],r['falseNegative']),(1,1,1))
        self.assertEqual((r['precision'],r['recall'],r['f1']),(0.5,0.5,0.5))
        self.assertEqual(r['status'],'INSUFFICIENT_INDEPENDENT_HOLDOUT')
        truth[0]['eventEvidence']='model_suggestion'
        with self.assertRaisesRegex(ReviewHold, 'UNVERIFIED_GROUND_TRUTH'):
            evaluated_detections(truth,predictions)


    def test_event_metrics_expose_missing_class_despite_perfect_capture(self):
        truth=[scene(SHA1,1,4,'capture'),scene(SHA1,5,8,'discovery'),
               scene(SHA2,0,9,'no_event')]
        result=evaluated_detections(truth,[scene(SHA1,1,4,'capture')])
        self.assertEqual(result['perEvent']['capture']['f1'],1.0)
        self.assertEqual(result['perEvent']['discovery']['recall'],0.0)
        self.assertEqual(result['perEvent']['discovery']['f1'],0.0)
        self.assertIsNone(result['perEvent']['observation']['f1'])
        self.assertEqual(result['speciesPresenceAccuracy'],'NOT_EVALUATED')

    def test_duplicate_truth_and_conflicting_nights_are_rejected(self):
        a=dict(scene(),reviewNight='night-1')
        with self.assertRaisesRegex(ReviewHold,'DUPLICATE_EVAL_TRUTH'):
            evaluated_detections([a,dict(a)],[])
        b=dict(scene(start=5,end=8),reviewNight='night-2')
        with self.assertRaisesRegex(ReviewHold,'EVAL_SOURCE_NIGHT_CONFLICT'):
            evaluated_detections([a,b],[])

    def test_coverage_never_certifies_independence(self):
        truth=[]
        for i in range(30):
            sha=hashlib.sha256(('synthetic-'+str(i)).encode()).hexdigest()
            night='night-'+str(i%5)
            truth.extend([dict(scene(sha,1,4,'capture'),reviewNight=night),
                          dict(scene(sha,5,8,'no_event'),reviewNight=night)])
        result=evaluated_detections(truth,truth)
        self.assertEqual(result['status'],'COVERAGE_ONLY_INDEPENDENCE_NOT_VERIFIED')
        self.assertEqual(result['declaredNights'],5)
        self.assertIsNone(result['independentNights'])
        self.assertEqual(result['holdoutIndependence'],'NOT_VERIFIED')
        truth[0].pop('reviewNight')
        result=evaluated_detections(truth,truth)
        self.assertEqual(result['status'],'INSUFFICIENT_INDEPENDENT_HOLDOUT')
        self.assertEqual(result['missingNightLabels'],1)

    def test_invalid_night_and_truth_container_fail_closed(self):
        with self.assertRaisesRegex(ReviewHold,'EVAL_NIGHT_INVALID'):
            evaluated_detections([dict(scene(),reviewNight=' ')],[])
        with self.assertRaisesRegex(ReviewHold,'EVAL_INPUT_INVALID'):
            evaluated_detections(None,[])

    def test_overlapping_events_require_maximum_cardinality_not_greedy_iou(self):
        truth = [scene(SHA1, 0, 10), scene(SHA1, 5, 15)]
        predictions = [scene(SHA1, 1, 11), scene(SHA1, 0, 5)]
        for t in (truth, truth[::-1]):
            for p in (predictions, predictions[::-1]):
                result = evaluated_detections(t, p)
                self.assertEqual((result['truePositive'], result['falsePositive'], result['falseNegative']), (2, 0, 0))
                self.assertEqual(result['perEvent']['capture']['f1'], 1.0)
                self.assertEqual(result['holdoutIndependence'], 'NOT_VERIFIED')

    def test_matching_does_not_reuse_truth_or_cross_source_or_event(self):
        truth = [scene(SHA1, 0, 10)]
        predictions = [scene(SHA1, 0, 10), scene(SHA1, 0, 10),
                       scene(SHA2, 0, 10), scene(SHA1, 0, 10, 'discovery')]
        result = evaluated_detections(truth, predictions)
        self.assertEqual((result['truePositive'], result['falsePositive'], result['falseNegative']), (1, 3, 0))
        self.assertEqual(result['perEvent']['discovery']['falsePositive'], 1)


    def test_species_window_metrics_penalize_abstentions_and_missing_predictions(self):
        def window(start, label):
            return dict(sourceSha256=SHA1, start=start, end=start+1,
                        species=label, reviewed=True, speciesEvidence='human_checked',
                        reviewNight='synthetic-night')
        truth=[window(i, label) for i,label in enumerate(
            ['habu','habu','habu','not_habu','not_habu','not_habu','unknown'])]
        predictions=[dict(truth[i], species=label) for i,label in
                     [(0,'habu'),(1,'unknown'),(3,'habu'),(4,'not_habu'),(6,'habu')]]
        r=evaluated_species_windows(truth,predictions)
        self.assertEqual((r['truePositive'],r['falsePositive'],r['trueNegative'],r['falseNegative']), (1,1,1,0))
        self.assertEqual((r['abstainedPositive'],r['abstainedNegative'],r['missingPredictions']), (2,1,2))
        self.assertEqual((r['precision'],r['strictRecall'],r['strictSpecificity'],r['strictAccuracy']), (.5,.3333,.3333,.3333))
        self.assertEqual(r['knownTruthCoverage'], .5)
        self.assertEqual(r['unknownTruth'],1)
        self.assertEqual(r['holdoutIndependence'],'NOT_VERIFIED')
        self.assertFalse(r['productionApproved'])

    def test_species_windows_require_human_species_evidence_and_exact_scope(self):
        a=dict(scene(),species='habu',speciesEvidence='human_checked',reviewNight='night-1')
        with self.assertRaisesRegex(ReviewHold,'SPECIES_TRUTH_UNVERIFIED'):
            evaluated_species_windows([dict(a,speciesEvidence='model_suggestion')],[])
        with self.assertRaisesRegex(ReviewHold,'SPECIES_WINDOW_DUPLICATE'):
            evaluated_species_windows([a,a],[])
        with self.assertRaisesRegex(ReviewHold,'SPECIES_WINDOW_OVERLAP'):
            evaluated_species_windows([a,dict(a,start=2,end=5)],[])
        with self.assertRaisesRegex(ReviewHold,'SPECIES_PREDICTION_OUT_OF_SCOPE'):
            evaluated_species_windows([a],[dict(a,sourceSha256=SHA2)])
        with self.assertRaisesRegex(ReviewHold,'SPECIES_WINDOW_DUPLICATE'):
            evaluated_species_windows([a],[a,a])

    def test_species_unknown_truth_not_a_negative_and_event_not_species(self):
        a=dict(scene(event='capture'),species='unknown',speciesEvidence='human_checked',reviewNight='night-1')
        r=evaluated_species_windows([a],[dict(a,species='habu')])
        self.assertEqual((r['unknownTruth'],r['labeledNegative'],r['falsePositive']),(1,0,0))
        self.assertIsNone(r['strictAccuracy'])
        b=dict(a); b.pop('species')
        with self.assertRaisesRegex(ReviewHold,'SPECIES_LABEL_INVALID'):
            evaluated_species_windows([b],[])
        c=dict(a,start=5,end=8,reviewNight='night-2')
        with self.assertRaisesRegex(ReviewHold,'SPECIES_NIGHT_CONFLICT'):
            evaluated_species_windows([a,c],[])


    def test_variant_hooks_choose_distinct_reviewed_event_themes(self):
        r=rank_reviewed({'schema':SCHEMA,'scenes':[
            scene(SHA1,0,3,'capture'),scene(SHA1,3,6,'discovery'),
            scene(SHA1,6,9,'observation')]})['variantHooks']
        self.assertEqual(r['status'],'CANDIDATES_FOR_HUMAN_REVIEW')
        self.assertEqual([r['openings'][k]['event'] for k in ('A_challenge','B_discovery','C_wildlife')],
                         ['capture','discovery','observation'])
        self.assertEqual(r['overlappingThemes'],[])
        self.assertFalse(r['rendered'])
        self.assertFalse(r['publishingAllowed'])

    def test_variant_hooks_hold_missing_or_unreviewed_themes(self):
        r=rank_reviewed({'schema':SCHEMA,'scenes':[
            scene(),scene(SHA2,0,2,'discovery',evidence='model_suggestion'),
            scene(SHA2,2,4,'observation',rating={'hook':4,'clarity':1,'action':4,'payoff':4,'surprise':4})]})['variantHooks']
        self.assertEqual(r['status'],'HOLD')
        self.assertEqual(r['missingThemes'],['B_discovery','C_wildlife'])
        self.assertIsNone(r['openings']['B_discovery'])

    def test_variant_hooks_hold_overlapping_source_intervals(self):
        r=rank_reviewed({'schema':SCHEMA,'scenes':[
            scene(SHA1,0,4,'capture'),scene(SHA1,3,6,'discovery'),
            scene(SHA2,3,6,'closeup')]})['variantHooks']
        self.assertEqual(r['status'],'HOLD')
        self.assertEqual(r['missingThemes'],[])
        self.assertEqual(r['overlappingThemes'],[['A_challenge','B_discovery']])


    def test_variant_hooks_use_alternative_when_top_conflicts(self):
        lower = {'hook':3,'clarity':3,'action':3,'payoff':3,'surprise':2}
        scenes = [scene(SHA1,0,4,'capture'),
                  scene(SHA1,3,6,'discovery'),
                  scene(SHA2,0,2,'discovery',rating=lower),
                  scene(SHA2,3,6,'closeup')]
        for ordered in (scenes, list(reversed(scenes))):
            r = rank_reviewed({'schema':SCHEMA,'scenes':ordered})['variantHooks']
            self.assertEqual(r['status'],'CANDIDATES_FOR_HUMAN_REVIEW')
            self.assertEqual(r['openings']['B_discovery']['sourceSha256'], SHA2)
            self.assertEqual(r['overlappingThemes'], [])
            self.assertFalse(r['publishingAllowed'])
            self.assertFalse(r['rendered'])

    def test_variant_hooks_backtrack_challenge_when_no_discovery_fits(self):
        lower = {'hook':3,'clarity':3,'action':3,'payoff':3,'surprise':2}
        scenes = [scene(SHA1,0,4,'capture'), scene(SHA1,3,6,'discovery'),
                  scene(SHA2,0,2,'capture',rating=lower), scene(SHA2,3,6,'observation')]
        r = rank_reviewed({'schema':SCHEMA,'scenes':scenes})['variantHooks']
        self.assertEqual(r['status'],'CANDIDATES_FOR_HUMAN_REVIEW')
        self.assertEqual(r['openings']['A_challenge']['sourceSha256'], SHA2)
        self.assertFalse(r['publishingAllowed'])


    def test_model_window_suggestion_keeps_provenance_unreviewed(self):
        window = {'sourceSha256': SHA1, 'start': 1, 'end': 4}
        result = model_window_suggestion(window, {'species': 'habu', 'event': 'capture'})
        self.assertEqual(result['speciesPrediction'], dict(window, species='habu', reviewed=False,
                                                           speciesEvidence='model_suggestion'))
        self.assertEqual(result['eventWindowCandidate'], dict(window, event='capture', reviewed=False,
                                                              eventEvidence='model_window_suggestion',
                                                              temporalEventBoundariesVerified=False))
        self.assertFalse(result['publishingAllowed'])
        self.assertFalse(result['temporalEventBoundariesVerified'])
        self.assertFalse(result['inferenceMissing'])
        with self.assertRaisesRegex(ReviewHold, 'SPECIES_TRUTH_UNVERIFIED'):
            evaluated_species_windows([result['speciesPrediction']], [])
        with self.assertRaisesRegex(ReviewHold, 'UNVERIFIED_GROUND_TRUTH'):
            evaluated_detections([result['eventWindowCandidate']], [])
        gold = dict(window, species='habu', reviewed=True, speciesEvidence='human_checked', reviewNight='fixture')
        self.assertEqual(evaluated_species_windows([gold], [result['speciesPrediction']])['truePositive'], 1)

    def test_event_window_candidate_cannot_be_scored_as_localized_detection(self):
        window = {'sourceSha256': SHA1, 'start': 1, 'end': 4}
        gold = dict(window, event='capture', reviewed=True, eventEvidence='human_checked', reviewNight='fixture')
        candidate = model_window_suggestion(window, {'species': 'habu', 'event': 'capture'})['eventWindowCandidate']
        for item in (candidate, {k: v for k, v in candidate.items() if k != 'temporalEventBoundariesVerified'},
                     {k: v for k, v in candidate.items() if k != 'eventEvidence'}):
            with self.subTest(item=item), self.assertRaisesRegex(ReviewHold, 'EVENT_WINDOW_NOT_LOCALIZED'):
                evaluated_detections([gold], [item])
        # Existing explicit interval predictions retain the original IoU behavior.
        localized = dict(window, event='capture')
        self.assertEqual(evaluated_detections([gold], [localized])['truePositive'], 1)

    def test_model_window_suggestion_missing_is_unknown_not_negative(self):
        window = {'sourceSha256': SHA1, 'start': 1, 'end': 4}
        result = model_window_suggestion(window, None)
        self.assertTrue(result['inferenceMissing'])
        self.assertEqual(result['speciesPrediction']['species'], 'unknown')
        self.assertEqual(result['eventWindowCandidate']['event'], 'unknown')
        gold = dict(window, species='habu', reviewed=True, speciesEvidence='human_checked', reviewNight='fixture')
        metrics = evaluated_species_windows([gold], [result['speciesPrediction']])
        self.assertEqual(metrics['abstainedPositive'], 1)
        self.assertEqual(metrics['strictRecall'], 0)

    def test_model_window_suggestion_rejects_generic_scores_and_spoofed_provenance(self):
        window = {'sourceSha256': SHA1, 'start': 1, 'end': 4}
        for answer in ({'observation': 'fixture', 'interest': 3}, {'species': 'habu', 'event': 'capture', 'reviewed': True},
                       {'species': 'habu', 'event': 'capture', 'sourceSha256': SHA2},
                       {'species': 'habu', 'event': 'capture', 'start': 0},
                       {'species': ['habu'], 'event': 'capture'}, {'species': 'habu', 'event': {}},
                       {'species': 'snake', 'event': 'capture'}, {'species': 'habu', 'event': 'fake'}):
            with self.subTest(answer=answer), self.assertRaisesRegex(ReviewHold, 'MODEL_ANSWER_INVALID'):
                model_window_suggestion(window, answer)
        for bad_window in (dict(window, start=True), dict(window, end=122), dict(window, end=1),
                           dict(window, sourceSha256='wrong'), dict(window, reviewed=True)):
            with self.subTest(window=bad_window), self.assertRaisesRegex(ReviewHold, 'MODEL_WINDOW_INVALID'):
                model_window_suggestion(bad_window, None)



    def test_event_window_eval_measures_classification_not_localization(self):
        labels = ['capture', 'capture', 'discovery', 'observation', 'no_event', 'unknown']
        windows = [dict(sourceSha256=SHA1, start=i, end=i+1) for i in range(len(labels))]
        gold = [dict(w, event=label, reviewed=True, eventEvidence='human_checked',
                     reviewNight='fixture') for w, label in zip(windows, labels)]
        predictions = [model_window_suggestion(windows[i], dict(species='unknown', event=label))['eventWindowCandidate']
                       for i, label in [(0,'capture'),(2,'capture'),(3,'unknown'),(4,'no_event'),(5,'capture')]]
        r = evaluated_event_windows(gold, predictions)
        self.assertEqual((r['knownTruth'], r['unknownTruth'], r['missingPredictions'], r['abstainedKnown']), (5,1,1,2))
        self.assertEqual((r['strictAccuracy'], r['knownTruthCoverage']), (.4,.6))
        capture = r['perEvent']['capture']
        self.assertEqual((capture['truePositive'], capture['falsePositive'], capture['falseNegative']), (1,1,1))
        self.assertEqual((capture['precision'], capture['strictRecall'], capture['strictF1']), (.5,.5,.5))
        self.assertEqual(r['confusion']['discovery']['capture'], 1)
        self.assertEqual(r['perEvent']['no_event']['strictRecall'], 1)
        self.assertFalse(r['temporalEventBoundariesVerified'])
        self.assertFalse(r['productionApproved'])
        self.assertFalse(r['publishingAllowed'])
        self.assertIsNone(r['independentNights'])

    def test_event_window_eval_rejects_unreviewed_gold_and_scope_errors(self):
        w = dict(sourceSha256=SHA1, start=1, end=4)
        gold = dict(w, event='discovery', reviewed=True, eventEvidence='human_checked', reviewNight='fixture')
        pred = model_window_suggestion(w, None)['eventWindowCandidate']
        for truth, predictions, reason in [
            ([dict(gold, reviewed=False)], [], 'TRUTH_UNVERIFIED'),
            ([gold], [dict(pred, sourceSha256=SHA2)], 'OUT_OF_SCOPE'),
            ([gold,gold], [], 'DUPLICATE'),
            ([gold], [pred,pred], 'DUPLICATE'),
            ([gold,dict(gold,start=2,end=5)], [], 'OVERLAP'),
            ([gold,dict(gold,start=4,end=5,reviewNight='other')], [], 'NIGHT_CONFLICT'),
            ([gold], [dict(pred, reviewed=True)], 'PREDICTION_PROVENANCE_INVALID'),
            ([gold], [{k:v for k,v in pred.items() if k != 'eventEvidence'}], 'PREDICTION_PROVENANCE_INVALID'),
            ([gold], [dict(pred,event={})], 'LABEL_INVALID'),
        ]:
            with self.subTest(reason=reason), self.assertRaisesRegex(ReviewHold, reason):
                evaluated_event_windows(truth, predictions)

    def test_event_window_eval_never_counts_unknown_gold_as_negative(self):
        w = dict(sourceSha256=SHA1, start=1, end=4)
        gold = dict(w, event='unknown', reviewed=True, eventEvidence='human_checked', reviewNight='fixture')
        pred = model_window_suggestion(w, dict(species='unknown', event='capture'))['eventWindowCandidate']
        r = evaluated_event_windows([gold], [pred])
        self.assertIsNone(r['strictAccuracy'])
        self.assertEqual(r['perEvent']['capture']['falsePositive'], 0)
        self.assertEqual(r['declaredNights'], 0)




    def test_frozen_holdout_rejects_leakage_and_plan_changes(self):
        dev = [dict(sourceSha256=SHA1, reviewNight='dev')]
        windows = [dict(sourceSha256=SHA2, reviewNight='future', start=0, end=2),
                   dict(sourceSha256=SHA2, reviewNight='future', start=2, end=4)]
        digest = freeze_holdout_windows(dev, windows, SHA1)['planSha256']
        self.assertEqual(digest, freeze_holdout_windows(dev, windows[::-1], SHA1)['planSha256'])
        self.assertNotEqual(digest, freeze_holdout_windows(dev, windows, SHA2)['planSha256'])
        for changed, reason in [
            ([dict(windows[0], sourceSha256=SHA1)], 'LEAKAGE'),
            ([dict(windows[0], reviewNight='dev')], 'LEAKAGE'),
            ([windows[0], dict(windows[1], start=1)], 'OVERLAP'),
            ([windows[0], dict(windows[1], reviewNight='other')], 'NIGHT_CONFLICT'),
            ([dict(windows[0], event='capture')], 'ROW_INVALID'),
        ]:
            with self.subTest(reason=reason), self.assertRaisesRegex(ReviewHold, reason):
                freeze_holdout_windows(dev, changed, SHA1)
        with self.assertRaisesRegex(ReviewHold, 'PLAN_CHANGED'):
            evaluate_frozen_holdout(dev, windows[:1], SHA1, digest, [], [])

    def test_frozen_holdout_scores_all_windows_and_rejects_scope_changes(self):
        dev = [dict(sourceSha256=SHA1, reviewNight='dev')]
        windows = [dict(sourceSha256=SHA2, reviewNight='future', start=i, end=i+1) for i in range(3)]
        digest = freeze_holdout_windows(dev, windows, SHA1)['planSha256']
        gold = [dict(w, species=s, event=e, reviewed=True, speciesEvidence='human_checked',
                     eventEvidence='human_checked') for w, (s,e) in zip(windows,
                     [('habu','capture'), ('habu','discovery'), ('not_habu','no_event')])]
        answers = [dict(sourceSha256=SHA2, start=0, end=1, answer=dict(species='habu', event='capture')),
                   dict(sourceSha256=SHA2, start=1, end=2, answer=None)]
        result = evaluate_frozen_holdout(dev, windows, SHA1, digest, gold, answers)
        self.assertEqual(result['species']['strictRecall'], .5)
        self.assertEqual(result['events']['strictAccuracy'], .3333)
        self.assertEqual(result['species']['missingPredictions'], 2)
        self.assertFalse(result['modelExecutionVerified'])
        self.assertFalse(result['publishingAllowed'])
        self.assertEqual(result['holdoutIndependence'], 'NOT_VERIFIED')
        for bad_gold, bad_answers, reason in [
            (gold[:2], answers, 'SUBMISSION_INVALID'),
            ([gold[0], gold[0], gold[2]], answers, 'TRUTH_SCOPE_CHANGED'),
            ([dict(gold[0], reviewNight='other'), *gold[1:]], answers, 'TRUTH_SCOPE_CHANGED'),
            (gold, [answers[0], answers[0]], 'ANSWER_SCOPE_CHANGED'),
            (gold, [dict(answers[0], start=3, end=4)], 'ANSWER_SCOPE_CHANGED'),
            (gold, [dict(answers[0], reviewed=True)], 'ANSWER_INVALID'),
        ]:
            with self.subTest(reason=reason), self.assertRaisesRegex(ReviewHold, reason):
                evaluate_frozen_holdout(dev, windows, SHA1, digest, bad_gold, bad_answers)


if __name__=='__main__': unittest.main()
