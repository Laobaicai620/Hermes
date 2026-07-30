import { describe, expect, it } from "vitest";

import { BUILTIN_THEMES, defaultTheme, hadesTheme } from "./presets";

describe("built-in dashboard theme presets", () => {
  it("resolves Hades as a concrete built-in dashboard theme", () => {
    const resolved = BUILTIN_THEMES.hades;

    expect(resolved).toBe(hadesTheme);
    expect(resolved).not.toBe(defaultTheme);
    expect(resolved.name).toBe("hades");
    expect(resolved.label).toBe("Hades");
    expect(resolved.palette.background.hex).toBe("#0F172A");
    expect(resolved.terminalBackground).toBe("#0B1220");
  });
});
