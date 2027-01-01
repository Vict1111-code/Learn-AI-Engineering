import type { ShellSpec } from "./shell/checks.ts";

export type Status = "locked" | "available" | "in_progress" | "passed" | "coming_soon";

export interface CurriculumModule {
  id: string; title: string; hours: number; kind: string; status: Status; has_content: boolean;
  exercises_total: number; exercises_passed: number; best_score: number | null;
}
export interface Phase { id: string; number: number; title: string; goal: string; hours: number; modules: CurriculumModule[] }
export interface Course { id: string; title: string; summary: string }
export interface PlanItem { kind: "concept" | "exercise" | "project"; id: string; done: boolean; title?: string }
export interface PlanDay { day: number; title: string; focus: string; items: PlanItem[]; done: boolean }
export interface Certification { title: string; provider: string; url: string; level?: string; fits_after?: string; why: string; checked: string }
export interface Curriculum { course_id: string; pass_mark: number; phases: Phase[]; certifications: Certification[] }

export interface Dashboard {
  today: string; streak_days: number; xp: number; units_passed: number; units_total: number;
  hours_passed: number; hours_total: number; minutes_total: number; minutes_today: number;
  last_7_days: { day: string; minutes: number }[];
  next_unit: { id: string; title: string; status: Status } | null;
  next_day: (PlanDay & { module_id: string; days_total: number; days_done: number }) | null;
}

export interface Concept { id: string; title: string; minutes: number | null; markdown: string }
export interface Exercise {
  id: string; title: string; readme_markdown: string; starter_code: string; test_code: string; kind: "python" | "shell"; shell: ShellSpec | null; runtime: "browser" | "local";
  passed: boolean; failed_attempts: number; solution_unlocked: boolean;
}
export interface Video { title: string; channel?: string; youtube_id?: string; url?: string; duration?: string; why?: string; use_with?: string[] }
export interface Resource { title: string; url: string; type?: string; why?: string; use_with?: string[] }
export interface Criterion { id: string; points: number; description: string }
export interface ModuleDetail {
  id: string; kind: "module" | "project"; title: string; hours: number; summary: string; objectives: string[]; prerequisites: string[]; course_id: string; plan: PlanDay[]; scratchpad: "python" | null;
  videos: Video[]; resources: Resource[]; github_examples: Resource[]; related_practice: Resource[];
  concepts: Concept[]; concepts_read: string[]; examples_markdown: string; exercises: Exercise[];
  project: { title?: string; hours_budget?: number; brief_markdown: string; rubric: { pass_mark: number; criteria: Criterion[]; red_flags?: string[] }; files: { name: string; content: string }[] } | null;
  best_score: number | null; passed: boolean; pass_mark: number;
}
export interface AuditCriterion { id: string; points: number; max: number; evidence: string; feedback: string }
export interface AuditReport {
  score: number; passed: boolean; pass_mark: number; summary: string; expected: string[]; covered: string[];
  missing: string[]; red_flags: string[]; next_steps: string[]; criteria: AuditCriterion[]; attempt_number?: number;
  repo?: { url: string; branch?: string; files_read?: number; truncated?: boolean };
}
export interface Submission { id: number; repo_url: string; score: number; passed: boolean; created_at: string; report: AuditReport }
export interface AppConfig { pass_mark: number; audit_configured: boolean; github_sync_configured: boolean; solutions_repo: string | null; auth_required: boolean; github: GitHubConfig }
export interface GitHubConfig { available: boolean; repo: string | null; auto_save: boolean }
