import { describe, expect, it } from "vitest";
import { resolveInitialPanelRoute } from "@faserf/ha-ui";
import { buildChefkochSummary } from "./views/custom-view";

describe("ha-chefkoch", () => {
  it("resolves initial panel route", () => {
    expect(resolveInitialPanelRoute({ startTab: "overview" }, "")).toEqual({
      tab: "overview",
      sysTab: "config",
    });
  });

  it("summarizes chefkoch recipe sensors", () => {
    const summary = buildChefkochSummary(
      {
        states: {
          "sensor.chefkoch_recipe_of_the_day": {
            entity_id: "sensor.chefkoch_recipe_of_the_day",
            state: "Pasta Primavera",
            last_updated: "2026-12-24T12:00:00Z",
          },
          "sensor.chefkoch_quick_dinner": {
            entity_id: "sensor.chefkoch_quick_dinner",
            state: "unavailable",
          },
        },
      } as never,
      { loading: false, error: "", entities: [], devices: {}, query: "", platformFilter: "all", expandedEntityIds: {} },
    );
    expect(summary.entities).toHaveLength(2);
    expect(summary.readyCount).toBe(1);
  });
});
