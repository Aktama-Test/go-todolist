#!/usr/bin/env python3
"""Generate a Next.js app large enough to produce a sizeable Turbopack build cache.

Usage: gen.py <outdir> <pages> <components_per_page>
"""
import json
import os
import sys

out, pages, per_page = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])

os.makedirs(f"{out}/app", exist_ok=True)
os.makedirs(f"{out}/components", exist_ok=True)

with open(f"{out}/package.json", "w") as f:
    json.dump(
        {
            "name": "turbopack-cold-cache",
            "private": True,
            "scripts": {"build": "next build --turbopack"},
            "dependencies": {"next": "16.4.6", "react": "19.2.0", "react-dom": "19.2.0"},
        },
        f,
        indent=2,
    )

with open(f"{out}/next.config.mjs", "w") as f:
    f.write("export default {}\n")

with open(f"{out}/app/layout.jsx", "w") as f:
    f.write(
        "export default function RootLayout({ children }) {\n"
        "  return (<html lang=\"en\"><body>{children}</body></html>)\n"
        "}\n"
    )

# The Dockerfile rewrites this per run so each build carries a one-file change.
with open(f"{out}/app/run-id.js", "w") as f:
    f.write("export const RUN_ID = 'seed'\n")

with open(f"{out}/app/page.jsx", "w") as f:
    f.write("export default function Home() { return <main>home</main> }\n")

# Each component carries a data table so the module has real weight to parse,
# transform and store in the cache.
rows = ",\n".join(f"  {{ id: {i}, label: 'row-{i}', value: {i * 7 % 1000} }}" for i in range(60))

for p in range(pages):
    os.makedirs(f"{out}/app/p{p}", exist_ok=True)
    imports, uses = [], []
    for c in range(per_page):
        name = f"C{p}_{c}"
        imports.append(f"import {name} from '../../components/{name}'")
        uses.append(f"      <{name} />")
        with open(f"{out}/components/{name}.jsx", "w") as f:
            f.write(
                f"const DATA_{p}_{c} = [\n{rows}\n]\n\n"
                f"export default function {name}() {{\n"
                f"  const total = DATA_{p}_{c}.reduce((a, r) => a + r.value + {p * per_page + c}, 0)\n"
                f"  return (\n"
                f"    <section data-c=\"{name}\">\n"
                f"      <h2>{name} {{total}}</h2>\n"
                f"      <ul>{{DATA_{p}_{c}.slice(0, 5).map((r) => <li key={{r.id}}>{{r.label}}</li>)}}</ul>\n"
                f"    </section>\n"
                f"  )\n"
                f"}}\n"
            )
    with open(f"{out}/app/p{p}/page.jsx", "w") as f:
        if p == 0:
            imports.append("import { RUN_ID } from '../run-id'")
            uses.append("      <p>{RUN_ID}</p>")
        f.write("\n".join(imports))
        f.write(f"\n\nexport default function Page{p}() {{\n  return (\n    <main>\n")
        f.write("\n".join(uses))
        f.write("\n    </main>\n  )\n}\n")

print(f"generated {pages} pages, {pages * per_page} components")
