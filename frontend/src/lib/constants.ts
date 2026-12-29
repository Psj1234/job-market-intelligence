export const API_BASE_URL = (
  process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000"
).replace(/\/+$/, "");

export const CATEGORY_OPTIONS = [
  { value: "", label: "All categories" },
  { value: "data_analytics", label: "Data & Analytics" },
  { value: "software_engineering", label: "Software Engineering" },
  { value: "marketing", label: "Marketing" },
  { value: "sales", label: "Sales" },
  { value: "finance", label: "Finance" },
  { value: "hr", label: "Human Resources" },
  { value: "design", label: "Design" },
  { value: "operations", label: "Operations" },
] as const;

export const JOB_TYPE_OPTIONS = [
  { value: "", label: "All job types" },
  { value: "Full", label: "Full-time" },
  { value: "Part", label: "Part-time" },
  { value: "Intern", label: "Internship" },
  { value: "Contract", label: "Contractor" },
] as const;

export const COLD_START_DELAY_MS = 2500;
