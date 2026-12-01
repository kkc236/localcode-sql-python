#!/usr/bin/env bash
set -euo pipefail

VERSION="${1:-3.3.0}"
ARCH="${2:-arm64}"   # arm64 (Apple Silicon) or x64 (Intel)

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
CACHE_DIR="$ROOT/build_cache/mac_${ARCH}"
APP_BUNDLE="$CACHE_DIR/LocalCode.app"
DMG_STAGE="$CACHE_DIR/dmg_stage"
RELEASE_DIR="$ROOT/release"
DMG_OUT="$RELEASE_DIR/LocalCode-v${VERSION}-mac-${ARCH}.dmg"

if [[ "$ARCH" == "arm64" ]]; then
  SWIFT_TARGET="arm64-apple-macos13.0"
  PY_URL="https://github.com/astral-sh/python-build-standalone/releases/download/20261124/cpython-3.12.16%2B20261124-aarch64-apple-darwin-install_only_stripped.tar.gz"
  PY_TAR="$CACHE_DIR/python-3.12-arm64.tar.gz"
elif [[ "$ARCH" == "x64" ]]; then
  SWIFT_TARGET="x86_64-apple-macos13.0"
  PY_URL="https://github.com/astral-sh/python-build-standalone/releases/download/20261124/cpython-3.12.16%2B20261124-x86_64-apple-darwin-install_only_stripped.tar.gz"
  PY_TAR="$CACHE_DIR/python-3.12-x64.tar.gz"
else
  echo "Unsupported ARCH: $ARCH (expected arm64 or x64)" >&2
  exit 1
fi

mkdir -p "$CACHE_DIR" "$RELEASE_DIR"
rm -rf "$APP_BUNDLE" "$DMG_STAGE"
mkdir -p "$APP_BUNDLE/Contents/MacOS" "$APP_BUNDLE/Contents/Resources/app"

echo "[1/6] Compiling native Swift macOS app ($SWIFT_TARGET)..."
swiftc -O \
  -target "$SWIFT_TARGET" \
  -framework Cocoa \
  -framework WebKit \
  "$ROOT/desktop/LocalCodeMac/LocalCodeMac.swift" \
  -o "$APP_BUNDLE/Contents/MacOS/LocalCode"
chmod +x "$APP_BUNDLE/Contents/MacOS/LocalCode"
file "$APP_BUNDLE/Contents/MacOS/LocalCode"

echo "[2/6] Generating macOS LocalCode.icns from localcode.ico..."
ICONSET="$CACHE_DIR/LocalCode.iconset"
rm -rf "$ICONSET"
mkdir -p "$ICONSET"
BASE_PNG="$CACHE_DIR/icon_base.png"
python3 - "$ROOT/localcode.ico" "$BASE_PNG" <<'PY'
import struct, sys
from pathlib import Path

ico = Path(sys.argv[1]).read_bytes()
out = Path(sys.argv[2])
count = struct.unpack_from("<H", ico, 4)[0]
best_png = None
best_dim = 0
for i in range(count):
    w, h, _, _, _, _, size, offset = struct.unpack_from("<BBBBHHII", ico, 6 + i * 16)
    dim = w or 256
    blob = ico[offset:offset + size]
    if blob.startswith(b"\x89PNG\r\n\x1a\n"):
        if best_png is None or dim > best_dim:
            best_png = blob
            best_dim = dim
if not best_png:
    raise RuntimeError("No PNG frame found inside localcode.ico")
out.write_bytes(best_png)
print(f"Extracted PNG frame from ICO: {len(best_png)} bytes")
PY

for sz in 16 32 128 256 512; do
  sips -z $sz $sz "$BASE_PNG" --out "$ICONSET/icon_${sz}x${sz}.png" >/dev/null
  sz2=$((sz * 2))
  sips -z $sz2 $sz2 "$BASE_PNG" --out "$ICONSET/icon_${sz}x${sz}@2x.png" >/dev/null
done
iconutil -c icns "$ICONSET" -o "$APP_BUNDLE/Contents/Resources/LocalCode.icns"

sed "s/<string>3.3.0<\/string>/<string>${VERSION}<\/string>/g" \
  "$ROOT/desktop/LocalCodeMac/Info.plist" > "$APP_BUNDLE/Contents/Info.plist"

echo "[3/6] Fetching standalone portable Python 3.12 for macOS ($ARCH)..."
if [[ ! -f "$PY_TAR" ]]; then
  curl -fsSL "$PY_URL" -o "$PY_TAR"
fi
tar -xzf "$PY_TAR" -C "$APP_BUNDLE/Contents/Resources"
# Verify python3 binary exists
test -x "$APP_BUNDLE/Contents/Resources/python/bin/python3"

echo "[4/6] Staging clean LocalCode curriculum & backend..."
for f in server.py index.html ai_dock.py localcode.ico LICENSE README.md; do
  cp "$ROOT/$f" "$APP_BUNDLE/Contents/Resources/app/$f"
done
cp -R "$ROOT/docs" "$APP_BUNDLE/Contents/Resources/app/docs"
cp -R "$ROOT/slides" "$APP_BUNDLE/Contents/Resources/app/slides"
cp -R "$ROOT/slides_cache" "$APP_BUNDLE/Contents/Resources/app/slides_cache"

# Export clean 38 built-in problems & 48 built-in problem_specs (zero personal progress/drills)
python3 - "$ROOT" "$APP_BUNDLE/Contents/Resources/app" <<'PY'
import json, sys
from pathlib import Path

root = Path(sys.argv[1])
stage = Path(sys.argv[2])
sys.path.insert(0, str(root))
import server

bank = json.loads((root / "problems.json").read_text(encoding="utf-8"))
clean_problems = [p for p in bank.get("problems", []) if not p.get("custom")]
bank["problems"] = clean_problems
(stage / "problems.json").write_text(json.dumps(bank, ensure_ascii=False, indent=2), encoding="utf-8")

specs_dir = stage / "problem_specs"
specs_dir.mkdir(parents=True, exist_ok=True)
for d in bank.get("days", []):
    (specs_dir / f"day{int(d['day']):02d}.md").write_text(server.render_day_spec_md(bank, int(d["day"])), encoding="utf-8")
for p in clean_problems:
    (specs_dir / server.safe_spec_filename(p["id"])).write_text(server.render_problem_spec_md(bank, p), encoding="utf-8")
print(f"CLEAN_MAC_PAYLOAD_OK: problems={len(clean_problems)} specs={len(list(specs_dir.glob('*.md')))}")
PY

echo "[5/6] Ad-hoc signing LocalCode.app and running native E2E smoke test..."
codesign --force --deep --sign - "$APP_BUNDLE"
codesign --verify --deep --strict "$APP_BUNDLE"

# Run live backend smoke test on native host arch
HOST_ARCH="$(uname -m)"
if [[ ("$ARCH" == "arm64" && "$HOST_ARCH" == "arm64") || ("$ARCH" == "x64" && "$HOST_ARCH" == "x86_64") ]]; then
  TEST_DATA_DIR="$CACHE_DIR/e2e_data_dir"
  rm -rf "$TEST_DATA_DIR"
  LOCALCODE_DATA_DIR="$TEST_DATA_DIR" \
    "$APP_BUNDLE/Contents/Resources/python/bin/python3" \
    "$APP_BUNDLE/Contents/Resources/app/server.py" --port 18796 --no-browser &
  SRV_PID=$!
  sleep 1.5
  "$APP_BUNDLE/Contents/Resources/python/bin/python3" - <<'PY'
import http.client, json

def req(method, path, body=None):
    c = http.client.HTTPConnection("127.0.0.1", 18796, timeout=5)
    data = json.dumps(body, ensure_ascii=False).encode("utf-8") if body is not None else None
    hdr = {"Content-Type": "application/json"} if data is not None else {}
    c.request(method, path, body=data, headers=hdr)
    r = c.getresponse()
    raw = r.read()
    c.close()
    return r.status, json.loads(raw)

st, h = req("GET", "/api/health")
assert st == 200 and h["version"] == "3.2.2", (st, h)
st, bank = req("GET", "/api/problems")
assert len(bank["problems"]) == 38, len(bank["problems"])

sql_p = next(p for p in bank["problems"] if p["id"] == "d01-sql-1")
st, r1 = req("POST", "/api/run", {"problem_id": "d01-sql-1", "code": sql_p["solution"], "mode": "submit", "elapsed_delta_sec": 25})
assert st == 200 and r1["status"] == "accepted" and r1["score_card"]["grade"] == "S", r1

py_p = next(p for p in bank["problems"] if p["id"] == "d02-py-1")
st, r2 = req("POST", "/api/run", {"problem_id": "d02-py-1", "code": py_p["solution"], "mode": "submit", "elapsed_delta_sec": 20})
assert st == 200 and r2["status"] == "accepted" and r2["score_card"]["grade"] == "S", r2

st, md = req("POST", "/api/spec-md", {"scope": "problem", "id": "d01-sql-1"})
assert st == 200 and "表名" in md["gpt_bundle"], st
print(f"MAC_E2E_OK: v={h['version']} py={h['python']} sqlite={h['sqlite']} probs=38 sql=S py=S md=OK")
PY
  kill "$SRV_PID" 2>/dev/null || true
  wait "$SRV_PID" 2>/dev/null || true
  test -f "$TEST_DATA_DIR/progress.json"
  test ! -f "$APP_BUNDLE/Contents/Resources/app/progress.json"
  rm -rf "$TEST_DATA_DIR"
  echo "MAC_READONLY_BUNDLE_DATA_ISOLATION_OK"
fi

echo "[6/6] Packaging drag-to-Applications DMG ($DMG_OUT)..."
mkdir -p "$DMG_STAGE"
cp -R "$APP_BUNDLE" "$DMG_STAGE/LocalCode.app"
ln -s /Applications "$DMG_STAGE/Applications"
cat > "$DMG_STAGE/首次打开说明.txt" <<'TXT'
LocalCode · 10 天 SQL & Python 沉浸式学习舱（macOS 版）

【安装方法】
1. 将 LocalCode.app 拖入右侧 Applications（应用程序）文件夹。
2. 首次打开开源未公证应用时，如 macOS 提示“无法验证开发者”或“已损坏”：
   - 方式 A：右键（或按住 Control 单击）LocalCode.app -> 选择「打开」-> 再次点击「打开」；
   - 方式 B（若系统拦截）：打开「终端」，执行一次：
     xattr -cr /Applications/LocalCode.app
     之后即可正常双击启动！

【数据存储位置】
你的刷题进度、草稿、评分与自定义巩固题自动保存在：
~/Library/Application Support/LocalCode/
（升级替换 LocalCode.app 不会丢失任何记录）
TXT

rm -f "$DMG_OUT"
hdiutil create -volname "LocalCode ${VERSION}" -srcfolder "$DMG_STAGE" -ov -format UDZO "$DMG_OUT"
ls -lh "$DMG_OUT"
echo "MAC_DMG_BUILD_COMPLETE: $DMG_OUT"
