"""Runs build-image's skip guard and merge step, and promote-release's promote step, against a fake docker and gh."""
import json, os, pathlib, re, stat, subprocess, tempfile, unittest

WF = pathlib.Path(__file__).parent.parent / ".github/workflows"
SHA = "a" * 40
OTHER = "b" * 40
REF = "ghcr.io/o/r/backend"
TAG = f"{REF}:sha-{SHA[:7]}"
D_AMD, D_ARM, D_IDX = ("sha256:" + c * 64 for c in "123")

# Only what the scripts call: `buildx imagetools inspect REF --format FMT` and `buildx imagetools create`.
# Responses are files named after the ref; create copies its single source, or `merged.*` for several.
FAKE_DOCKER = """#!/bin/bash
k() { printf '%s' "$1" | tr '/:@' '___'; }
[ "$1 $2" = "buildx imagetools" ] || { echo "unexpected docker $*" >&2; exit 2; }
case $3 in
  inspect)
    case $6 in '{{json .Manifest}}') f=manifest;; '{{json .Image}}'|'{{json .Image.Config.Labels}}') f=image;; *) echo "unexpected format $6" >&2; exit 2;; esac
    p=$FAKE_DIR/$(k "$4").$f
    [ -f "$p" ] || { echo "ERROR: $4: not found" >&2; exit 1; }
    # Like buildx: on an index .Image is a platform -> config map, so .Image.Config.Labels is null.
    if [ "$6" = '{{json .Image.Config.Labels}}' ]; then jq -c '.config.Labels' "$p"; else cat "$p"; fi;;
  create)
    echo "$*" >> "$FAKE_DIR/create.log"
    shift 3; srcs=()
    while [ $# -gt 0 ]; do case $1 in -t) t=$2; shift 2;; --*) shift;; *) srcs+=("$1"); shift;; esac; done
    for f in image manifest; do
      if [ ${#srcs[@]} -eq 1 ]; then s=$FAKE_DIR/$(k "${srcs[0]}").$f; else s=$FAKE_DIR/merged.$f; fi
      [ ! -f "$s" ] || cp "$s" "$FAKE_DIR/$(k "$t").$f"
    done;;
  *) echo "unexpected docker $*" >&2; exit 2;;
esac
"""
# `gh attestation verify` logs its arguments and exits FAKE_VERIFY_RC; the org tag list runs the script's own --jq
# over FAKE_TAGS (unset: the API call fails); any other `gh api` resolves the release tag to FAKE_REL.
FAKE_GH = """#!/bin/bash
if [ "$1" = attestation ]; then echo "$*" >> "$FAKE_DIR/verify.log"; exit "${FAKE_VERIFY_RC:-0}"; fi
case "$*" in *"repos/fjcloudaiconsulting/.github/tags?"*)
  [ -n "${FAKE_TAGS:-}" ] || { echo "HTTP 502" >&2; exit 1; }
  while [ $# -gt 0 ]; do [ "$1" = --jq ] && { jq -r "$2" <<<"$FAKE_TAGS"; exit; }; shift; done; exit 2;;
esac
echo "commit $FAKE_REL"
"""
# One signature: on FAKE_SIGNED, by the key FAKE_SIGNER. Like cosign, `env://NAME` reads the key from that variable.
FAKE_COSIGN = """#!/bin/bash
echo "$*" >> "$FAKE_DIR/cosign.log"
[ "$1 $2 $3 $4" = "verify --key env://SIGNING_KEY --rekor-threshold=0" ] && [ $# = 5 ] || { echo "unexpected cosign $*" >&2; exit 2; }
[ "$SIGNING_KEY" = "$FAKE_SIGNER" ] && [ "$5" = "$FAKE_SIGNED" ] || { echo "no signatures found" >&2; exit 10; }
"""
PIN, PIN2 = "c" * 40, "d" * 40
# Only v1.X.Y release tags are allowed pins: not the moving v1, another major, a pre-release or a lookalike name.
TAGS = json.dumps([{"name": n, "commit": {"sha": c}} for n, c in (
    ("v1.7.0", PIN), ("v1.6.2", PIN2), ("v1", "e" * 40), ("v2.0.0", "f" * 40), ("v10.0.0", "1" * 40),
    ("v1.8.0-rc.1", "2" * 40), ("v1.7.0x", "3" * 40), ("v1.5.0", "not-a-sha"))])
SIGNER = (r"^https://github\.com/fjcloudaiconsulting/\.github/\.github/workflows/build-image\.yml"
          f"@(refs/tags/v1|{PIN}|{PIN2})$")


def script(wf, marker):
    m = re.search(re.escape(marker) + r"\n(?:.*\n)*?        run: \|\n((?:          .*\n|\n)+)", (WF / wf).read_text())
    return "\n".join(l[10:] for l in m.group(1).splitlines())


def img(arch, rev=SHA, version="1.2.3", title="r/backend", os="linux"):
    labels = {"org.opencontainers.image.revision": rev, "org.opencontainers.image.version": version,
              "org.opencontainers.image.title": title}
    return {"os": os, "architecture": arch, "config": {"Labels": labels}}


def index(*imgs, arm="linux/arm64"):
    return {arm if i["architecture"] == "arm64" else f"linux/{i['architecture']}": i for i in imgs}


def run(wf, marker, refs, env=None, digests=None, merged=None):
    """refs: {ref: (image_json, manifest_digest)}. Returns (exit code, GITHUB_OUTPUT text, create calls, verify calls)."""
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        for name, body in (("docker", FAKE_DOCKER), ("gh", FAKE_GH), ("cosign", FAKE_COSIGN)):
            (d / name).write_text(body)
            (d / name).chmod(0o755)
        k = lambda r: re.sub(r"[/:@]", "_", r)
        for r, (image, digest) in refs.items():
            (d / f"{k(r)}.image").write_text(json.dumps(image))
            (d / f"{k(r)}.manifest").write_text(json.dumps({"digest": digest}))
        if merged:
            (d / "merged.image").write_text(json.dumps(merged))
            (d / "merged.manifest").write_text(json.dumps({"digest": D_IDX}))
        (d / "digests").mkdir()
        for arch, digest in (digests or {}).items():
            (d / "digests" / arch).write_text(digest + "\n")
        out = d / "out"
        out.touch()
        e = dict(os.environ, PATH=f"{d}:{os.environ['PATH']}", FAKE_DIR=str(d), RUNNER_TEMP=str(d), GITHUB_SHA=SHA,
                 GITHUB_OUTPUT=str(out), GITHUB_REPOSITORY="o/r", REF=REF, TAG=TAG, TITLE="r/backend", FAKE_TAGS=TAGS,
                 SIGNING_KEY="", FAKE_SIGNER="the key", FAKE_SIGNED=f"{REF}@{D_IDX}")
        e.update(env or {})
        # The runner's `shell: bash` is `bash -eo pipefail`.
        p = subprocess.run(["bash", "-eo", "pipefail", "-c", script(wf, marker)], env=e, capture_output=True, text=True)
        lines = lambda f: (d / f).read_text().splitlines() if (d / f).exists() else []
        return p.returncode, out.read_text(), lines("create.log"), lines("verify.log")


def guard(image, verify_rc=0):
    return run("build-image.yml", "- id: guard", {TAG: (image, D_IDX)} if image else {},
               env={"FAKE_VERIFY_RC": str(verify_rc)})


def merge(digests, refs, merged):
    return run("build-image.yml", "- name: Merge the platform images", refs, digests=digests, merged=merged)


def promote(image, verify_rc=0, **env):
    refs = {f"{REF}:sha-{SHA[:7]}": (image, D_IDX), f"{REF}@{D_IDX}": (image, D_IDX)} if image else {}
    # The run's own commit is not the release commit, so a check against GITHUB_SHA would show.
    return run("promote-release.yml", "- name: Promote the release commit's images", refs,
               env={"VERSION": "1.2.3", "IMAGES": "backend", "FAKE_REL": SHA, "GITHUB_SHA": OTHER,
                    "FAKE_VERIFY_RC": str(verify_rc), **env})


def assert_verified(t, calls, subject):
    """One verify of subject that pins the signer workflow at v1 or a v1.X.Y commit, main, the commit SHA and GitHub-hosted runners."""
    t.assertEqual(1, len(calls))
    for part in (f"attestation verify oci://{subject} ", "--repo o/r", f"--source-digest {SHA}", "--source-ref refs/heads/main",
                 "--deny-self-hosted-runners", f"--cert-identity-regex {SIGNER}"):
        t.assertIn(part, calls[0] + " ")


class Guard(unittest.TestCase):
    def test_not_found_builds(self):
        self.assertEqual((0, "skip=false\n"), guard(None)[:2])

    def test_full_index_skips(self):
        rc, out, _, verified = guard(index(img("amd64"), img("arm64")))
        self.assertEqual((0, "skip=true\n"), (rc, out))
        assert_verified(self, verified, TAG)

    def test_other_image_index_rebuilds(self):
        self.assertEqual((0, "skip=false\n"), guard(index(img("amd64", title="r/frontend"), img("arm64", title="r/frontend")))[:2])

    def test_tag_list_failure_fails(self):
        rc, _, _, verified = run("build-image.yml", "- id: guard", {TAG: (index(img("amd64"), img("arm64")), D_IDX)},
                                 env={"FAKE_TAGS": ""})
        self.assertEqual((1, []), (rc, verified))

    def test_unattested_index_rebuilds(self):
        self.assertEqual((0, "skip=false\n"), guard(index(img("amd64"), img("arm64")), verify_rc=1)[:2])

    def test_arm64_v8_index_skips(self):
        self.assertEqual((0, "skip=true\n"), guard(index(img("amd64"), img("arm64"), arm="linux/arm64/v8"))[:2])

    def test_single_platform_rebuilds(self):
        self.assertEqual((0, "skip=false\n"), guard(img("amd64"))[:2])

    def test_index_missing_arch_rebuilds(self):
        self.assertEqual((0, "skip=false\n"), guard(index(img("amd64"), img("s390x")))[:2])

    def test_wrong_revision_fails(self):
        self.assertNotEqual(0, guard(index(img("amd64"), img("arm64", rev=OTHER)))[0])

    def test_single_wrong_revision_fails(self):
        self.assertNotEqual(0, guard(img("amd64", rev=OTHER))[0])


GOOD = {f"{REF}@{D_AMD}": (img("amd64"), D_AMD), f"{REF}@{D_ARM}": (img("arm64"), D_ARM)}
DIGESTS = {"amd64": D_AMD, "arm64": D_ARM}


class Merge(unittest.TestCase):
    def test_both_arches_tagged(self):
        rc, out, created, _ = merge(DIGESTS, GOOD, index(img("amd64"), img("arm64")))
        self.assertEqual(0, rc)
        self.assertEqual([f"buildx imagetools create -t {TAG} {REF}@{D_AMD} {REF}@{D_ARM}"], created)
        self.assertEqual(f"digest={D_IDX}\n", out)  # the subject the attest step signs

    def test_arm64_v8_index_tagged(self):
        self.assertEqual(0, merge(DIGESTS, GOOD, index(img("amd64"), img("arm64"), arm="linux/arm64/v8"))[0])

    def test_wrong_os_never_tagged(self):
        refs = dict(GOOD, **{f"{REF}@{D_ARM}": (img("arm64", os="windows"), D_ARM)})
        self.assertEqual((1, []), merge(DIGESTS, refs, index(img("amd64"), img("arm64")))[::2])

    def test_wrong_arch_never_tagged(self):
        refs = dict(GOOD, **{f"{REF}@{D_ARM}": (img("amd64"), D_ARM)})
        self.assertEqual((1, []), merge(DIGESTS, refs, index(img("amd64"), img("arm64")))[::2])

    def test_wrong_revision_never_tagged(self):
        refs = dict(GOOD, **{f"{REF}@{D_AMD}": (img("amd64", rev=OTHER), D_AMD)})
        self.assertEqual((1, []), merge(DIGESTS, refs, index(img("amd64"), img("arm64")))[::2])

    def test_wrong_title_never_tagged(self):
        refs = dict(GOOD, **{f"{REF}@{D_AMD}": (img("amd64", title="r/frontend"), D_AMD)})
        self.assertEqual((1, []), merge(DIGESTS, refs, index(img("amd64"), img("arm64")))[::2])

    def test_missing_digest_never_tagged(self):
        self.assertEqual((1, []), merge({"amd64": D_AMD}, GOOD, index(img("amd64"), img("arm64")))[::2])

    def test_digest_not_found_never_tagged(self):
        refs = {f"{REF}@{D_AMD}": GOOD[f"{REF}@{D_AMD}"]}
        self.assertEqual((1, []), merge(DIGESTS, refs, index(img("amd64"), img("arm64")))[::2])

    def test_wrong_title_after_create_fails(self):
        self.assertNotEqual(0, merge(DIGESTS, GOOD, index(img("amd64"), img("arm64", title="r/frontend")))[0])

    def test_bad_index_after_create_fails(self):
        self.assertNotEqual(0, merge(DIGESTS, GOOD, index(img("amd64"), img("s390x")))[0])

    def test_signs_before_attesting(self):
        # meta skips an attested image, so an image attested before a failed signature would stay unsigned for good.
        t = (WF / "build-image.yml").read_text()
        self.assertLess(t.index("cosign sign "), t.index("uses: actions/attest@"))


class Promote(unittest.TestCase):
    def created(self, image, verify_rc=0):
        rc, _, created, _ = promote(image, verify_rc)
        return rc, len(created)

    def test_index_promoted(self):
        self.assertEqual((0, 1), self.created(index(img("amd64"), img("arm64"))))
        assert_verified(self, promote(index(img("amd64"), img("arm64")))[3], f"{REF}@{D_IDX}")

    def test_other_image_refused(self):
        frontend = index(img("amd64", title="r/frontend"), img("arm64", title="r/frontend"))
        self.assertEqual((1, 0), self.created(frontend))

    def test_labels_read_through_the_digest(self):
        # The tag moved to a good-looking image after the digest was resolved: only the verified digest counts.
        refs = {f"{REF}:sha-{SHA[:7]}": (index(img("amd64"), img("arm64")), D_IDX),
                f"{REF}@{D_IDX}": (index(img("amd64", rev=OTHER), img("arm64", rev=OTHER)), D_IDX)}
        rc, _, created, _ = run("promote-release.yml", "- name: Promote the release commit's images", refs,
                                env={"VERSION": "1.2.3", "IMAGES": "backend", "FAKE_REL": SHA, "GITHUB_SHA": OTHER})
        self.assertEqual((1, []), (rc, created))

    def test_unattested_refused(self):
        self.assertEqual((1, 0), self.created(index(img("amd64"), img("arm64")), verify_rc=1))

    def test_signed_promoted(self):
        rc, _, created, verified = promote(index(img("amd64"), img("arm64")), SIGNING_KEY="the key")
        self.assertEqual((0, 1, 1), (rc, len(created), len(verified)))  # next to the attestation, not instead of it

    def test_not_signed_with_the_key_refused(self):
        image = index(img("amd64"), img("arm64"))
        for name, env in (("unsigned", {"FAKE_SIGNED": ""}), ("another key", {"FAKE_SIGNER": "another"}),
                          ("another digest", {"FAKE_SIGNED": f"{REF}@{D_AMD}"}), ("only the tag", {"FAKE_SIGNED": TAG})):
            with self.subTest(name):
                rc, _, created, _ = promote(image, SIGNING_KEY="the key", **env)
                self.assertEqual((1, []), (rc, created))

    def test_signature_replaces_no_other_check(self):
        good = index(img("amd64"), img("arm64"))
        for name, image, verify_rc in (("unattested", good, 1), ("a dev build", index(img("amd64", version="1.2.3-dev+abc1234"),
                                                                                    img("arm64", version="1.2.3-dev+abc1234")), 0)):
            with self.subTest(name):
                rc, _, created, _ = promote(image, verify_rc, SIGNING_KEY="the key")
                self.assertEqual((1, []), (rc, created))

    def test_no_key_needs_no_signature(self):
        self.assertEqual(0, promote(index(img("amd64"), img("arm64")), FAKE_SIGNED="")[0])

    def test_release_hands_the_key_to_promote(self):
        self.assertIn("      signing-key: ${{ inputs.signing-key }}\n", (WF / "release.yml").read_text())
        self.assertIn("          SIGNING_KEY: ${{ inputs.signing-key }}\n", (WF / "promote-release.yml").read_text())

    # Label handling only: build-image attests indexes, so a real single-platform tag has no provenance and fails verify.
    def test_single_platform_promoted(self):
        self.assertEqual((0, 1), self.created(img("amd64")))

    def test_index_wrong_revision_refused(self):
        self.assertEqual((1, 0), self.created(index(img("amd64"), img("arm64", rev=OTHER))))

    def test_index_wrong_version_refused(self):
        self.assertEqual((1, 0), self.created(index(img("amd64", version="1.2.2"), img("arm64"))))

    def test_single_wrong_revision_refused(self):
        self.assertEqual((1, 0), self.created(img("amd64", rev=OTHER)))

    def test_not_found_refused(self):
        self.assertEqual((1, 0), self.created(None))

    def test_tag_list_failure_refused(self):
        image = index(img("amd64"), img("arm64"))
        rc, _, created, verified = run("promote-release.yml", "- name: Promote the release commit's images",
                                       {f"{REF}:sha-{SHA[:7]}": (image, D_IDX), f"{REF}@{D_IDX}": (image, D_IDX)},
                                       env={"VERSION": "1.2.3", "IMAGES": "backend", "FAKE_REL": SHA, "FAKE_TAGS": ""})
        self.assertEqual((1, [], []), (rc, created, verified))

    def test_signer_regex_matches_only_v1_and_release_pins(self):
        base = "https://github.com/fjcloudaiconsulting/.github/.github/workflows/build-image.yml@"
        for ref, ok in (("refs/tags/v1", True), (PIN, True), (PIN2, True), ("e" * 40, False), ("f" * 40, False),
                        ("2" * 40, False), ("refs/heads/main", False), (PIN + "x", False), ("refs/tags/v1.7.0", False)):
            self.assertEqual(ok, bool(re.fullmatch(SIGNER.strip("^$"), base + ref)), ref)
        self.assertIsNone(re.fullmatch(SIGNER.strip("^$"), base.replace("fjcloudaiconsulting/", "fjcloudaiconsultingX/") + PIN))


if __name__ == "__main__":
    unittest.main()
