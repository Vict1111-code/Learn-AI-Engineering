import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import type { Element, ElementContent } from "hast";
import { rehypeCodeColours } from "../highlight";
import RunnableCode from "./RunnableCode";
import { canRun } from "./Scratchpad";

const text = (n: ElementContent): string => n.type === "text" ? n.value : "children" in n ? n.children.map(text).join("") : "";

/** The Python source of a fenced block, or null when the block is another language or the page cannot run it. */
function pythonOf(pre: Element | undefined): string | null {
  const code = pre?.children.find((c): c is Element => c.type === "element" && c.tagName === "code");
  const cls = code?.properties.className;
  if (!code || !(Array.isArray(cls) && cls.map(String).includes("language-python"))) return null;
  const src = text(code);
  return canRun(src) ? src : null;
}

/** `run` gives every Python block that can run in the page its own Run button (modules with `scratchpad: python`). */
export default function Markdown({ children, run = false }: { children: string; run?: boolean }) {
  return (
    // The light chip is for inline code only: inside a dark <pre> it would hide the text.
    <div className="prose prose-slate max-w-none prose-pre:bg-slate-900 prose-pre:text-slate-100 prose-code:before:content-none prose-code:after:content-none [&_:not(pre)>code]:rounded [&_:not(pre)>code]:bg-slate-100 [&_:not(pre)>code]:px-1 [&_:not(pre)>code]:wrap-anywhere prose-pre:text-sm prose-pre:leading-relaxed">
      <ReactMarkdown remarkPlugins={[remarkGfm]} rehypePlugins={[rehypeCodeColours]}
        components={{ a: ({ href, children }) => <a href={href} target="_blank" rel="noopener noreferrer">{children}</a>,
          // A wide table scrolls by itself, and not the whole page on a phone.
          table: ({ children }) => <div tabIndex={0} className="overflow-x-auto"><table>{children}</table></div>,
          pre: ({ node, children }) => {
            const src = run ? pythonOf(node) : null;
            return src === null ? <pre>{children}</pre> : <RunnableCode code={src}><pre>{children}</pre></RunnableCode>;
          } }}>
        {children}
      </ReactMarkdown>
    </div>
  );
}
