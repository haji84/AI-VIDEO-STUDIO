"""Synthetic media only. No Google credentials, no outside video, no posting."""
import contextlib
import hashlib
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from drive_intake import Hold
from new_arrival_job import run_once,SCHEMA

FOLDER='SyntheticInboxFake0000001'

class Client:
    def __init__(self, data):
        self.data=data;self.calls=0;self.list_calls=0;self.meta={'id':'syntheticFile00000001','mimeType':'video/mp4',
        'md5Checksum':hashlib.md5(data).hexdigest(),'size':str(len(data)),
        'version':'1','modifiedTime':'2026-01-01T00:00:00Z','trashed':False,'parents':[FOLDER]}
    def list_files(self, folder):
        self.list_calls += 1
        if folder!=FOLDER:raise AssertionError
        return [self.meta.copy()]
    def file_metadata(self, file_id):
        if file_id!=self.meta['id']:raise AssertionError
        return self.meta.copy()
    def media(self, file_id):
        self.calls+=1
        return contextlib.closing(io.BytesIO(self.data))

class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.src=tempfile.TemporaryDirectory(); cls.addPath=Path(cls.src.name)/'fixture.mp4'
        subprocess.run(['ffmpeg','-hide_banner','-y','-v','error','-f','lavfi','-i','color=c=black:s=320x180:r=25:d=2',
                        '-c:v','libx264','-pix_fmt','yuv420p',str(cls.addPath)],check=True)
        cls.bytes=cls.addPath.read_bytes()
    @classmethod
    def tearDownClass(cls):cls.src.cleanup()
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.addCleanup(self.t.cleanup)
        r=Path(self.t.name)
        self.inbox=r/'private'/'media';self.state=r/'private'/'state.json'
        self.cat=r/'private'/'catalog.json';self.queue=r/'private'/'queue.json'
        self.client=Client(self.bytes)
    def run_job(self):return run_once(self.client,FOLDER,self.inbox,self.state,self.cat,self.queue)
    def test_first_new_arrival_then_repeat_without_second_download(self):
        first=self.run_job();self.assertEqual(first['newImports'],1)
        self.assertEqual(first['draftsMade'],0)
        self.assertEqual(first['queuePending'],1)
        q=json.loads(self.queue.read_text())
        self.assertEqual(q['schema'],SCHEMA)
        self.assertEqual(q['assets'][0]['sceneStatus'],'NEEDS_SEMANTIC_REVIEW')
        self.assertEqual(q['semanticRecognition'],'NOT_PERFORMED')
        self.assertEqual(q['publishing'],'NOT_PERFORMED')
        self.assertEqual(self.client.calls,1)
        self.assertEqual(self.run_job()['newImports'],0)
        self.assertEqual(self.client.calls,1)
        self.assertEqual(hashlib.sha256(next(self.inbox.glob('owner_*.mp4')).read_bytes()).hexdigest(),
                         hashlib.sha256(self.bytes).hexdigest())
    def test_repeated_schedule_does_not_enqueue_same_asset_again(self):
        first = self.run_job()
        self.assertEqual(first['newlyQueued'], 1)
        before = self.queue.read_bytes()
        second = self.run_job()
        self.assertEqual(second['newlyQueued'], 0)
        self.assertEqual(second['queuePending'], 1)
        self.assertEqual(self.client.calls, 1)
        after = json.loads(self.queue.read_text())
        self.assertEqual(after['assets'], json.loads(before)['assets'])

    def test_untracked_local_video_cannot_poison_first_queue(self):
        self.inbox.mkdir(parents=True, mode=0o700)
        extra = self.inbox / 'untracked.mp4'
        extra.write_bytes(self.bytes)
        extra.chmod(0o600)
        with self.assertRaisesRegex(Hold, 'SCAN_SOURCE_WITHOUT_INTAKE_RECEIPT'):
            self.run_job()
        self.assertFalse(self.queue.exists())
        self.assertFalse(self.cat.exists())
        self.assertEqual(extra.read_bytes(), self.bytes)
        self.assertEqual(self.client.calls, 1)
        # Owner moves the untracked copy out of the managed INBOX.
        extra.rename(Path(self.t.name) / 'preserved.mp4')
        resumed = self.run_job()
        self.assertEqual(resumed['newlyQueued'], 1)
        self.assertEqual(resumed['queuePending'], 1)
        rows = json.loads(self.cat.read_text(encoding='utf-8'))['assets']
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['sha256'], hashlib.sha256(self.bytes).hexdigest())
        self.assertEqual(self.client.calls, 1)
        self.assertEqual(self.run_job()['newlyQueued'], 0)

    def test_untracked_local_video_cannot_replace_existing_queue(self):
        self.run_job()
        before = self.queue.read_bytes()
        before_catalog = self.cat.read_bytes()
        extra = self.inbox / '000-untracked.mp4'
        extra.write_bytes(self.bytes)
        extra.chmod(0o600)
        with self.assertRaisesRegex(Hold, 'SCAN_SOURCE_WITHOUT_INTAKE_RECEIPT'):
            self.run_job()
        self.assertEqual(self.queue.read_bytes(), before)
        self.assertEqual(self.cat.read_bytes(), before_catalog)
        self.assertEqual(extra.read_bytes(), self.bytes)
        extra.rename(Path(self.t.name) / 'preserved.mp4')
        self.assertEqual(self.run_job()['newlyQueued'], 0)
        self.assertEqual(self.client.calls, 1)

    def test_parallel_job_is_blocked_before_source_or_queue_changes(self):
        from drive_intake import _single_writer
        with _single_writer(self.queue):
            with self.assertRaisesRegex(Hold, 'INTAKE_ALREADY_RUNNING'):
                self.run_job()
        self.assertEqual(self.client.calls, 0)
        self.assertFalse(self.queue.exists())
        self.assertEqual(self.run_job()['newlyQueued'], 1)
        self.assertEqual(self.client.calls, 1)

    def test_job_restart_after_crash_before_scan_keeps_original_and_queues_once(self):
        from unittest import mock
        with mock.patch('new_arrival_job.pipeline.scan',
                        side_effect=RuntimeError('simulated-stop-before-queue')):
            with self.assertRaisesRegex(RuntimeError, 'simulated-stop-before-queue'):
                self.run_job()
        self.assertEqual(self.client.calls, 1)
        self.assertFalse(self.queue.exists())
        restarted = self.run_job()
        self.assertEqual(restarted['newImports'], 0)
        self.assertEqual(restarted['newlyQueued'], 1)
        self.assertEqual(self.client.calls, 1)
        self.assertEqual(self.run_job()['newlyQueued'], 0)

    def test_hard_killed_queue_worker_can_restart_without_manual_unlock(self):
        import sys
        script = ("import os, sys\n"
                  "from drive_intake import _single_writer\n"
                  "with _single_writer(sys.argv[1]):\n"
                  "    os._exit(23)\n")
        child = subprocess.run([sys.executable, "-c", script, str(self.queue)],
                               cwd=str(Path(__file__).resolve().parent),
                               capture_output=True, timeout=10)
        self.assertEqual(child.returncode, 23, child.stderr)
        self.assertEqual(self.run_job()['newlyQueued'], 1)
        self.assertEqual(self.client.calls, 1)


    def test_independent_process_hard_crash_then_new_arrival_then_idempotent_replay(self):
        """Five separate worker processes and two actual FFmpeg-made synthetic MP4s.

        Process 1 dies after committing the first media file but before state.
        Process 2 independently reattaches media without downloading it.
        Process 3 dies after committing the new catalog but before queue publication.
        Process 4 recovers the second pending item without downloading again.
        Process 5 reruns with both files and downloads neither. No OAuth/post.
        """
        import sys
        second = Path(self.t.name) / 'second_synthetic.mp4'
        subprocess.run([
            'ffmpeg', '-hide_banner', '-y', '-v', 'error',
            '-f', 'lavfi', '-i', 'color=c=red:s=320x180:r=25:d=2',
            '-c:v', 'libx264', '-pix_fmt', 'yuv420p', str(second)
        ], check=True, timeout=30)
        source1 = self.addPath
        self.assertNotEqual(hashlib.sha256(source1.read_bytes()).hexdigest(),
                            hashlib.sha256(second.read_bytes()).hexdigest())
        script = r'''
import contextlib, hashlib, io, json, os, sys
from pathlib import Path
import drive_intake
import new_arrival_job
from new_arrival_job import run_once
from test_new_arrival_job import FOLDER

media1 = Path(sys.argv[1]).read_bytes()
media2 = Path(sys.argv[2]).read_bytes()
root = Path(sys.argv[3])
stage = sys.argv[4]
inbox = root / "private" / "media"
state = root / "private" / "state.json"
catalog = root / "private" / "catalog.json"
queue = root / "private" / "queue.json"
entries = [("syntheticFile00000001", media1)]
if stage in ("die_catalog", "arrival", "repeat"):
    entries.append(("syntheticFile00000002", media2))

class DiskDrive:
    def __init__(self):
        self.downloads = []
        self.data = dict(entries)
        self.meta = {
            file_id: {
                "id": file_id, "mimeType": "video/mp4",
                "md5Checksum": hashlib.md5(data).hexdigest(),
                "size": str(len(data)), "version": "1",
                "modifiedTime": "2026-01-01T00:00:00Z",
                "trashed": False, "parents": [FOLDER]
            } for file_id, data in entries
        }
    def list_files(self, folder_id):
        assert folder_id == FOLDER
        return [dict(entry) for entry in self.meta.values()]
    def file_metadata(self, file_id):
        return dict(self.meta[file_id])
    def media(self, file_id):
        if stage in ("recover", "arrival", "repeat") or (stage == "die_catalog" and file_id == "syntheticFile00000001"):
            raise AssertionError("PREVIOUS_MEDIA_WAS_DOWNLOADED_AGAIN")
        self.downloads.append(file_id)
        return contextlib.closing(io.BytesIO(self.data[file_id]))

client = DiskDrive()
if stage == "die":
    original = drive_intake._atomic_json
    def hard_exit_after_media_rename(path, value):
        if Path(path) == state:
            os._exit(39)
        return original(path, value)
    drive_intake._atomic_json = hard_exit_after_media_rename
if stage == "die_catalog":
    original_queue_write = new_arrival_job._atomic_json
    def hard_exit_before_queue(path, value):
        if Path(path) == queue:
            assert client.downloads == ["syntheticFile00000002"]
            os._exit(40)
        return original_queue_write(path, value)
    new_arrival_job._atomic_json = hard_exit_before_queue
result = run_once(client, FOLDER, inbox, state, catalog, queue)
print(json.dumps({"result": result, "downloads": client.downloads}))
'''
        def invoke(stage):
            return subprocess.run([
                sys.executable, '-c', script, str(source1), str(second),
                str(self.t.name), stage
            ], cwd=str(Path(__file__).resolve().parent),
                capture_output=True, text=True, timeout=30)

        crashed = invoke('die')
        self.assertEqual(crashed.returncode, 39, crashed.stderr)
        self.assertFalse(self.state.exists())
        self.assertFalse(self.queue.exists())
        self.assertEqual(len(list(self.inbox.glob('owner_*.mp4'))), 1)
        self.assertTrue(Path(str(self.state) + '.lock').is_file())

        recovered = invoke('recover')
        self.assertEqual(recovered.returncode, 0, recovered.stderr)
        first = json.loads(recovered.stdout)
        self.assertEqual(first['downloads'], [])
        self.assertEqual(first['result']['newImports'], 1)
        self.assertEqual(first['result']['newlyQueued'], 1)

        old_queue = self.queue.read_bytes()
        crashed_after_catalog = invoke('die_catalog')
        self.assertEqual(crashed_after_catalog.returncode, 40, crashed_after_catalog.stderr)
        self.assertEqual(self.queue.read_bytes(), old_queue)
        self.assertEqual(len(json.loads(self.state.read_text())['assets']), 2)
        catalog_rows = json.loads(self.cat.read_text())['assets']
        self.assertEqual({row['sha256'] for row in catalog_rows}, {
            hashlib.sha256(source1.read_bytes()).hexdigest(),
            hashlib.sha256(second.read_bytes()).hexdigest(),
        })
        self.assertEqual(len(catalog_rows), 2)
        self.assertEqual(len(list(self.inbox.glob('owner_*.mp4'))), 2)

        arrived = invoke('arrival')
        self.assertEqual(arrived.returncode, 0, arrived.stderr)
        second_run = json.loads(arrived.stdout)
        self.assertEqual(second_run['downloads'], [])
        self.assertEqual(second_run['result']['newImports'], 0)
        self.assertEqual(second_run['result']['newlyQueued'], 1)
        self.assertEqual(second_run['result']['queuePending'], 2)

        repeated = invoke('repeat')
        self.assertEqual(repeated.returncode, 0, repeated.stderr)
        last = json.loads(repeated.stdout)
        self.assertEqual(last['downloads'], [])
        self.assertEqual(last['result']['newImports'], 0)
        self.assertEqual(last['result']['newlyQueued'], 0)
        self.assertEqual(last['result']['queuePending'], 2)
        self.assertEqual(json.loads(self.queue.read_text())['publishing'], 'NOT_PERFORMED')
        originals = sorted(self.inbox.glob('owner_*.mp4'))
        self.assertEqual(len(originals), 2)
        saved_sha = {hashlib.sha256(p.read_bytes()).hexdigest() for p in originals}
        expected_sha = {hashlib.sha256(source1.read_bytes()).hexdigest(),
                        hashlib.sha256(second.read_bytes()).hexdigest()}
        self.assertEqual(saved_sha, expected_sha)

    def test_unexpected_queue_status_mutation_fails_closed(self):
        self.run_job()
        doc = json.loads(self.queue.read_text())
        doc['assets'][0]['sceneStatus'] = 'APPROVED_WITHOUT_EVIDENCE'
        self.queue.write_text(json.dumps(doc))
        with self.assertRaisesRegex(Hold, 'PREVIOUS_QUEUE_SOURCE_OR_STATUS_CHANGED'):
            self.run_job()

    def test_corrupted_existing_original_cannot_erase_pending_review(self):
        self.run_job()
        before = self.queue.read_bytes()
        source = next(self.inbox.glob('owner_*.mp4'))
        source.write_bytes(b'corruption')
        with self.assertRaisesRegex(Hold, 'PREVIOUS_QUEUED_SOURCE_MISSING_OR_CHANGED'):
            self.run_job()
        self.assertEqual(self.queue.read_bytes(), before)
        self.assertEqual(self.client.calls, 1)
        # Restoring the exact synthetic original must resume without
        # downloading again or inventing a second review item.
        source.write_bytes(self.bytes)
        recovered = self.run_job()
        self.assertEqual(recovered['newlyQueued'], 0)
        self.assertEqual(recovered['queuePending'], 1)
        self.assertEqual(self.client.calls, 1)

    def test_queue_source_sha_is_verified_before_any_drive_or_scan(self):
        """A queued original changing on disk must block network and all writes."""
        from unittest import mock
        self.run_job()
        source = next(self.inbox.glob('owner_*.mp4'))
        before_queue = self.queue.read_bytes()
        before_state = self.state.read_bytes()
        before_catalog = self.cat.read_bytes()

        for label, replacement in [('changed_bytes', b'tampered-original'),
                                   ('truncated', self.bytes[:32]),
                                   ('missing', None)]:
            with self.subTest(label=label):
                if replacement is None:
                    source.unlink(missing_ok=True)
                else:
                    source.write_bytes(replacement)
                self.client.calls = 0
                self.client.list_calls = 0
                with mock.patch('new_arrival_job.pipeline.scan',
                                side_effect=AssertionError('SCAN_BEFORE_SOURCE_PREFLIGHT')):
                    with self.assertRaisesRegex(Hold, 'PREVIOUS_QUEUED_SOURCE_MISSING_OR_CHANGED'):
                        self.run_job()
                self.assertEqual(self.client.list_calls, 0)
                self.assertEqual(self.client.calls, 0)
                self.assertEqual(self.queue.read_bytes(), before_queue)
                self.assertEqual(self.state.read_bytes(), before_state)
                self.assertEqual(self.cat.read_bytes(), before_catalog)

        # Exact restoration resumes without re-downloading or queue expansion.
        source.write_bytes(self.bytes)
        source.chmod(0o600)
        self.client.calls = 0
        self.client.list_calls = 0
        recovered = self.run_job()
        self.assertEqual(recovered['newlyQueued'], 0)
        self.assertEqual(recovered['queuePending'], 1)
        self.assertEqual(self.client.calls, 0)
        self.assertEqual(self.client.list_calls, 1)

    @unittest.skipIf(__import__('os').name == 'nt', 'Symlink creation is privilege-dependent on Windows')
    def test_queue_source_symlink_is_refused_before_drive(self):
        self.run_job()
        source = next(self.inbox.glob('owner_*.mp4'))
        outside = Path(self.t.name) / 'elsewhere.mp4'
        outside.write_bytes(source.read_bytes())
        original = source.read_bytes()
        source.unlink()
        source.symlink_to(outside)
        self.client.calls = 0
        self.client.list_calls = 0
        with self.assertRaisesRegex(Hold, 'PREVIOUS_QUEUED_SOURCE_MISSING_OR_CHANGED'):
            self.run_job()
        self.assertEqual(self.client.calls, 0)
        self.assertEqual(self.client.list_calls, 0)
        self.assertTrue(source.is_symlink())
        source.unlink()
        source.write_bytes(original)
        source.chmod(0o600)
        self.assertEqual(self.run_job()['newlyQueued'], 0)

    def test_deleted_original_cannot_silently_clear_existing_queue(self):
        self.run_job()
        before = self.queue.read_bytes()
        source = next(self.inbox.glob('owner_*.mp4'))
        source.unlink()
        with self.assertRaisesRegex(Hold, 'PREVIOUS_QUEUED_SOURCE_MISSING_OR_CHANGED'):
            self.run_job()
        self.assertEqual(self.queue.read_bytes(), before)
        self.assertEqual(self.client.calls, 1)

    def test_partial_scan_cannot_prune_pending_queue(self):
        from unittest import mock
        self.run_job()
        before = self.queue.read_bytes()
        before_catalog = self.cat.read_bytes()
        with mock.patch('new_arrival_job.pipeline.scan', return_value=[]):
            with self.assertRaisesRegex(Hold, 'PREVIOUS_QUEUED_SOURCE_NOT_VISIBLE'):
                self.run_job()
        self.assertEqual(self.queue.read_bytes(), before)
        self.assertEqual(self.cat.read_bytes(), before_catalog)
        self.assertEqual(self.client.calls, 1)
    def test_unqueued_imported_original_blocks_drive_after_prequeue_crash(self):
        """An intake receipt may exist while queue commit is still pending."""
        from unittest import mock
        with mock.patch('new_arrival_job.pipeline.scan',
                        side_effect=RuntimeError('synthetic_stop_after_intake')):
            with self.assertRaisesRegex(RuntimeError, 'synthetic_stop_after_intake'):
                self.run_job()
        self.assertTrue(self.state.exists())
        self.assertFalse(self.queue.exists())
        source = next(self.inbox.glob('owner_*.mp4'))
        saved_state = self.state.read_bytes()
        self.assertEqual(self.client.calls, 1)

        for label, damaged in (('changed_same_length', b'X' * len(self.bytes)),
                               ('truncated', self.bytes[:20]), ('missing', None)):
            with self.subTest(label=label):
                if damaged is None:
                    source.unlink(missing_ok=True)
                else:
                    source.write_bytes(damaged)
                self.client.list_calls = 0
                self.client.calls = 0
                with mock.patch('new_arrival_job.pipeline.scan',
                                side_effect=AssertionError('SCAN_BEFORE_LOCAL_PREFLIGHT')):
                    with self.assertRaisesRegex(
                            Hold, 'PREVIOUS_IMPORTED_SOURCE_MISSING_OR_CHANGED'):
                        self.run_job()
                self.assertEqual(self.client.list_calls, 0)
                self.assertEqual(self.client.calls, 0)
                self.assertEqual(self.state.read_bytes(), saved_state)
                self.assertFalse(self.queue.exists())

        # Owner restores exact approved original bytes: interrupted queue
        # commit resumes without another Drive media download.
        source.write_bytes(self.bytes)
        source.chmod(0o600)
        resumed = self.run_job()
        self.assertEqual(resumed['newImports'], 0)
        self.assertEqual(resumed['newlyQueued'], 1)
        self.assertEqual(resumed['queuePending'], 1)
        self.assertEqual(self.client.calls, 0)
        self.assertEqual(self.run_job()['newlyQueued'], 0)

    def test_unqueued_corrupt_original_blocks_oauth_refresh(self):
        from unittest import mock
        with mock.patch('new_arrival_job.pipeline.scan',
                        side_effect=RuntimeError('synthetic_stop_after_intake')):
            with self.assertRaisesRegex(RuntimeError, 'synthetic_stop_after_intake'):
                self.run_job()
        self.assertFalse(self.queue.exists())
        source = next(self.inbox.glob('owner_*.mp4'))
        source.write_bytes(b'changed')
        self.client.list_calls = 0
        with mock.patch('new_arrival_job.oauth_token_from_env',
                        side_effect=AssertionError('OAUTH_REFRESH_BEFORE_LOCAL_PREFLIGHT')):
            with mock.patch('new_arrival_job.DriveHTTP',
                            side_effect=AssertionError('DRIVE_CLIENT_BEFORE_LOCAL_PREFLIGHT')):
                with self.assertRaisesRegex(
                        Hold, 'PREVIOUS_IMPORTED_SOURCE_MISSING_OR_CHANGED'):
                    run_once(None, FOLDER, self.inbox, self.state, self.cat, self.queue)
        self.assertEqual(self.client.list_calls, 0)

    def test_extra_unqueued_state_receipt_is_checked_while_old_queue_survives(self):
        """State may contain a newer import even if an older queue exists."""
        from unittest import mock
        self.run_job()
        old_queue = self.queue.read_bytes()
        state = json.loads(self.state.read_text(encoding='utf-8'))
        remote_id = 'syntheticFile00000002'
        payload = b'only-a-synthetic-unqueued-source'
        new_sha = hashlib.sha256(payload).hexdigest()
        local = 'owner_' + hashlib.sha256(remote_id.encode()).hexdigest()[:24] + '.mp4'
        state['assets'][remote_id] = {
            'id': remote_id, 'bytes': len(payload),
            'md5': hashlib.md5(payload).hexdigest(),
            'mimeType': 'video/mp4', 'version': '1',
            'modifiedTime': '2026-01-01T00:00:00Z',
            'local': local, 'sha256': new_sha, 'status': 'IMPORTED',
        }
        self.state.write_text(json.dumps(state), encoding='utf-8')
        newer = self.inbox / local
        newer.write_bytes(b'tampered-not-the-synthetic-receipt')
        newer.chmod(0o600)
        saved_state = self.state.read_bytes()
        self.client.list_calls = 0
        self.client.calls = 0
        with mock.patch('new_arrival_job.pipeline.scan',
                        side_effect=AssertionError('SCAN_BEFORE_EXTRA_IMPORT_PREFLIGHT')):
            with self.assertRaisesRegex(
                    Hold, 'PREVIOUS_IMPORTED_SOURCE_MISSING_OR_CHANGED'):
                self.run_job()
        self.assertEqual(self.client.list_calls, 0)
        self.assertEqual(self.client.calls, 0)
        self.assertEqual(self.queue.read_bytes(), old_queue)
        self.assertEqual(self.state.read_bytes(), saved_state)

    def test_saved_state_and_queue_mismatch_holds_before_drive_or_oauth(self):
        """Queue items cannot outlive, diverge from or forge their intake receipts."""
        from unittest import mock
        self.run_job()
        original = json.loads(self.state.read_text(encoding='utf-8'))
        queue_before = self.queue.read_bytes()
        catalog_before = self.cat.read_bytes()
        state_original_bytes = self.state.read_bytes()
        file_id = next(iter(original['assets']))

        def corrupt(change):
            doc = json.loads(json.dumps(original))
            change(doc)
            return json.dumps(doc).encode('utf-8')

        cases = {
            'invalid_json': b'{"schema":',
            'wrong_json_type': b'[]',
            'wrong_schema': corrupt(lambda d: d.update(schema='forged')),
            'wrong_folder': corrupt(lambda d: d.update(folder='wrong')),
            'no_asset_receipt': corrupt(lambda d: d['assets'].clear()),
            'changed_sha': corrupt(lambda d: d['assets'][file_id].update(sha256='a'*64)),
            'changed_path': corrupt(lambda d: d['assets'][file_id].update(local='../forged.mp4')),
            'wrong_import_status': corrupt(lambda d: d['assets'][file_id].update(status='DUPLICATE')),
            'changed_media_size': corrupt(lambda d: d['assets'][file_id].update(bytes=1)),
            'changed_md5_with_valid_shape': corrupt(
                lambda d: d['assets'][file_id].update(md5='f'*32)),
            'unhashable_mimetype': corrupt(
                lambda d: d['assets'][file_id].update(mimeType=['video/mp4'])),
            'forged_remote_id': corrupt(lambda d: d['assets'][file_id].update(id='wrong')),
            'duplicated_json_key': b'{"schema":"one","schema":"two"}',
            'not_finite': corrupt(lambda d: d.update(lastSuccessfulCheckUnix=float('nan'))),
            'missing_state': None,
        }
        for label, bad in cases.items():
            with self.subTest(label=label):
                if bad is None:
                    self.state.unlink()
                else:
                    self.state.write_bytes(bad)
                self.client.calls = 0
                self.client.list_calls = 0
                with mock.patch('new_arrival_job.pipeline.scan',
                                side_effect=AssertionError('SCAN_BEFORE_STATE_PREFLIGHT')):
                    with self.assertRaises(Hold):
                        self.run_job()
                self.assertEqual(self.client.list_calls, 0)
                self.assertEqual(self.client.calls, 0)
                self.assertEqual(self.queue.read_bytes(), queue_before)
                self.assertEqual(self.cat.read_bytes(), catalog_before)
                if bad is None:
                    self.assertFalse(self.state.exists())
                else:
                    self.assertEqual(self.state.read_bytes(), bad)
        self.state.write_bytes(state_original_bytes)
        self.state.chmod(0o600)  # recreated missing state needs private mode
        self.assertEqual(self.run_job()['newlyQueued'], 0)
        self.assertEqual(self.client.calls, 0)

    def test_bad_existing_state_does_not_refresh_oauth(self):
        from unittest import mock
        self.run_job()
        self.state.write_bytes(b'{"schema":')
        self.client.calls = 0
        self.client.list_calls = 0
        with mock.patch('new_arrival_job.oauth_token_from_env',
                        side_effect=AssertionError('OAUTH_REFRESH_BEFORE_STATE_PREFLIGHT')):
            with mock.patch('new_arrival_job.DriveHTTP',
                            side_effect=AssertionError('CLIENT_BEFORE_STATE_PREFLIGHT')):
                with self.assertRaises(Hold):
                    run_once(None, FOLDER, self.inbox, self.state, self.cat, self.queue)
        self.assertEqual(self.client.list_calls, 0)
        self.assertEqual(self.client.calls, 0)

    @unittest.skipIf(__import__('os').name == 'nt', 'Owner-only POSIX mode not supported on Windows')
    def test_symlinked_state_cannot_bypass_preflight(self):
        self.run_job()
        good = Path(self.t.name) / 'state-original.json'
        good.write_bytes(self.state.read_bytes())
        self.state.unlink()
        self.state.symlink_to(good)
        self.client.calls = 0
        self.client.list_calls = 0
        with self.assertRaisesRegex(Hold, 'PREVIOUS_INTAKE_STATE_UNSAFE'):
            self.run_job()
        self.assertEqual(self.client.list_calls, 0)
        self.assertEqual(self.client.calls, 0)

    def test_invalid_saved_queue_never_reaches_drive_or_mutates_private_state(self):
        """An existing invalid queue must be checked before Drive list/media."""
        from unittest import mock
        self.run_job()
        original = json.loads(self.queue.read_text(encoding='utf-8'))
        original_state = self.state.read_bytes()

        def changed(fn):
            obj = json.loads(json.dumps(original))
            fn(obj)
            return json.dumps(obj).encode('utf-8')

        cases = {
            'truncated_json': b'{"schema":',
            'not_an_object': b'[]',
            'wrong_schema': changed(lambda d: d.update(schema='forged-v2')),
            'missing_assets': changed(lambda d: d.pop('assets')),
            'missing_summary': changed(lambda d: d.pop('sourceCount')),
            'duplicate_source_sha': changed(lambda d: d['assets'].append(
                dict(d['assets'][0]))),
            'invalid_sha': changed(lambda d: d['assets'][0].update(sha256='g'*64)),
            'forged_asset_id': changed(lambda d: d['assets'][0].update(assetId='asset_forged')),
            'traversal_name': changed(lambda d: d['assets'][0].update(local='../private.mp4')),
            'unverified_privacy': changed(lambda d: d['assets'][0].update(privacyCheck='PASS')),
            'unexpected_publication': changed(lambda d: d.update(publishing='PERFORMED')),
            'duplicate_json_property': b'{"schema":"first","schema":"second"}',
            'nonfinite_json': changed(lambda d: d.update(scanHolds=float('nan'))),
        }
        for label, bad in cases.items():
            with self.subTest(label=label):
                self.queue.write_bytes(bad)
                self.client.list_calls = 0
                self.client.calls = 0
                with mock.patch('new_arrival_job.pipeline.scan',
                                side_effect=AssertionError('SCAN_BEFORE_PREFLIGHT')):
                    with self.assertRaises(Hold):
                        self.run_job()
                self.assertEqual(self.client.list_calls, 0)
                self.assertEqual(self.client.calls, 0)
                self.assertEqual(self.state.read_bytes(), original_state)
                self.assertEqual(self.queue.read_bytes(), bad)

    def test_invalid_queue_blocks_oauth_refresh_before_drive_client_creation(self):
        from unittest import mock
        self.queue.parent.mkdir(parents=True, exist_ok=True)
        self.queue.write_text('{"broken":', encoding='utf-8')
        self.queue.chmod(0o600)
        with mock.patch('new_arrival_job.oauth_token_from_env',
                        side_effect=AssertionError('OAUTH_REFRESH_BEFORE_PREFLIGHT')):
            with mock.patch('new_arrival_job.DriveHTTP',
                            side_effect=AssertionError('CLIENT_BEFORE_PREFLIGHT')):
                with self.assertRaisesRegex(Hold, 'PREVIOUS_REVIEW_QUEUE_UNREADABLE'):
                    run_once(None, FOLDER, self.inbox, self.state, self.cat, self.queue)
        self.assertFalse(self.state.exists())
        self.assertFalse(self.inbox.exists())

    @unittest.skipIf(__import__('os').name == 'nt', 'Windows symlink privilege unavailable')
    def test_queue_symlink_is_rejected_before_drive(self):
        good = Path(self.t.name)/'external.json'
        good.write_text('{"broken":', encoding='utf-8')
        self.queue.parent.mkdir(parents=True, exist_ok=True)
        self.queue.symlink_to(good)
        with self.assertRaisesRegex(Hold, 'PREVIOUS_REVIEW_QUEUE_UNSAFE'):
            self.run_job()
        self.assertEqual(self.client.list_calls, 0)
        self.assertEqual(self.client.calls, 0)

    def test_no_report_or_state_inside_source_inbox(self):
        with self.assertRaisesRegex(Hold,'REPORTS_MUST_BE_OUTSIDE_MEDIA_INBOX'):
            run_once(self.client,FOLDER,self.inbox,self.state,self.inbox/'catalog.json',self.queue)
        self.assertEqual(self.client.calls,0)
    def test_no_private_artifact_in_git_worktree(self):
        repo=Path(self.t.name)/'test-repo';repo.mkdir();(repo/'.git').mkdir()
        with self.assertRaisesRegex(Hold,'PRIVATE_STORAGE_CANNOT_BE_INSIDE_GIT'):
            run_once(self.client,FOLDER,repo/'video',self.state,self.cat,self.queue)

if __name__=='__main__':unittest.main()
