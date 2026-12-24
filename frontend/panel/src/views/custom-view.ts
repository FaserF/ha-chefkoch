import { html, type TemplateResult } from "lit";
import {
  type AutoOverviewState,
  fmtNumber,
  fmtRelative,
  fmtValue,
  type HaRepoMeta,
  type OverviewHassApi,
  renderAsyncView,
  renderStandardPanel,
  type StandardPanelDiagnosticItem,
  type StandardPanelHealthItem,
  type StandardPanelKpi,
  type StandardPanelOptions,
} from "@faserf/ha-ui";

export type StdSection = NonNullable<StandardPanelOptions["activeSection"]>;

export interface StandardViewCallbacks {
  activeSection: StdSection;
  onSectionChange: (section: StdSection) => void;
  onRefresh: () => void;
}

interface HassEntityState {
  entity_id: string;
  state: string;
  last_updated?: string;
  attributes?: Record<string, unknown>;
}

const SERVICE_COUNT = 8;

function getDomainEntities(hass: OverviewHassApi | undefined): HassEntityState[] {
  const states = (hass as { states?: Record<string, HassEntityState> } | undefined)?.states ?? {};
  return Object.values(states).filter((s) => s.entity_id.toLowerCase().includes("chefkoch"));
}

function mapHealthStatus(state: string): StandardPanelHealthItem["status"] {
  const v = state.toLowerCase();
  if (v === "unavailable" || v === "error") return "err";
  if (v === "unknown") return "unknown";
  return "ok";
}

export function buildChefkochSummary(hass: OverviewHassApi | undefined, overview: AutoOverviewState) {
  const entities = getDomainEntities(hass);
  const readyCount = entities.filter((e) => !["unavailable", "unknown", "error"].includes(e.state.toLowerCase())).length;
  const sortedUpdates = entities
    .map((e) => e.last_updated)
    .filter((t): t is string => Boolean(t))
    .sort();
  const latestUpdate = sortedUpdates[sortedUpdates.length - 1];
  return {
    entities,
    deviceCount: Object.keys(overview.devices ?? {}).length,
    readyCount,
    latestUpdate,
  };
}

export function renderCustomView(
  meta: HaRepoMeta,
  hass?: OverviewHassApi,
  overview?: AutoOverviewState,
  callbacks?: StandardViewCallbacks,
): TemplateResult {
  const state: AutoOverviewState = overview ?? { loading: false, error: "", entities: [], devices: {}, query: "", platformFilter: "all", expandedEntityIds: {} };
  const activeSection: StdSection = callbacks?.activeSection ?? "status";
  const summary = buildChefkochSummary(hass, state);

  return html`
    <div class="ha-tab-enter std-view-wrap">
      ${renderAsyncView(
        {
          loading: state.loading,
          error: state.error || undefined,
          data: { summary },
          isEmpty: () => false,
          errorHeading: "Unable to load Chefkoch data",
          retryLabel: "Retry",
        },
        {
          skeletonCount: 4,
          onRetry: () => callbacks?.onRefresh(),
          renderData: ({ summary: s }: { summary: typeof summary }) => {
            const kpis: StandardPanelKpi[] = [
              {
                id: "sensors",
                label: "Recipe Sensors",
                value: fmtNumber(s.entities.length),
                sub: `${fmtNumber(s.readyCount)} healthy`,
              },
              {
                id: "services",
                label: "Available Services",
                value: fmtNumber(SERVICE_COUNT),
                sub: "Meal plan, search & shopping",
                tone: "accent",
              },
              {
                id: "devices",
                label: "Configured Devices",
                value: fmtNumber(s.deviceCount),
                sub: "Multi-provider recipe engine",
              },
              {
                id: "updated",
                label: "Last Update",
                value: s.latestUpdate ? fmtRelative(s.latestUpdate) : "—",
                sub: "Latest recipe refresh",
              },
            ];

            const health: StandardPanelHealthItem[] = s.entities.map((e: HassEntityState) => ({
              id: e.entity_id,
              label: String(e.attributes?.friendly_name ?? e.entity_id),
              status: mapHealthStatus(e.state),
              detail: `${e.entity_id} · ${fmtValue(e.state)}`,
              updatedAt: e.last_updated,
            }));

            const diagnostics: StandardPanelDiagnosticItem[] = [
              { label: "Domain", value: meta.domain },
              { label: "Version", value: meta.version },
              { label: "Recipe Sensors", value: s.entities.length },
              { label: "Healthy Sensors", value: s.readyCount },
              { label: "Registered Services", value: SERVICE_COUNT },
              { label: "Devices", value: s.deviceCount },
              { label: "Last Updated", value: s.latestUpdate ? fmtRelative(s.latestUpdate) : "—" },
            ];

            return renderStandardPanel({
              title: meta.name,
              subtitle: "Recipe sensors, meal planning services, filters, and provider diagnostics",
              version: meta.version,
              githubRepo: meta.githubRepo || "FaserF/ha-chefkoch",
              activeSection,
              onSectionChange: callbacks?.onSectionChange,
              onRefresh: callbacks?.onRefresh,
              kpis,
              health,
              diagnostics,
              configContent: html`
                <div class="ha-std-card">
                  <p class="std-config-copy">
                    Configure default meal types, dietary filters, recipe providers, weather specials, and custom sensors in Home Assistant options.
                  </p>
                  <div class="std-config-actions">
                    <a class="std-link-btn" href="/config/integrations/integration/chefkoch_ha">
                      Open Integration Settings
                    </a>
                  </div>
                </div>
              `,
              aboutContent: html`
                <p class="std-config-copy">
                  Brings daily recipes, smart filters, meal plan generation, and shopping list actions into Home Assistant.
                </p>
              `,
            });
          },
        },
      )}
    </div>
  `;
}
