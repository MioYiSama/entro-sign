export function errorStatus(err: unknown): number | undefined {
  if (typeof err === "object" && err !== null && "status" in err) {
    const { status } = err as { status: unknown };
    if (typeof status === "number") return status;
  }
  return undefined;
}

export function errorMessage(err: unknown): string {
  if (typeof err === "object" && err !== null && "info" in err) {
    const { info } = err as { info: unknown };
    if (typeof info === "object" && info !== null && "detail" in info) {
      const { detail } = info as { detail: unknown };
      if (typeof detail === "string") return detail;
    }
  }
  if (errorStatus(err) === 422) return "填写有误";
  return "网络异常，请重试";
}
