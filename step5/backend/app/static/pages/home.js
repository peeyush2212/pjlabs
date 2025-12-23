import { mountHtml } from "./shared.js";

export function renderHome(viewEl) {
  mountHtml(
    viewEl,
    `
      <section class="grid">
        <div class="card">
          <div class="card__header">
            <h2>Overview</h2>
            <p class="card__hint">Quick entry points</p>
          </div>

          <div class="home-cards">
            <a class="home-card" href="/pricer" data-link>
              <div class="home-card__title">Instrument pricer</div>
              <div class="home-card__text">Pick an instrument + method, then run inputs → outputs.</div>
            </a>

            <a class="home-card" href="/portfolio" data-link>
              <div class="home-card__title">Portfolio workbench</div>
              <div class="home-card__text">Multi-leg builder, payoff profile, scenario grid, saved portfolios.</div>
            </a>

            <a class="home-card" href="/scenario" data-link>
              <div class="home-card__title">Scenario reprice</div>
              <div class="home-card__text">Apply shocks and compare base vs shocked outputs.</div>
            </a>

            <a class="home-card" href="/batch" data-link>
              <div class="home-card__title">CSV batch</div>
              <div class="home-card__text">Upload a CSV and download results.</div>
            </a>

            <a class="home-card" href="/runs" data-link>
              <div class="home-card__title">Run history</div>
              <div class="home-card__text">Browse saved runs and download CSV outputs.</div>
            </a>
          </div>

          <div class="muted" style="margin-top: 14px; font-size: 12.5px;">
            Everything here is input-driven. Each run returns a Run ID.
          </div>
        </div>

        <div class="card">
          <div class="card__header">
            <h2>Project layout</h2>
            <p class="card__hint">Built to scale</p>
          </div>

          <div class="table">
            <div class="trow">
              <div class="tcell label">API base</div>
              <div class="tcell mono">/api/v1</div>
            </div>
            <div class="trow">
              <div class="tcell label">Pages</div>
              <div class="tcell mono">/ · /pricer · /portfolio · /scenario · /batch · /runs</div>
            </div>
            <div class="trow">
              <div class="tcell label">Services</div>
              <div class="tcell mono">app/services/*</div>
            </div>
            <div class="trow">
              <div class="tcell label">UI modules</div>
              <div class="tcell mono">app/static/pages/*</div>
            </div>
          </div>

          <div class="muted" style="margin-top: 14px; font-size: 12.5px;">
            Next features plug in as: (1) schema, (2) endpoint, (3) service, (4) UI page.
          </div>
        </div>
      </section>
    `
  );
}
