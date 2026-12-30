"""Offline validation of B02 candidate pin metadata, not artifact or build verification."""
import argparse
import json
from pathlib import Path
import re
import sys

MAX_BYTES = 65536
PLATFORMS = {"linux-x86_64", "linux-arm64", "macos-arm64", "windows-x86_64"}
COMPILER_NOTES = {
    "published hashes only",
    "linux-x86_64 archive verified, version and typecheck and VM test passed; native link blocked",
}


class PinError(ValueError):
    pass


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise PinError("duplicate JSON member")
        result[key] = value
    return result


def require_fields(obj, keys, section):
    if type(obj) is not dict or set(obj) != set(keys):
        raise PinError(section + ": unexpected or missing fields")


def require_equal(value, expected, field):
    if type(value) is not type(expected) or value != expected:
        raise PinError(field + ": unexpected value")


def require_hex(value, length, field):
    if type(value) is not str or re.fullmatch(r"[0-9a-f]{" + str(length) + r"}", value) is None or value == "0" * length:
        raise PinError(field + ": invalid immutable object identifier or digest")


def reject_constant(value):
    raise PinError("nonstandard JSON constant")


def parse_manifest(raw):
    if type(raw) is not bytes or len(raw) > MAX_BYTES:
        raise PinError("manifest exceeds input bound or is not bytes")
    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object, parse_constant=reject_constant)
    except PinError:
        raise
    except (UnicodeError, ValueError, RecursionError) as error:
        raise PinError("invalid JSON manifest") from error


def validate(doc):
    require_fields(doc, {"schema", "engine", "compiler"}, "manifest")
    require_equal(doc["schema"], 1, "schema")
    engine, compiler = doc["engine"], doc["compiler"]
    require_fields(engine, {"repo", "commit", "license", "licenseBlob", "noticeBlob", "archiveSha256", "validation"}, "engine")
    require_fields(compiler, {"repo", "tag", "commit", "license", "licenseBlob", "installerSha256", "releaseArchiveSha256", "validation"}, "compiler")
    require_equal(engine["repo"], "https://github.com/context-dot-dev/blood-browser", "engine.repo")
    require_equal(compiler["repo"], "https://github.com/anomalyco/blood", "compiler.repo")
    for key, section in (("engine", engine), ("compiler", compiler)):
        require_equal(section["license"], "MIT", key + ".license")
        require_hex(section["commit"], 40, key + ".commit")
        require_hex(section["licenseBlob"], 40, key + ".licenseBlob")
    require_hex(engine["noticeBlob"], 40, "engine.noticeBlob")
    if engine["archiveSha256"] is not None:
        require_hex(engine["archiveSha256"], 64, "engine.archiveSha256")
    require_equal(engine["validation"], "unbuilt", "engine.validation")
    if type(compiler["tag"]) is not str or re.fullmatch(r"v(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)", compiler["tag"]) is None:
        raise PinError("compiler.tag: expected a fixed release version")
    require_hex(compiler["installerSha256"], 64, "compiler.installerSha256")
    require_fields(compiler["releaseArchiveSha256"], PLATFORMS, "compiler.releaseArchiveSha256")
    for platform, digest in compiler["releaseArchiveSha256"].items():
        require_hex(digest, 64, "compiler.releaseArchiveSha256." + platform)
    if type(compiler["validation"]) is not str or compiler["validation"] not in COMPILER_NOTES:
        raise PinError("compiler.validation: unknown schema 1 evidence label")
    return {
        "metadata": "valid",
        "engineArchiveDigest": "missing" if engine["archiveSha256"] is None else "recorded",
        "engineArchiveBytes": "not checked",
        "engineBuild": "unverified",
        "compilerArchiveBytes": "not checked",
        "compilerEvidenceLabel": "historical linux-x86_64 smoke" if compiler["validation"] != "published hashes only" else "published expected hashes",
        "b02": "held",
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest", type=Path, nargs="?", default=Path(__file__).with_name("pins.json"))
    args = parser.parse_args()
    try:
        with args.manifest.open("rb") as source:
            result = validate(parse_manifest(source.read(MAX_BYTES + 1)))
    except (OSError, PinError) as error:
        print("Invalid pin metadata: " + (str(error) if isinstance(error, PinError) else "could not read manifest"), file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
