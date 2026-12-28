"""Optional Chromium/Playwright transport: URI and file binding, requests,
DOM capture, screenshots, bounded lifecycle and atomic report publication.
No automatic installs or credentials. Blood owns HTTP policy and analysis.
"""

import asyncio
import json
import os
import shutil
import tempfile
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit


from ._abi import call


MAX_PATH = 4096
MAX_FILE_BYTES = 8 * 1024 * 1024
ASSET_SUFFIXES = {
    ".html",
    ".htm",
    ".css",
    ".js",
    ".mjs",
    ".json",
    ".svg",
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".webp",
    ".avif",
    ".ico",
    ".woff",
    ".woff2",
    ".ttf",
    ".otf",
    ".mp4",
    ".webm",
}


def _bounded_string(value, field):
    if (
        not isinstance(value, str)
        or not value.strip()
        or len(value) > MAX_PATH
        or any(ord(c) < 32 for c in value)
        or "\\" in value
    ):
        raise ValueError(
            f"{field} must be a nonempty string of at most 4096 characters without control characters or backslashes"
        )


def _no_symlinks(path):
    if any(part.is_symlink() for part in [path, *path.parents]):
        raise ValueError("symlink paths are not permitted")


def _http_origin(url):
    decision = call("browser_policy", {"url": url})
    if not decision.get("ok"):
        raise ValueError(decision["error"])
    origin = urlsplit(decision["origin"])
    return origin.scheme, origin.hostname, origin.port


def _file_path(url):
    parsed = urlsplit(url)
    if parsed.scheme != "file" or parsed.netloc or parsed.query:
        raise ValueError("file URI must be local, absolute and have no query")
    path = Path(unquote(parsed.path))
    if not path.is_absolute() or "\x00" in str(path):
        raise ValueError("file URI must contain an absolute local path")
    return path


def _validate_target(target):
    _bounded_string(target, "target")
    parsed = urlsplit(target)
    if parsed.scheme == "http":
        return {"url": target, "origin": _http_origin(target), "file_root": None}
    if parsed.scheme and parsed.scheme != "file":
        raise ValueError("target must be a local HTML file or literal-loopback HTTP URL")
    path = _file_path(target) if parsed.scheme == "file" else Path(target).absolute()
    _no_symlinks(path)
    path = path.resolve(strict=True)
    if path.suffix.lower() not in {".html", ".htm"} or not path.is_file():
        raise ValueError("local target must be an existing .html or .htm file")
    if path.stat().st_size > MAX_FILE_BYTES:
        raise ValueError("local HTML exceeds the 8 MiB file limit")
    fragment = "#" + parsed.fragment if parsed.scheme == "file" and parsed.fragment else ""
    return {"url": path.as_uri() + fragment, "origin": None, "file_root": str(path.parent)}


def _allowed_request(url, policy):
    try:
        _bounded_string(url, "request URL")
        if policy["origin"] is not None:
            return _http_origin(url) == policy["origin"]
        path = _file_path(url)
        _no_symlinks(path)
        relative = path.resolve(strict=True).relative_to(Path(policy["file_root"]))
        return (
            not any(part.startswith(".") for part in relative.parts)
            and path.is_file()
            and path.suffix.lower() in ASSET_SUFFIXES
            and path.stat().st_size <= MAX_FILE_BYTES
        )
    except (ValueError, OSError):
        return False


_POLICY = call("browser_settings", {})
if "limits" not in _POLICY:
    raise ImportError(_POLICY.get("error", "Hardlight browser policy unavailable"))
LIMITS, VIEWS = _POLICY["limits"], _POLICY["views"]
DOM_SCRIPT = Path(__file__).with_name("observe.js").read_text(encoding="utf8")


def _finish_observations(dom):
    paint = call("browser_paint", {"rows": dom["contrast"]})
    if not paint.get("ok"):
        raise ValueError(paint["error"])
    dom["contrast"] = paint["items"]
    coverage = dom["coverage"]
    counts = coverage["finding_counts"]
    dom["triage"] = call(
        "browser_classify",
        {
            "sampled_elements": coverage["sampled_elements"],
            "truncated": coverage["truncated"] or bool(coverage["findings_truncated"]),
            "missing_accessible_names": counts.get("missing_accessible_names", 0),
            "broken_images": counts.get("broken_images", 0),
            "duplicate_ids": counts.get("duplicate_ids", 0),
            "overflow": dom["horizontal_overflow"]["detected"],
            "contrast_fail": paint["failed"],
            "contrast_unknown": paint["uncertain"],
        },
    )
    if not dom["triage"].get("ok"):
        raise ValueError(dom["triage"]["error"])


def _prepare_output(output_dir):
    _bounded_string(output_dir, "output_dir")
    output = Path(output_dir).absolute()
    _no_symlinks(output)
    if output.exists() and not output.is_dir():
        raise ValueError("output_dir must be a directory, not a source file")
    output.mkdir(parents=True, exist_ok=True)
    report = output / "report.json"
    _no_symlinks(report)
    if report.exists():
        if not report.is_file() or report.stat().st_size > 4 * 1024 * 1024:
            raise ValueError("refusing to replace a non-report output target")
        previous = json.loads(report.read_text(encoding="utf-8"))
        if not isinstance(previous, dict) or previous.get("hardlight_browser_report") != 1:
            raise ValueError("report.json exists but is not a Hardlight browser report; choose another output_dir")
    return output.resolve(), report


def _atomic_report(path, result):
    descriptor, temporary = tempfile.mkstemp(prefix=".hardlight-", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            json.dump(result, stream, ensure_ascii=True, indent=2, allow_nan=False)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def _record(result, collection, item):
    if len(result[collection]) < LIMITS["events_per_collection"]:
        result[collection].append(item)
    else:
        result["events_truncated"][collection] = True


def _browser_executable(playwright, executable):
    if executable is not None:
        _bounded_string(executable, "executable")
        candidate = Path(executable).absolute()
    else:
        candidate = next(
            (
                Path(found)
                for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser")
                if (found := shutil.which(name))
            ),
            Path(playwright.chromium.executable_path),
        )
    if not candidate.is_file() or not os.access(candidate, os.X_OK):
        raise RuntimeError(
            "No installed Chrome/Chromium found. Install a browser yourself or pass executable; Hardlight never installs one."
        )
    return str(candidate)


async def _close(resource, method, result):
    if resource is not None:
        try:
            await asyncio.wait_for(getattr(resource, method)(), timeout=3)
        except Exception as exc:
            result["cleanup_errors"].append(str(exc)[:1000])


async def _capture_viewport(page, screenshot, target):
    """Retry only Chromium's transient missing frame, never the navigation."""
    from playwright.async_api import Error as PlaywrightError

    changed = False

    def navigated(frame):
        nonlocal changed
        if frame == page.main_frame:
            changed = True

    def check_page():
        if changed or page.is_closed() or page.url != target:
            raise RuntimeError("Page changed during viewport capture")

    page.on("framenavigated", navigated)
    try:
        check_page()
        attempts = 1
        try:
            await page.screenshot(path=str(screenshot), full_page=False, timeout=5000)
        except PlaywrightError as exc:
            if "Protocol error (Page.captureScreenshot): Unable to capture screenshot" not in str(exc):
                raise
            check_page()
            await page.evaluate("() => new Promise(done => requestAnimationFrame(() => done()))")
            check_page()
            attempts = 2
            await page.screenshot(path=str(screenshot), full_page=False, timeout=5000)
        check_page()
        return attempts
    finally:
        page.remove_listener("framenavigated", navigated)


async def _run(policy, run_dir, executable, result):
    try:
        from playwright.async_api import async_playwright
    except ImportError as exc:
        raise RuntimeError(
            "Optional browser audit requires Playwright in this Python environment; no dependencies are installed automatically."
        ) from exc
    playwright = browser = context = None
    try:
        playwright = await asyncio.wait_for(async_playwright().start(), timeout=10)
        path = _browser_executable(playwright, executable)
        result["executable"] = path
        browser = await playwright.chromium.launch(
            executable_path=path,
            headless=True,
            chromium_sandbox=True,
            timeout=10000,
            args=[
                "--disable-background-networking",
                "--disable-component-update",
                "--disable-domain-reliability",
                "--disable-sync",
                "--no-default-browser-check",
                "--no-first-run",
                "--force-webrtc-ip-handling-policy=disable_non_proxied_udp",
            ],
        )
        result["browser_version"] = browser.version
        for name, width, height, motion in VIEWS:
            try:
                context = await browser.new_context(
                    viewport={"width": width, "height": height},
                    device_scale_factor=1,
                    reduced_motion=motion,
                    service_workers="block",
                    accept_downloads=False,
                    permissions=[],
                    java_script_enabled=True,
                )
                if not callable(getattr(context, "route_web_socket", None)):
                    raise RuntimeError(
                        "Browser audit requires Playwright >=1.48 for WebSocket blocking; update it explicitly."
                    )
                context.set_default_timeout(LIMITS["operation_ms"])
                context.set_default_navigation_timeout(LIMITS["navigation_ms"])
                requests = 0

                async def route_request(route):
                    nonlocal requests
                    request = route.request
                    requests += 1
                    url = request.url
                    sensitive = any(k in request.headers for k in ("authorization", "proxy-authorization", "cookie"))
                    origin = policy["origin"]
                    if origin:
                        host = "[::1]" if origin[1] == "::1" else origin[1]
                        decision = call(
                            "browser_policy",
                            {
                                "url": url,
                                "origin": f"http://{host}:{origin[2]}",
                                "method": request.method,
                                "kind": request.resource_type,
                                "requests": requests,
                                "sensitive": sensitive,
                            },
                        )
                        allowed = decision.get("ok") is True
                        reason = decision.get("error", "outside allowed origin/directory")
                    else:
                        allowed = (
                            _allowed_request(url, policy)
                            and requests <= LIMITS["requests_per_context"]
                            and not sensitive
                            and request.method in ("GET", "HEAD")
                        )
                        reason = "outside allowed directory or request scope"
                    if allowed and policy["origin"] is not None:
                        # continue_() lets Chromium follow redirects without another
                        # route callback. Inspect Location before giving it to Chrome.
                        response = await route.fetch(max_redirects=0, max_retries=0, timeout=5000)
                        location = response.headers.get("location")
                        if 300 <= response.status < 400 and location:
                            destination = urljoin(url, location)
                            if not _allowed_request(destination, policy):
                                _record(
                                    result,
                                    "blocked_requests",
                                    {
                                        "view": name,
                                        "url": destination[:MAX_PATH],
                                        "reason": "cross-origin redirect blocked",
                                    },
                                )
                                await response.dispose()
                                await route.abort("blockedbyclient")
                                return
                        await route.fulfill(response=response)
                        await response.dispose()
                    elif allowed:
                        await route.continue_()
                    else:
                        _record(result, "blocked_requests", {"view": name, "url": url[:MAX_PATH], "reason": reason})
                        await route.abort("blockedbyclient")

                async def block_socket(socket):
                    _record(
                        result,
                        "blocked_requests",
                        {"view": name, "url": socket.url[:MAX_PATH], "reason": "WebSockets disabled"},
                    )
                    await socket.close()

                async def safe_route(route):
                    try:
                        await route_request(route)
                    except Exception as exc:
                        _record(
                            result,
                            "request_errors",
                            {"view": name, "url": route.request.url[:MAX_PATH], "error": str(exc)[:1000]},
                        )
                        try:
                            await route.abort("failed")
                        except Exception:
                            pass  # Context teardown can already have cancelled the route.

                await context.route("**/*", safe_route)
                await context.route_web_socket("**/*", block_socket)
                await context.add_init_script("""Object.defineProperty(globalThis, 'RTCPeerConnection', {value:undefined, configurable:false});
                    Object.defineProperty(globalThis, 'webkitRTCPeerConnection', {value:undefined, configurable:false});""")
                page = await context.new_page()
                page.on(
                    "console",
                    lambda message: _record(
                        result, "console", {"view": name, "type": message.type, "text": message.text[:1000]}
                    ),
                )
                page.on(
                    "pageerror", lambda error: _record(result, "page_errors", {"view": name, "text": str(error)[:1000]})
                )
                page.on("dialog", lambda dialog: dialog.dismiss())
                page.on("download", lambda download: download.cancel())
                context.on("page", lambda popup: popup.close() if popup != page else None)
                response = await page.goto(policy["url"], wait_until="load", timeout=LIMITS["navigation_ms"])
                if not _allowed_request(page.url, policy):
                    raise RuntimeError("page navigated outside the allowed origin/directory")
                if response is not None and response.status >= 400:
                    raise RuntimeError(f"local target returned HTTP {response.status}")
                capture_url = page.url
                dom = await asyncio.wait_for(page.evaluate(DOM_SCRIPT, LIMITS["dom_elements"]), timeout=5)
                _finish_observations(dom)
                screenshot = run_dir / (name + ".png")
                attempts = await asyncio.wait_for(_capture_viewport(page, screenshot, capture_url), timeout=5)
                frames = [frame.url[:MAX_PATH] for frame in page.frames if frame != page.main_frame]
                result["captures"].append(
                    {
                        "name": name,
                        "url": capture_url[:MAX_PATH],
                        "screenshot_attempts": attempts,
                        "initial_state": True,
                        "viewport": {"width": width, "height": height},
                        "reduced_motion": motion,
                        "screenshot": str(screenshot),
                        "dom": dom,
                        "uninspected_frames": frames[:20],
                        "frames_truncated": len(frames) > 20,
                    }
                )
            finally:
                await _close(context, "close", result)
                context = None
    finally:
        await _close(context, "close", result)
        await _close(browser, "close", result)
        await _close(playwright, "stop", result)


def audit_page(target, output_dir, executable=None):
    """Capture three fresh local initial states and write output_dir/report.json.

    ``ok`` means the runner completed, never that all findings passed. Screenshots
    use a unique child directory; only a recognized Hardlight report is replaced.
    No clicks, credentials, installed profiles, downloads or service workers.
    """
    try:
        _bounded_string(output_dir, "output_dir")
        candidate = Path(output_dir).absolute()
        _no_symlinks(candidate)
        # Preserve the no-output-on-invalid-input contract for new directories.
        # Existing evidence must instead be invalidated before target validation.
        policy = None if candidate.exists() else _validate_target(target)
        output, report = _prepare_output(output_dir)
    except (ValueError, OSError) as exc:
        return {"ok": False, "error": str(exc)}
    result = {
        "hardlight_browser_report": 1,
        "ok": False,
        "status": "running",
        "target": None,
        "report": str(report),
        "captures": [],
        "console": [],
        "page_errors": [],
        "blocked_requests": [],
        "request_errors": [],
        "cleanup_errors": [],
        "events_truncated": {},
        "limits": dict(LIMITS),
        "assessment": _POLICY["assessment"],
        "unavailable_checks": _POLICY["unavailable_checks"],
        "limitations": _POLICY["limitations"],
    }
    try:
        _atomic_report(report, result)
        if policy is None:
            policy = _validate_target(target)
        result["target"] = policy["url"]
        run_dir = Path(tempfile.mkdtemp(prefix="capture-", dir=output))
        asyncio.run(asyncio.wait_for(_run(policy, run_dir, executable, result), timeout=LIMITS["run_seconds"]))
        if result["cleanup_errors"]:
            raise RuntimeError("browser cleanup reported errors")
        result.update(ok=True, status="complete")
    except Exception as exc:
        result.update(ok=False, status="failed", error=(str(exc) or type(exc).__name__)[:2000])
    finally:
        try:
            _atomic_report(report, result)
        except OSError as exc:
            result.update(ok=False, status="failed", error=f"could not write fresh report: {exc}")
    return result
