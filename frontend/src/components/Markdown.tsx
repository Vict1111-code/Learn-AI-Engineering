import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { rehypeCodeColours } from "../highlight";

export default function Markdown({ children }: { children: string }) {
  return (
    // The light chip is for inline code only: inside a dark <pre> it would hide the text.
    <div className="prose prose-slate max-w-none prose-pre:bg-slate-900 prose-pre:text-slate-100 prose-code:before:content-none prose-code:after:content-none [&_:not(pre)>code]:rounded [&_:not(pre)>code]:bg-slate-100 [&_:not(pre)>code]:px-1 [&_:not(pre)>code]:wrap-anywhere prose-pre:text-sm prose-pre:leading-relaxed">
      <ReactMarkdown remarkPlugins={[remarkGfm]} rehypePlugins={[rehypeCodeColours]}
        components={{ a: ({ href, children }) => <a href={href} target="_blank" rel="noopener noreferrer">{children}</a>,
          // A wide table scrolls by itself, and not the whole page on a phone.
          table: ({ children }) => <div tabIndex={0} className="overflow-x-auto"><table>{children}</table></div> }}>
        {children}
      </ReactMarkdown>
    </div>
  );
}
