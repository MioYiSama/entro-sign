export const lessonStatusLabel: Record<string, string> = {
  present: "出勤",
  late: "迟到",
  leave: "请假",
  absent: "缺勤",
  pending: "待定",
};

export const checkpointStatusLabel: Record<string, string> = {
  success: "通过",
  late: "迟到",
  pending: "待定",
  failed: "未通过",
};

export const checkpointKindLabel: Record<string, string> = {
  checkin: "签到",
  recheck: "续签",
  checkout: "签退",
};

export const requestKindLabel: Record<string, string> = {
  face: "人脸",
  location: "定位",
  late: "迟到",
  leave: "请假",
};

export const requestStatusLabel: Record<string, string> = {
  pending: "待审核",
  approved: "已通过",
  rejected: "已驳回",
};

/** Status → colour token; checkpoint and lesson statuses share one palette. */
export const statusColor: Record<string, string> = {
  present: "var(--present)",
  success: "var(--present)",
  late: "var(--late)",
  leave: "var(--leave)",
  absent: "var(--absent)",
  failed: "var(--absent)",
  pending: "var(--pending)",
};

const weekdayFmt = new Intl.DateTimeFormat("zh-CN", { weekday: "short" });
const timeFmt = new Intl.DateTimeFormat("zh-CN", { hour: "2-digit", minute: "2-digit" });

/** "11月15日 周日". Bare `YYYY-MM-DD` dates (leave requests) are read as local dates. */
export function formatDate(iso: string): string {
  const d = /^\d{4}-\d{2}-\d{2}$/.test(iso) ? new Date(`${iso}T00:00`) : new Date(iso);
  return `${d.getMonth() + 1}月${d.getDate()}日 ${weekdayFmt.format(d)}`;
}

export function formatTime(iso: string): string {
  return timeFmt.format(new Date(iso));
}

export function formatDateTime(iso: string): string {
  return `${formatDate(iso)} ${formatTime(iso)}`;
}

/** mm:ss until `iso`, never negative. */
export function countdown(iso: string, now: number): string {
  const s = Math.max(0, Math.ceil((new Date(iso).getTime() - now) / 1000));
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
}

export function todayLocal(): string {
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
}
