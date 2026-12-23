import type { Element, ElementContent, Root } from "hast";
import bash from "highlight.js/lib/languages/bash";
import dockerfile from "highlight.js/lib/languages/dockerfile";
import json from "highlight.js/lib/languages/json";
import python from "highlight.js/lib/languages/python";
import sql from "highlight.js/lib/languages/sql";
import yaml from "highlight.js/lib/languages/yaml";
import { createLowlight } from "lowlight";

// Only the languages the lessons use: the full set would add hundreds of kilobytes.
const lowlight = createLowlight({ bash, dockerfile, json, python, sql, yaml });

const text = (n: ElementContent | Root): string =>
  n.type === "text" ? n.value : "children" in n ? n.children.map((c) => text(c as ElementContent)).join("") : "";

/** Rehype plugin: colours fenced code that names a language. Plain output blocks are left alone. */
export function rehypeCodeColours() {
  const walk = (node: Root | Element) => {
    for (const child of node.children) {
      if (child.type !== "element") continue;
      if (child.tagName === "code" && (node as Element).tagName === "pre") {
        const cls = child.properties.className;
        const lang = (Array.isArray(cls) ? cls : []).map(String).find((c) => c.startsWith("language-"))?.slice(9);
        if (lang && lowlight.registered(lang)) child.children = lowlight.highlight(lang, text(child)).children as ElementContent[];
      } else walk(child);
    }
  };
  return walk;
}
