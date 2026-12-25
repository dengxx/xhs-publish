# -*- coding: utf-8 -*-
"""生成页内注入脚本：fetch 卡→File→DataTransfer→input[type=file].files→change。"""
import argparse, json, pathlib

TPL = """(async () => {
  const base = __BASE__;
  const names = __NAMES__;
  const dt = new DataTransfer();
  for (const n of names) {
    const r = await fetch(base + '/' + n);
    const b = await r.blob();
    dt.items.add(new File([b], n, { type: 'image/png' }));
  }
  const inp = document.querySelector('input[type=file]');
  if (!inp) return 'no input';
  inp.files = dt.files;
  inp.dispatchEvent(new Event('change', { bubbles: true }));
  return 'files=' + inp.files.length;
})()
"""

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--files", required=True, help="comma separated png names")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    js = TPL.replace("__BASE__", json.dumps(a.base)).replace("__NAMES__", json.dumps(a.files.split(",")))
    pathlib.Path(a.out).write_text(js, encoding="utf-8")
    print("wrote", a.out)
