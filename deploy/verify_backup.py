"""Restore a Windows backup pair in offline tmpfs PostgreSQL. See DEPLOYMENT.md."""

import argparse
import hashlib
import os
import re
import secrets
import subprocess
import sys
import time
from pathlib import Path

PG = "postgres:17@sha256:1b1eb5b6a5814539681da4115da7c68dba070af277f94e0a771b05d3b2ff4b3a"
OPENSSL = r"C:\Program Files\Git\usr\bin\openssl.exe"


def run(*args: str, data: bytes = b"") -> bytes:
    result = subprocess.run(args, input=data, capture_output=True, timeout=180)
    if result.returncode:
        raise SystemExit(f"{Path(args[0]).name} {args[1]} failed. Private diagnostics suppressed.")
    return result.stdout


def verify(stamp: str) -> None:
    if not re.fullmatch(r"\d{8}T\d{6}Z", stamp) or sys.stdin.isatty():
        raise SystemExit("Use the documented Windows restore command")
    os.chdir(Path(os.environ["LOCALAPPDATA"]) / "RelayNDR" / "production")
    directory = Path(stamp)
    sums = (directory / "SHA256SUMS").read_text().splitlines()
    for name in ("db.cms", "evaluator-db.cms", "release"):
        with (directory / name).open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        if f"{digest}  {name}" not in sums:
            raise SystemExit("Snapshot checksum mismatch")
    key = sys.stdin.buffer.readline().strip()
    if not key:
        raise SystemExit("Recovery profile unavailable")
    os.environ["POSTGRES_PASSWORD"] = secrets.token_hex(32)
    cid = (
        run(
            "docker",
            "run",
            "--rm",
            "--pull=never",
            "-d",
            "--network",
            "none",
            "--tmpfs",
            "/var/lib/postgresql/data:rw,size=512m",
            "-e",
            "POSTGRES_PASSWORD",
            PG,
        )
        .decode()
        .strip()
    )

    def execute(*args: str, data: bytes = b"") -> bytes:
        return run("docker", "exec", "-i", cid, *args, data=data)

    def query(db: str, sql: str) -> str:
        return (
            execute("psql", "-XAt", "-v", "ON_ERROR_STOP=1", "-U", "postgres", "-d", db, "-c", sql)
            .decode()
            .strip()
        )

    try:
        for _ in range(30):
            ready = subprocess.run(
                ["docker", "exec", cid, "pg_isready", "-h", "127.0.0.1", "-q", "-U", "postgres"]
            )
            if ready.returncode == 0:
                break
            time.sleep(1)
        else:
            raise SystemExit("Temporary database did not become ready")
        query("postgres", "CREATE ROLE relay_app LOGIN NOSUPERUSER")
        for service, db in [("db", "reviewer"), ("evaluator-db", "evaluator")]:
            # Match the Windows newline used by Git OpenSSL at key creation.
            archive = run(
                OPENSSL,
                "cms",
                "-decrypt",
                "-binary",
                "-inform",
                "DER",
                "-in",
                str(directory / f"{service}.cms"),
                "-recip",
                "recipient.crt",
                "-inkey",
                "recovery.key",
                "-passin",
                "stdin",
                data=key + b"\r\n",
            )
            if not archive.startswith(b"PGDMP"):
                raise SystemExit("Unexpected dump format")
            query("postgres", f"CREATE DATABASE {db} OWNER relay_app")
            execute(
                "pg_restore",
                "-U",
                "relay_app",
                "--single-transaction",
                "--no-owner",
                "--no-acl",
                "-d",
                db,
                data=archive,
            )
            del archive
            revision = query(db, "SELECT version_num FROM alembic_version")
            if revision not in {"0008_operator_reply", "0009_workflow_decision"}:
                raise SystemExit("Review the release revision before continuing")
            counts = (
                execute(
                    "psql",
                    "-XAt",
                    "-v",
                    "ON_ERROR_STOP=1",
                    "-U",
                    "relay_app",
                    "-d",
                    db,
                    data=(
                        b"SELECT format('SELECT %L, count(*) FROM %I.%I',"
                        b"schemaname||'.'||tablename,schemaname,tablename) FROM pg_tables "
                        b"WHERE schemaname IN ('public','relay_frontend_demo') "
                        b"ORDER BY schemaname,tablename \\gexec\n"
                    ),
                )
                .decode()
                .splitlines()
            )
            expected = 22 if db == "reviewer" else 11
            if revision == "0009_workflow_decision":
                expected += 2 if db == "reviewer" else 1
            if len(counts) != expected:
                raise SystemExit("Unexpected restored schema")
            print(db, revision, *counts, sep="\n")
    finally:
        run("docker", "stop", cid)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stamp")
    verify(parser.parse_args().stamp)
