import { cookies } from "next/headers";

import type { Lang } from "./i18n";

export async function getLang(): Promise<Lang> {
  const value = (await cookies()).get("lang")?.value;
  return value === "zh" ? "zh" : "en";
}

