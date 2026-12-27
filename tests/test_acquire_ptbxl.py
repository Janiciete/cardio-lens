"""Offline CL-003 fixtures. No network, waveform decoding or project data writes."""
from contextlib import redirect_stdout
from email.message import Message
import hashlib
import io
import json
from pathlib import Path
import stat
import tempfile
import unittest
from unittest.mock import patch
from urllib.request import HTTPSHandler
from urllib.response import addinfourl
import zipfile

from scripts import acquire_ptbxl as acq


def checksum(content):
    return hashlib.sha256(content).hexdigest()


def response(body, status=200, **headers):
    stream = io.BytesIO(body)
    stream.status = status
    stream.headers = {"Content-Length": str(len(body)), "ETag": '"v1"', **headers}
    return stream


class PublisherHTTPTests(unittest.TestCase):
    """Feed HTTP responses through urllib's actual redirect machinery, offline."""

    def setUp(self):
        self.transport = self.enterContext(patch.object(HTTPSHandler, "https_open"))

    @staticmethod
    def reply(url, status, **fields):
        headers = Message()
        for key, value in fields.items():
            headers[key] = value
        result = addinfourl(io.BytesIO(b""), headers, url, status)
        result.msg = "fixture"
        return result

    def redirect(self, destination=acq.ZIP_OBJECT, status=302):
        return self.reply(acq.ZIP_URL, status, Location=destination)

    def test_release_link_and_exact_object(self):
        self.assertEqual(acq.ZIP_URL, "https://physionet.org/content/ptb-xl/get-zip/1.0.3/")
        self.assertEqual(acq.ZIP_OBJECT,
                         "https://physionet-open.s3.amazonaws.com/ptb-xl/ptb-xl-1.0.3.zip")
        self.transport.side_effect = [
            self.redirect(), self.reply(acq.ZIP_OBJECT, 200, **{"Content-Type": "binary/octet-stream"})]
        with acq.fetch(acq.ZIP_URL) as stream:
            self.assertEqual(stream.status, 200)
        self.assertEqual([call.args[0].full_url for call in self.transport.call_args_list],
                         [acq.ZIP_URL, acq.ZIP_OBJECT])

    def test_only_resume_and_encoding_headers_cross_origins(self):
        self.transport.side_effect = [
            self.redirect(), self.reply(acq.ZIP_OBJECT, 206, **{"Content-Type": "binary/octet-stream"})]
        with acq.fetch(acq.ZIP_URL, {"Range": "bytes=40-", "If-Range": '"v1"',
                                     "Authorization": "fixture", "Cookie": "fixture"}) as stream:
            self.assertEqual(stream.status, 206)
        sent = {k.lower(): v for k, v in self.transport.call_args.args[0].header_items()}
        self.assertEqual(sent["range"], "bytes=40-")
        self.assertEqual(sent["if-range"], '"v1"')
        self.assertEqual(sent["accept-encoding"], "identity")
        self.assertNotIn("authorization", sent)
        self.assertNotIn("cookie", sent)

    def test_unsafe_locations_rejected_before_second_request(self):
        for target in (acq.ZIP_OBJECT.replace("https:", "http:"),
                       acq.ZIP_OBJECT.replace(".com/", ".com.example.org/"),
                       acq.ZIP_OBJECT.replace("1.0.3", "1.0.2"),
                       acq.ZIP_OBJECT + "?changed", acq.ZIP_URL):
            with self.subTest(target=target):
                self.transport.reset_mock()
                self.transport.return_value = self.redirect(target)
                with self.assertRaisesRegex(ValueError, "redirect"):
                    acq.fetch(acq.ZIP_URL)
                self.transport.assert_called_once()

    def test_reject_other_redirect_codes_and_ambiguous_location(self):
        duplicate = self.redirect()
        duplicate.headers["Location"] = acq.ZIP_OBJECT
        for redirect in (duplicate, self.redirect(status=301), self.redirect(status=307)):
            self.transport.reset_mock()
            self.transport.return_value = redirect
            with self.assertRaisesRegex(ValueError, "redirect"):
                acq.fetch(acq.ZIP_URL)
            self.transport.assert_called_once()

    def test_no_further_redirects(self):
        self.transport.side_effect = [self.redirect(), self.reply(
            acq.ZIP_OBJECT, 302, Location=acq.ZIP_URL)]
        with self.assertRaisesRegex(ValueError, "redirect"):
            acq.fetch(acq.ZIP_URL)
        self.assertEqual(self.transport.call_count, 2)

    def test_checksum_must_be_direct_and_unencoded(self):
        self.transport.side_effect = [
            self.reply(acq.INDEX_URL, 302, Location=acq.ZIP_OBJECT),
            self.reply(acq.INDEX_URL, 200, **{"Content-Encoding": "gzip"}),
            self.reply(acq.INDEX_URL, 200, **{"Content-Type": "text/plain"})]
        with self.assertRaisesRegex(ValueError, "redirect"):
            acq.fetch(acq.INDEX_URL)
        with self.assertRaisesRegex(ValueError, "Content-Encoding"):
            acq.fetch(acq.INDEX_URL)
        with acq.fetch(acq.INDEX_URL) as stream:
            self.assertEqual(stream.geturl(), acq.INDEX_URL)

    def test_reject_encoded_and_html_bodies(self):
        for fields, error in (({"Content-Encoding": "gzip"}, "Content-Encoding"),
                              ({"Content-Type": "text/html"}, "Content-Type")):
            self.transport.side_effect = [self.redirect(), self.reply(acq.ZIP_OBJECT, 200, **fields)]
            with self.assertRaisesRegex(ValueError, error):
                acq.fetch(acq.ZIP_URL)

    def test_redirect_rejection_preserves_existing_partial_and_validator(self):
        self.transport.return_value = self.redirect("https://example.org/file.zip")
        with tempfile.TemporaryDirectory() as temp:
            part = Path(temp) / "test.zip.part"
            tag = Path(temp) / "test.zip.etag"
            part.write_bytes(b"prefix")
            tag.write_text('"v1"')
            with self.assertRaisesRegex(ValueError, "redirect"):
                acq.transfer(Path(temp) / "test.zip")
            self.assertEqual(part.read_bytes(), b"prefix")
            self.assertEqual(tag.read_text(), '"v1"')


class AcquisitionTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.data = Path(tmp.name).resolve() / "data"
        self.data.mkdir()
        self.enterContext(patch.object(acq, "DATA", self.data))
        self.enterContext(patch.object(acq, "COUNT", 2))
        self.enterContext(patch.object(HTTPSHandler, "https_open", side_effect=AssertionError("network")))
        self.fetch = self.enterContext(patch.object(acq, "fetch"))
        self.usage = self.enterContext(patch.object(acq.shutil, "disk_usage"))
        self.usage.return_value.free = 16 * acq.GIB
        self.enterContext(redirect_stdout(io.StringIO()))
        self.files = {name: b"fixture" for name in acq.ROOT_FILES}
        rows = ["ecg_id,filename_hr,filename_lr,patient_id"]
        for number in (1, 1002):  # Deliberately nonconsecutive.
            bases = []
            for rate, suffix in ((500, "hr"), (100, "lr")):
                base = f"records{rate}/{number//1000*1000:05d}/{number:05d}_{suffix}"
                bases.append(base)
                for ext in (".dat", ".hea"):
                    self.files[base + ext] = b"synthetic"
            rows.append(f"{number},{','.join(bases)},PRIVATE_FIXTURE")
        self.files["ptbxl_database.csv"] = "\n".join(rows).encode()
        self.final = self.data / "raw/ptb-xl" / acq.VERSION
        self.archive = self.data / "downloads" / f"{acq.NAME}.zip"

    def index(self):
        return "".join(f"{checksum(body)} {name}\n" for name, body in self.files.items()).encode()

    def zip_bytes(self, files=None, wrapper=acq.SLUG + "/"):
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, "w", zipfile.ZIP_DEFLATED) as zipped:
            if wrapper:
                zipped.writestr(wrapper, b"")
            for name, body in (self.files if files is None else files).items():
                zipped.writestr(wrapper + name if wrapper else name, body)
        return stream.getvalue()

    def acquire(self, archive=None):
        self.fetch.side_effect = [response(self.index()), response(archive or self.zip_bytes())]
        return acq.run("acquire", True)

    def test_offline_preflight_and_confirmation(self):
        acq.run("preflight")
        with self.assertRaisesRegex(ValueError, "Confirm local-only"):
            acq.run("acquire")
        self.assertEqual(list(self.data.iterdir()), [])
        self.fetch.assert_not_called()

    def test_reject_cloud_directory(self):
        cloud = self.data / "CloudStorage"
        cloud.mkdir()
        with patch.object(acq, "DATA", cloud), self.assertRaisesRegex(ValueError, "cloud storage"):
            acq.run("preflight")

    def test_reject_symlink_destination(self):
        (self.data / "raw").symlink_to(self.data)
        with self.assertRaisesRegex(ValueError, "Unsafe"):
            acq.run("preflight")

    def test_wrong_version(self):
        with patch.object(acq, "VERSION", "1.0.2"), self.assertRaisesRegex(ValueError, "configuration"):
            acq.run("acquire", True)
        self.fetch.assert_not_called()

    def test_below_initial_threshold(self):
        self.usage.return_value.free -= 1
        with self.assertRaisesRegex(ValueError, "Insufficient"):
            acq.run("acquire", True)
        self.fetch.assert_not_called()

    def test_measured_space_before_extraction(self):
        path = self.data / "fixture.zip"
        path.write_bytes(self.zip_bytes())
        self.usage.return_value.free = acq.RESERVE + 1
        with self.assertRaisesRegex(ValueError, "Insufficient"):
            acq.extract(path, self.data / "stage", acq.parse_index(self.index()), self.index())
        self.assertFalse((self.data / "stage").exists())

    def test_measured_peak_above_budget(self):
        path = self.data / "fixture.zip"
        path.write_bytes(self.zip_bytes())
        with patch.object(acq, "BUDGET", 10), self.assertRaisesRegex(ValueError, "budget"):
            acq.extract(path, self.data / "stage", acq.parse_index(self.index()), self.index())

    def test_complete_acquisition_and_fresh_offline_verification(self):
        path = self.acquire()
        self.assertEqual(self.fetch.call_args_list[0].args, (acq.INDEX_URL,))
        self.assertEqual(self.fetch.call_args_list[1].args[0], acq.ZIP_URL)
        report = json.loads(path.read_text())
        self.assertEqual(report["publisher_index_sha256"], checksum(self.index()))
        self.assertEqual(report["local_zip_sha256"], checksum(self.archive.read_bytes()))
        impl = report["implementation"]
        self.assertEqual(impl["script_sha256"], checksum(Path(acq.__file__).read_bytes()))
        self.assertEqual(impl["base_git_head"], acq.git("rev-parse", "HEAD"))
        self.assertIn(impl["working_tree"], ("clean", "dirty"))
        self.assertEqual(report["inventory"]["verified_sha256"], len(self.files))
        for rate in (100, 500):
            self.assertEqual(report["inventory"][f"pairs_{rate}_hz"], 2)
        for name, body in self.files.items():
            self.assertEqual((self.final / name).read_bytes(), body)
        for private in ("PRIVATE_FIXTURE", "00001_hr", str(self.data), "patient_id"):
            self.assertNotIn(private, path.read_text())
        second = json.loads(acq.run("verify").read_text())
        self.assertNotEqual(report["run_id"], second["run_id"])
        self.assertEqual(second["acquisition_run_id"], report["run_id"])
        self.assertEqual(second["inventory"], report["inventory"])
        self.assertEqual(second["acquisition_manifest_sha256"], checksum(path.read_bytes()))
        self.assertEqual(self.fetch.call_count, 2)
        with self.assertRaisesRegex(ValueError, "Existing release"):
            acq.run("acquire", True)

    def test_flat_zip_with_matching_index(self):
        path = self.acquire(self.zip_bytes({**self.files, acq.INDEX: self.index()}, ""))
        self.assertTrue(json.loads(path.read_text())["archive"]["zip_includes_index"])

    def test_different_embedded_index(self):
        with self.assertRaisesRegex(ValueError, "indexes differ"):
            self.acquire(self.zip_bytes({**self.files, acq.INDEX: b"different"}))
        self.assertFalse(self.final.exists())

    def test_stale_success_cannot_hide_changed_raw_file(self):
        path = self.acquire()
        acq.run("verify")
        before = set(path.parent.iterdir())
        (self.final / "records500/00000/00001_hr.dat").write_bytes(b"corrupted")
        with self.assertRaisesRegex(ValueError, "mismatches"):
            acq.run("verify")
        self.assertEqual(before, set(path.parent.iterdir()))

    def test_changed_local_index(self):
        self.acquire()
        (self.final / acq.INDEX).write_bytes(self.index() + b"\n")
        with self.assertRaisesRegex(ValueError, "differs from acquisition"):
            acq.run("verify")

    def test_changed_archive(self):
        self.acquire()
        self.archive.write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "ZIP fingerprint"):
            acq.run("verify")

    def test_offline_check_after_archive_cleanup(self):
        self.acquire()
        self.archive.rename(self.data / "retained-elsewhere.zip")
        self.usage.return_value.free = 11 * acq.GIB
        report = json.loads(acq.run("verify").read_text())
        self.assertIsNone(report["local_zip_sha256"])
        self.assertEqual(report["inventory"]["verified_sha256"], len(self.files))

    def test_provenance_change_blocks_promotion(self):
        with patch.object(acq, "provenance", side_effect=[{"working_tree": "clean"},
                                                          {"working_tree": "dirty"}]):
            with self.assertRaisesRegex(ValueError, "Git state changed"):
                self.acquire()
        self.assertFalse(self.final.exists())

    def test_untracked_script_is_distinct_from_base_commit(self):
        with patch.object(acq, "git", side_effect=["?? local", "?? script", "a" * 40]):
            impl = acq.provenance()
        self.assertEqual(impl["base_git_head"], "a" * 40)
        self.assertEqual(impl["script_state"], "untracked")
        self.assertEqual(impl["working_tree"], "dirty")

    def test_publisher_size_consistent_with_expected_synthetic_index(self):
        # Only generated path strings and dummy digests. No real inventory fetched.
        lines = [f"{'0'*64} {name}\n" for name in acq.ROOT_FILES]
        for number in range(1, 21_800):
            for rate, suffix in ((100, "lr"), (500, "hr")):
                for ext in ("dat", "hea"):
                    lines.append(f"{'0'*64} records{rate}/{number//1000*1000:05d}/"
                                 f"{number:05d}_{suffix}.{ext}\n")
        content = "".join(lines).encode()
        self.assertEqual(len(content), 8_284_204)
        with patch.object(acq, "COUNT", 21_799):
            self.assertEqual(len(acq.parse_index(content)), 87_203)

    def test_changed_inventory_after_acquisition(self):
        self.acquire()
        (self.final / "unexpected").write_bytes(b"extra")
        with self.assertRaisesRegex(ValueError, "1 unexpected"):
            acq.run("verify")

    def test_missing_critical_files(self):
        for name in ("ptbxl_database.csv", "scp_statements.csv", "records500/00000/00001_hr.dat",
                     "records100/01000/01002_lr.hea"):
            with self.subTest(name=name):
                files = self.files.copy()
                del files[name]
                with zipfile.ZipFile(io.BytesIO(self.zip_bytes(files))) as archive:
                    with self.assertRaisesRegex(ValueError, "missing"):
                        acq.archive_plan(archive, acq.parse_index(self.index()), 4096)

    def test_checksum_coverage(self):
        first = self.index().splitlines(keepends=True)[0]
        for bad in (b"bad", self.index() + first, self.index()[len(first):],
                    self.index().rsplit(b"\n", 2)[0], self.index().replace(b"LICENSE", b"../LICENSE")):
            with self.assertRaises(ValueError):
                acq.parse_index(bad)

    def test_unexpected_or_unsafe_members(self):
        for name in ("../escape", "/absolute", "sub\\escape", "license.txt", "unlisted.csv"):
            with self.subTest(name=name), zipfile.ZipFile(io.BytesIO(
                    self.zip_bytes({**self.files, name: b"x"}))) as archive:
                with self.assertRaises(ValueError):
                    acq.archive_plan(archive, acq.parse_index(self.index()), 4096)

    def test_link_member(self):
        link = zipfile.ZipInfo("LICENSE.txt")
        link.external_attr = (stat.S_IFLNK | 0o777) << 16
        with zipfile.ZipFile(io.BytesIO(self.zip_bytes({link: b"target"}, ""))) as archive:
            with self.assertRaisesRegex(ValueError, "Unsafe"):
                acq.archive_plan(archive, {}, 4096)

    def test_checksum_failure_prevents_promotion(self):
        with self.assertRaisesRegex(ValueError, "mismatches"):
            self.acquire(self.zip_bytes({**self.files, "LICENSE.txt": b"changed"}))
        self.assertFalse(self.final.exists())
        self.assertEqual(list((self.data / "manifests").iterdir()), [])
        with self.assertRaisesRegex(ValueError, "incomplete staging"):
            acq.run("acquire", True)

    def test_metadata_count_duplicates_and_wrong_references(self):
        header, first, second = self.files["ptbxl_database.csv"].splitlines()
        for rows in ([first], [first, first], [first, second.replace(b"01002_hr", b"00001_hr")]):
            (self.data / "ptbxl_database.csv").write_bytes(b"\n".join([header, *rows]))
            with self.assertRaises(ValueError):
                acq.metadata_paths(self.data, acq.parse_index(self.index()))

    def test_truncated_zip(self):
        with self.assertRaisesRegex(ValueError, "Invalid ZIP"):
            self.acquire(self.zip_bytes()[:-30])
        self.assertFalse(self.final.exists())

    def test_interruption_then_valid_resume(self):
        body = self.zip_bytes()
        total = len(body)
        self.fetch.side_effect = [
            response(body[:40], **{"Content-Length": str(total)}),
            response(body[40:], 206, **{"Content-Range": f"bytes 40-{total-1}/{total}"})]
        with patch.object(acq.time, "sleep"):
            acq.download(self.data / "example.zip")
        self.assertEqual((self.data / "example.zip").read_bytes(), body)
        self.assertEqual(self.fetch.call_args.args[1], {"Range": "bytes=40-", "If-Range": '"v1"'})

    def test_no_unsafe_append(self):
        part = self.data / "example.zip.part"
        part.write_bytes(b"abc")
        tag = self.data / "example.zip.etag"
        tag.write_text('"v1"')
        for bad in (response(b"x"), response(b"x", 206, **{"Content-Range": "bytes 0-0/1"}),
                    response(b"x", 206, ETag='"v2"', **{"Content-Range": "bytes 3-3/4"})):
            self.fetch.return_value = bad
            with self.assertRaisesRegex(ValueError, "Unsafe resume"):
                acq.transfer(self.data / "example.zip")
            self.assertEqual(part.read_bytes(), b"abc")
        tag.write_text('W/"v1"')
        with self.assertRaisesRegex(ValueError, "strong ETag"):
            acq.transfer(self.data / "example.zip")


if __name__ == "__main__":
    unittest.main()
