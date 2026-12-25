import json
import os
import sqlite3
import threading
import time
import urllib.error
import urllib.request
from contextlib import contextmanager
from dataclasses import dataclass, field
from urllib.parse import urlsplit

from .common import encode, need, sha, text
from .prompts import AUTHOR, messages, parse


class InvalidReply(Exception):
    pass


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


@dataclass(frozen=True)
class Endpoint:
    url: str
    key: str = field(repr=False)


def is_loopback(host):
    from ipaddress import ip_address

    try:
        return ip_address(host).is_loopback
    except ValueError:
        return False


def endpoints(env):
    base = env.get("CAPS_ENDPOINT", "").strip().rstrip("/")
    review = env.get("CAPS_REVIEW_ENDPOINT", base).strip().rstrip("/")
    key = env.get("CAPS_TOKEN", "").strip()
    review_key = env.get("CAPS_REVIEW_TOKEN", key if base == review else "").strip()
    result = {}
    for name, url, token in (("author", base, key), ("review", review, review_key)):
        u = urlsplit(url)
        local = u.hostname == "localhost" or (u.hostname and is_loopback(u.hostname))
        need(
            u.hostname
            and (u.scheme == "https" or (local and u.scheme == "http"))
            and not (
                u.username is not None
                or u.password is not None
                or u.query
                or u.fragment
                or any(c.isspace() for c in url)
            ),
            f"{name} requires a valid versioned endpoint without credentials",
        )
        need(token or local, f"{name} token missing")
        result[name] = Endpoint(url + "/chat/completions", token)
    return result


def send(endpoint, payload):
    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    if endpoint.key:
        headers["Authorization"] = "Bearer " + endpoint.key
    req = urllib.request.Request(endpoint.url, encode(payload).encode(), headers)
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
    with opener.open(req, timeout=300) as response:
        result = json.load(response)
    choices = result.get("choices")
    need(isinstance(choices, list) and len(choices) == 1, "expected one completion")
    choice = choices[0]
    message = choice["message"]
    need(not message.get("tool_calls") and not message.get("function_call"), "unexpected tool call")
    return dict(
        model=result.get("model"),
        usage=result.get("usage"),
        id=result.get("id"),
        finish=choice.get("finish_reason"),
        content=message.get("content"),
    )


@contextmanager
def exclusive(folder):
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / "worker.lock").open("a+b") as f:
        f.seek(0)
        if os.name == "nt":
            import msvcrt

            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl

            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


class Client:
    def __init__(
        self, folder, config, routes, parallel, max_calls=None, replay=False, transport=send
    ):
        self.folder, self.config, self.routes = folder, config, routes
        self.transport, self.replay, self.max_calls = transport, replay, max_calls
        self.lock, self.halt = threading.Lock(), threading.Event()
        self.limits = {ep: threading.BoundedSemaphore(parallel) for ep in set(routes.values())}
        self.workers = parallel * len(self.limits)
        path = folder / "calls.sqlite"
        need(not replay or path.is_file(), "missing receipts")
        self.db = sqlite3.connect(path, check_same_thread=False, isolation_level=None)
        self.db.execute(
            """CREATE TABLE IF NOT EXISTS calls(
            name TEXT PRIMARY KEY, request TEXT, started REAL, ended REAL, response TEXT, checksum TEXT)"""
        )
        self.count = self.db.execute("SELECT COUNT(*) FROM calls").fetchone()[0]
        pending = self.db.execute(
            "SELECT name FROM calls WHERE response IS NULL LIMIT 1"
        ).fetchone()
        if pending:
            self.db.close()
            raise ValueError("unresolved call, refusing to resend " + pending[0])
        self.initial_count = self.count
        self.cached = 0

    def close(self):
        self.db.close()

    def request(self, name, route, payload):
        endpoint = self.routes[route]
        body = encode(dict(route=endpoint.url if self.replay else sha(endpoint.url), **payload))
        with self.limits[endpoint]:
            with self.lock:
                rows = self.db.execute(
                    "SELECT request,response,checksum FROM calls WHERE name=? OR name GLOB ? ORDER BY rowid",
                    (name, name + "#*"),
                ).fetchall()
                for req, raw, digest in rows:
                    need(body == req, "changed request " + name)
                    need(raw is not None, "unresolved call, refusing to resend " + name)
                    need(sha([body, raw]) == digest, "receipt mismatch " + name)
                if rows:
                    self.cached += len(rows)
                    prior = json.loads(rows[-1][1])
                    if prior.get("http") not in (401, 403, 402) and not (
                        prior.get("http") == 429 and name.endswith("/1")
                    ):
                        return prior
                    name += f"#{len(rows)}"
                need(not self.replay, "missing receipt " + name)
                need(
                    not self.halt.is_set() and not (self.folder / "STOP").exists(),
                    "dispatch stopped",
                )
                need(self.max_calls is None or self.count < self.max_calls, "reached --max-calls")
                self.db.execute(
                    "INSERT INTO calls(name,request,started) VALUES(?,?,?)",
                    (name, body, time.time()),
                )
                self.count += 1
                if self.count % 25 == 0:
                    print(f"calls {self.count} · {name}", flush=True)
            try:
                result = self.transport(endpoint, payload)
            except urllib.error.HTTPError as error:
                result = {"http": error.code}
                error.close()
            except Exception as error:
                self.halt.set()
                raise RuntimeError(
                    f"{name} transport or response failure {type(error).__name__}, unresolved receipt retained"
                ) from None
            raw = encode(result)
            with self.lock:
                self.db.execute(
                    "UPDATE calls SET response=?,checksum=?,ended=? WHERE name=?",
                    (raw, sha([body, raw]), time.time(), name),
                )
            return result

    def ask(self, path, role, **data):
        route = "author" if role in AUTHOR else "review"
        payload = dict(
            model=self.config[route],
            stream=False,
            messages=messages(role, data, self.config["language"]),
        )
        name = f"{path}/{role}"
        for attempt in range(2):
            result = self.request(f"{name}/{attempt}", route, payload)
            if "http" in result:
                if result["http"] == 429 and not attempt:
                    if not self.replay:
                        time.sleep(2)
                    continue
                self.halt.set()
                raise RuntimeError(f"{name} HTTP {result['http']}, check endpoint and quota")
            try:
                need(result["finish"] == "stop" and text(result["content"]), "incomplete")
                return parse(role, result["content"], data)
            except (ValueError, TypeError, KeyError) as err:
                if attempt:
                    raise InvalidReply(name + " invalid or incomplete output") from err
