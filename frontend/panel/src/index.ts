import { customElement, state } from "lit/decorators.js";
import repoMeta from "virtual:ha-repo-meta";
import { HaPanelBase, type HaRepoMeta, haStandardPanelStyles } from "@faserf/ha-ui";
import { stdPanelExtrasStyles } from "./styles/panel-styles";
import { renderCustomView, type StdSection } from "./views/custom-view";
import { renderHomeView } from "./views/home-view";

@customElement("chefkoch-ha-panel")
export class HaIntegrationPanel extends HaPanelBase {
  static styles = [...HaPanelBase.baseStyles, haStandardPanelStyles, stdPanelExtrasStyles];

  @state() private _stdSection: StdSection = "status";

  protected get repoMeta(): HaRepoMeta {
    return repoMeta;
  }

  protected renderHomeSection() {
    return renderHomeView(this.hass, repoMeta, this._overview, this.getOverviewCallbacks());
  }

  protected renderCustomSection() {
    return renderCustomView(repoMeta, this.hass, this._overview, {
      activeSection: this._stdSection,
      onSectionChange: (sec) => {
        this._stdSection = sec;
      },
      onRefresh: () => {
        void this._loadOverview();
      },
    });
  }
}
