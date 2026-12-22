import type { ReactNode } from "react";
import type { Status } from "../types";

export const Card = ({ children, className = "" }: { children: ReactNode; className?: string }) =>
  <div className={`rounded-xl border border-slate-200 bg-white p-5 shadow-sm ${className}`}>{children}</div>;

const badge: Record<Status, string> = {
  locked: "bg-slate-100 text-slate-500", available: "bg-sky-100 text-sky-700", in_progress: "bg-amber-100 text-amber-800",
  passed: "bg-emerald-100 text-emerald-800", coming_soon: "bg-violet-100 text-violet-700",
};
const label: Record<Status, string> = { locked: "Locked", available: "Ready", in_progress: "In progress", passed: "Passed", coming_soon: "Content coming" };
export const StatusBadge = ({ s }: { s: Status }) => <span className={`rounded-full px-2 py-0.5 text-xs font-medium ${badge[s]}`}>{label[s]}</span>;

export const Button = ({ children, onClick, disabled, variant = "primary", type = "button" }:
  { children: ReactNode; onClick?: () => void; disabled?: boolean; variant?: "primary" | "ghost"; type?: "button" | "submit" }) =>
  <button type={type} onClick={onClick} disabled={disabled}
    className={`rounded-lg px-3 py-1.5 text-sm font-medium transition disabled:cursor-not-allowed disabled:opacity-50 ${variant === "primary" ? "bg-slate-900 text-white hover:bg-slate-700" : "border border-slate-300 bg-white text-slate-700 hover:bg-slate-50"}`}>
    {children}
  </button>;

export const ErrorBox = ({ message }: { message: string }) =>
  <div role="alert" className="rounded-lg border border-rose-200 bg-rose-50 p-3 text-sm text-rose-800">{message}</div>;

export const Progress = ({ value, max }: { value: number; max: number }) => (
  <div className="h-2 w-full rounded-full bg-slate-100" role="progressbar" aria-valuenow={value} aria-valuemax={max}>
    <div className="h-2 rounded-full bg-emerald-500" style={{ width: `${max ? Math.min(100, (100 * value) / max) : 0}%` }} />
  </div>
);
