import type { PyodideInterface } from "pyodide";

/** Not in Pyodide's own collection, so the platform serves these four small files itself (public/wheels). */
export const WHEELS = ["blinker-1.9.0-py3-none-any.whl", "itsdangerous-2.2.0-py3-none-any.whl", "werkzeug-3.1.9-py3-none-any.whl", "flask-3.1.3-py3-none-any.whl"];

/** The browser's Python has no OpenSSL, so hashlib has no scrypt. This is the same scrypt from another library: the hashes are identical. */
const SCRYPT = `
import hashlib
if not hasattr(hashlib, "scrypt"):
    from Crypto.Protocol.KDF import scrypt as _scrypt
    def scrypt(password, *, salt, n, r, p, maxmem=0, dklen=64):
        return _scrypt(password, salt, dklen, n, r, p)
    hashlib.scrypt = scrypt
`;

const loaded = new WeakMap<PyodideInterface, Set<string>>();

/** Gets only what this code uses. Packages are large, and many learners have slow connections. */
export async function prepare(py: PyodideInterface, code: string, wheel: (name: string) => Promise<ArrayBuffer | Uint8Array<ArrayBuffer>>): Promise<void> {
  const done = loaded.get(py) ?? loaded.set(py, new Set()).get(py)!;
  if (/\b(flask|werkzeug)\b/.test(code) && !done.has("flask")) {
    await py.loadPackage(["jinja2", "click"]);
    const extractDir = py.runPython("import sysconfig; sysconfig.get_path('purelib')");      // without this they land in the current folder, which the scratchpad leaves
    for (const w of WHEELS) py.unpackArchive(await wheel(w), "whl", { extractDir });
    py.runPython("import importlib; importlib.invalidate_caches()");
    done.add("flask");
  }
  if (/werkzeug\.security|\bscrypt\b/.test(code) && !done.has("scrypt")) {
    await py.loadPackage("pycryptodome");
    py.runPython(SCRYPT);
    done.add("scrypt");
  }
  await py.loadPackagesFromImports(code);
}
