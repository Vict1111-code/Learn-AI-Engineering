import { closeBrackets, closeBracketsKeymap } from "@codemirror/autocomplete";
import { defaultKeymap, history, historyKeymap, indentWithTab } from "@codemirror/commands";
import { python } from "@codemirror/lang-python";
import { bracketMatching, HighlightStyle, indentOnInput, indentUnit, syntaxHighlighting } from "@codemirror/language";
import { EditorState, Prec } from "@codemirror/state";
import { drawSelection, EditorView, highlightActiveLine, highlightActiveLineGutter, keymap, lineNumbers } from "@codemirror/view";
import { tags as t } from "@lezer/highlight";
import { useEffect, useRef } from "react";
import type { CodeInputProps } from "./CodeInput";

// Same colours as the code in lessons (see index.css).
const colours = syntaxHighlighting(HighlightStyle.define([
  { tag: t.comment, color: "#94a3b8", fontStyle: "italic" },
  { tag: [t.keyword, t.operatorKeyword, t.controlKeyword, t.definitionKeyword, t.moduleKeyword], color: "#c4b5fd" },
  { tag: [t.string, t.special(t.string)], color: "#86efac" },
  { tag: [t.number, t.bool, t.null], color: "#fdba74" },
  { tag: [t.function(t.definition(t.variableName)), t.definition(t.className)], color: "#7dd3fc" },
  { tag: t.standard(t.name), color: "#5eead4" },
  { tag: t.meta, color: "#f9a8d4" },
]));

const theme = EditorView.theme({
  "&": { height: "22rem", backgroundColor: "#020617", color: "#f1f5f9", borderRadius: "0.5rem", overflow: "hidden" },
  "&.cm-focused": { outline: "2px solid #38bdf8", outlineOffset: "1px" },
  ".cm-scroller": { fontFamily: "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace", fontSize: "14px", lineHeight: "1.6" },
  // Phones zoom the page when a focused field is smaller than 16px.
  "@media (max-width: 640px)": { ".cm-scroller": { fontSize: "16px" } },
  ".cm-content": { caretColor: "#f1f5f9", padding: "0.75rem 0" },
  ".cm-gutters": { backgroundColor: "#020617", color: "#94a3b8", border: "none" },
  ".cm-activeLine, .cm-activeLineGutter": { backgroundColor: "#1e293b80" },
  ".cm-cursor": { borderLeftColor: "#f1f5f9" },
  "&.cm-focused > .cm-scroller > .cm-selectionLayer .cm-selectionBackground, .cm-selectionBackground": { backgroundColor: "#334155" },
  "&.cm-focused .cm-matchingBracket": { backgroundColor: "#475569", outline: "1px solid #94a3b8" },
}, { dark: true });

export default function CodeEditor({ value, onChange, onRun, label, language = "python" }: CodeInputProps) {
  const host = useRef<HTMLDivElement>(null);
  const view = useRef<EditorView | null>(null);
  const latest = useRef({ onChange, onRun });
  latest.current = { onChange, onRun };

  useEffect(() => {
    const v = new EditorView({
      parent: host.current!,
      state: EditorState.create({
        doc: value,
        extensions: [
          Prec.highest(keymap.of([{ key: "Mod-Enter", run: () => { latest.current.onRun(); return true; } }])),
          lineNumbers(), highlightActiveLine(), highlightActiveLineGutter(), drawSelection(), history(),
          indentUnit.of("    "), EditorState.tabSize.of(4), indentOnInput(), bracketMatching(), closeBrackets(),
          // Brackets only: auto-closed quotes leave extras behind when someone types a closing """.
          Prec.highest(EditorState.languageData.of(() => [{ closeBrackets: { brackets: ["(", "[", "{"] } }])),
          language === "python" ? python() : [], colours, theme,
          // Tab indents. Escape then Tab moves on, so keyboard users are never trapped.
          keymap.of([...closeBracketsKeymap, ...defaultKeymap, ...historyKeymap, indentWithTab]),
          EditorView.contentAttributes.of({ "aria-label": label, autocapitalize: "off", autocorrect: "off", spellcheck: "false" }),
          EditorView.updateListener.of((u) => { if (u.docChanged) latest.current.onChange(u.state.doc.toString()); }),
        ],
      }),
    });
    view.current = v;
    return () => { v.destroy(); view.current = null; };
    // The editor owns its text after creation; outside changes arrive through the effect below.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // "Reset to starter" and similar. Sent as an edit, so it can be undone.
  useEffect(() => {
    const v = view.current;
    if (v && v.state.doc.toString() !== value) v.dispatch({ changes: { from: 0, to: v.state.doc.length, insert: value } });
  }, [value]);

  return <div ref={host} />;
}
