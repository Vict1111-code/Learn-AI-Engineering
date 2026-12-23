import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import { api, courseKey } from "./api";
import type { Course } from "./types";

interface CourseState { courses: Course[]; course: Course | null; choose: (id: string) => void }
const Ctx = createContext<CourseState>({ courses: [], course: null, choose: () => {} });
export const useCourse = () => useContext(Ctx);

/** Remembers which course each person is on. Opening a module link switches to that module's course. */
export function CourseProvider({ children }: { children: ReactNode }) {
  const [courses, setCourses] = useState<Course[]>([]);
  const [id, setId] = useState(() => { try { return localStorage.getItem(courseKey()) ?? ""; } catch { return ""; } });
  useEffect(() => { api<Course[]>("/courses").then(setCourses).catch(() => {}); }, []);
  const choose = useCallback((next: string) => { setId(next); try { localStorage.setItem(courseKey(), next); } catch { /* storage unavailable */ } }, []);
  const value = useMemo(() => ({ courses, course: courses.find((c) => c.id === id) ?? courses[0] ?? null, choose }), [courses, id, choose]);
  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}
