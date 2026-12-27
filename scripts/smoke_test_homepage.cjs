#!/usr/bin/env node
'use strict';
const assert = require('node:assert/strict');
const { chromium } = require('playwright');
const origin = process.env.SMOKE_ORIGIN || 'http://127.0.0.1:8765';
const baseUrl = origin + '/awesome-afghanistan-datasets';
const timeout = 25000;

async function waitForResource(page, filename) {
  await page.waitForFunction(
    name => performance.getEntriesByType('resource').some(entry => entry.name.includes(name)),
    filename,
    { timeout }
  );
}
async function resourceNames(page) {
  return page.evaluate(() => performance.getEntriesByType('resource').map(entry => entry.name));
}
function assertNotRequested(resources, names, pageName) {
  for (const name of names) {
    assert(!resources.some(url => url.includes(name)),
      pageName + ' unexpectedly requested unrelated resource: ' + name);
  }
}

async function main() {
  const browser = await chromium.launch({ headless: true, args: ['--no-sandbox'] });
  const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
  const runtimeErrors = [];
  const localHttpFailures = [];
  page.on('pageerror', error => runtimeErrors.push(error.stack || error.message));
  page.on('response', response => {
    try {
      const url = new URL(response.url());
      if (url.origin === origin && response.status() >= 400 && !url.pathname.endsWith('/favicon.ico')) {
        localHttpFailures.push(response.status() + ' ' + url.pathname);
      }
    } catch {}
  });
  page.on('requestfailed', request => {
    try {
      const url = new URL(request.url());
      if (url.origin === origin) localHttpFailures.push('FAILED ' + url.pathname);
    } catch {}
  });

  const otherChunks = ['dashboard_data.json','macro_data.json','climate_data.json','map_data.json','culture_data.json','catalogue_data.json'];
  try {
    await page.goto(baseUrl + '/', { waitUntil: 'domcontentloaded', timeout });
    await page.waitForFunction(() => document.querySelectorAll('#kpi-grid .homepage-kpi-card').length === 8, null, { timeout });
    await waitForResource(page, 'dashboard_data.json');
    let resources = await resourceNames(page);
    assertNotRequested(resources, ['macro_data.json','climate_data.json','map_data.json','culture_data.json','catalogue_data.json','leaflet.js','sql-wasm.js'], 'overview');
    assert.equal(await page.locator('#tab-overview').count(), 1);
    assert.equal(await page.locator('#tab-macro').count(), 0, 'Overview must not embed economy DOM.');
    await page.locator('#lang-toggle').click();
    await page.waitForURL('**/en/');
    await page.waitForFunction(() => document.documentElement.lang === 'en', null, { timeout: 5000 });

    await page.locator('#sidebar-nav a[href="en/economy/"]').click();
    await page.waitForURL('**/economy/');
    await waitForResource(page, 'macro_data.json');
    resources = await resourceNames(page);
    assertNotRequested(resources, ['dashboard_data.json','climate_data.json','map_data.json','culture_data.json','catalogue_data.json','leaflet.js','sql-wasm.js'], 'economy');
    assert.equal(await page.locator('body').getAttribute('data-page'), 'macro');
    assert.equal(await page.locator('html').getAttribute('lang'), 'en', 'Language preference must persist.');
    try {
      await page.waitForFunction(
        () => window.Chart && window.Chart.getChart(document.getElementById('chart-wpp')),
        null,
        { timeout }
      );
    } catch (error) {
      const state = await page.evaluate(() => ({
        page: document.body.dataset.page,
        language: document.documentElement.lang,
        chartLibraryLoaded: Boolean(window.Chart),
        chartLookupAvailable: Boolean(window.Chart && window.Chart.getChart),
        wppCanvasPresent: Boolean(document.getElementById('chart-wpp')),
        wppCanvasSize: (() => {
          const canvas = document.getElementById('chart-wpp');
          return canvas ? { width: canvas.width, height: canvas.height } : null;
        })(),
        loadError: document.querySelector('[data-tab-load-error]')?.textContent || null,
        loadedScripts: Array.from(document.scripts).map(script => script.src).filter(Boolean)
      }));
      throw new Error(
        'Economy WPP chart did not initialize. ' + error.message +
        '\\nBrowser state: ' + JSON.stringify(state) +
        '\\nRuntime errors: ' + JSON.stringify(runtimeErrors) +
        '\\nLocal HTTP failures: ' + JSON.stringify(localHttpFailures)
      );
    }

    await page.locator('#sidebar-nav a[href="en/climate/"]').click();
    await page.waitForURL('**/climate/');
    await waitForResource(page, 'climate_data.json');
    resources = await resourceNames(page);
    assertNotRequested(resources, ['dashboard_data.json','macro_data.json','map_data.json','culture_data.json','catalogue_data.json','leaflet.js','sql-wasm.js'], 'climate');
    await page.waitForFunction(() => window.Chart && window.Chart.getChart(document.getElementById('chart-climate')), null, { timeout });

    await page.locator('#sidebar-nav a[href="en/culture/"]').click();
    await page.waitForURL('**/culture/');
    await waitForResource(page, 'culture_data.json');
    resources = await resourceNames(page);
    assertNotRequested(resources, ['dashboard_data.json','macro_data.json','climate_data.json','map_data.json','catalogue_data.json','leaflet.js','sql-wasm.js'], 'culture');
    await page.waitForFunction(() =>
      document.querySelectorAll('#culture-rich-view .figure-card').length === 10 &&
      document.querySelector('#culture-rich-view [data-figure-category="poets"]')?.getAttribute('aria-selected') === 'true',
      null, { timeout });
    assert.equal(await page.locator('#culture-rich-view [data-figure-category]').count(), 5,
      'Culture must expose five separate people categories.');
    const categoryChecks = [
      ['scholars', 3],
      ['athletes', 14],
      ['artists', 3],
      ['historians', 4],
      ['poets', 10]
    ];
    for (const [category, expectedCount] of categoryChecks) {
      await page.locator('#culture-rich-view [data-figure-category="' + category + '"]').click();
      await page.waitForFunction(({ category, expectedCount }) =>
        document.querySelector('#culture-rich-view [data-figure-category="' + category + '"]')?.getAttribute('aria-selected') === 'true' &&
        document.querySelectorAll('#culture-rich-view .figure-card').length === expectedCount,
        { category, expectedCount }, { timeout });
    }

    await page.locator('#sidebar-nav a[href="en/catalogue/"]').click();
    await page.waitForURL('**/catalogue/');
    await waitForResource(page, 'catalogue_data.json');
    resources = await resourceNames(page);
    assertNotRequested(resources, ['dashboard_data.json','macro_data.json','climate_data.json','map_data.json','culture_data.json','leaflet.js','sql-wasm.js'], 'catalogue');
    await page.waitForFunction(() => document.querySelectorAll('#cat-table tbody tr').length > 0, null, { timeout });

    await page.locator('#sidebar-nav a[href="en/geography/"]').click();
    await page.waitForURL('**/geography/');
    await waitForResource(page, 'dashboard_data.json');
    await waitForResource(page, 'map_data.json');
    resources = await resourceNames(page);
    assertNotRequested(resources, ['macro_data.json','climate_data.json','culture_data.json','catalogue_data.json','sql-wasm.js'], 'geography');
    await page.waitForFunction(() => document.getElementById('map')?.classList.contains('leaflet-container'), null, { timeout });
    await page.waitForSelector('#map .leaflet-control-zoom', { timeout });
    await page.waitForFunction(
      () => document.querySelectorAll('#map .leaflet-overlay-pane svg path').length >= 34,
      null,
      { timeout }
    );
    const mapState = await page.evaluate(() => ({
      height: document.getElementById('map').getBoundingClientRect().height,
      polygons: document.querySelectorAll('#map .leaflet-overlay-pane svg path').length,
      basemap: document.getElementById('map-basemap').value
    }));
    assert(mapState.height >= 400, 'Map container must have a visible height.');
    assert(mapState.polygons >= 34, 'All 34 province polygons must be rendered.');
    assert.equal(mapState.basemap, 'vector', 'Map must start in offline vector mode.');
    resources = await resourceNames(page);
    assertNotRequested(resources, ['basemaps.cartocdn.com','tile.openstreetmap.org','server.arcgisonline.com'], 'offline-first geography');

    // Prove the SVG fallback still displays and lets the user inspect a province when Leaflet is blocked.
    const fallbackPage = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
    await fallbackPage.route('**/assets/vendor/leaflet/leaflet.js', route => route.abort());
    await fallbackPage.goto(baseUrl + '/geography/', { waitUntil: 'domcontentloaded', timeout });
    await fallbackPage.waitForFunction(
      () => document.querySelectorAll('#map .afg-static-province-map path[data-province-name]').length >= 34,
      null,
      { timeout }
    );
    const fallbackMap = await fallbackPage.evaluate(() => ({
      height: document.getElementById('map').getBoundingClientRect().height,
      paths: document.querySelectorAll('#map .afg-static-province-map path[data-province-name]').length
    }));
    assert(fallbackMap.height >= 400, 'Offline fallback map must have a visible height.');
    assert(fallbackMap.paths >= 34, 'Offline fallback must draw all 34 provinces.');
    const firstProvince = await fallbackPage.locator('#map .afg-static-province-map path[data-province-name]').first().getAttribute('data-province-name');
    await fallbackPage.locator('#map .afg-static-province-map path[data-province-name]').first().click();
    assert.equal(await fallbackPage.locator('#pd-en').textContent(), firstProvince, 'Offline fallback province clicks must update the profile.');
    await fallbackPage.close();

    await page.locator('#sidebar-nav a[href="en/sql/"]').click();
    await page.waitForURL('**/sql/');
    resources = await resourceNames(page);
    assertNotRequested(resources, otherChunks.concat(['sql-wasm.js','afghanistan_datasets.sqlite']), 'SQL initial view');
    assert.equal(await page.locator('#btn-load-db').count(), 1);

    await page.locator('#sidebar-nav a[href="en/developers/"]').click();
    await page.waitForURL('**/developers/');
    await waitForResource(page, 'api/v1/index.json');
    resources = await resourceNames(page);
    assertNotRequested(resources, otherChunks.concat(['leaflet.js','sql-wasm.js']), 'developers');
    await page.waitForSelector('#api-endpoints-list > *', { timeout });

    await page.locator('#sidebar-nav a[href="en/"]').click();
    await page.waitForURL(baseUrl + '/en/');
    await page.locator('#lang-toggle').click();
    await page.waitForURL(baseUrl + '/');
    await page.waitForFunction(() => document.documentElement.lang === 'fa-AF', null, { timeout: 5000 });
    assert.equal(await page.locator('#kpi-grid .homepage-kpi-card').count(), 8);
    assert.deepEqual(runtimeErrors, [], 'Browser runtime exceptions were raised.');
    assert.deepEqual(localHttpFailures, [], 'Local assets or data returned errors.');
    console.log(JSON.stringify({
      result: 'PASS',
      checks: [
        'isolated overview and compact summary',
        'economy page loads macro data only',
        'climate page loads climate data only',
        'culture page loads culture data only',
        'culture biography gallery separates five categories and renders the expected selected profiles',
        'catalogue page loads catalogue data only',
        'geography page renders all 34 province polygons in offline-first vector mode',
        'Leaflet-blocked fallback renders all 34 provinces and keeps province selection interactive',
        'SQL database and WebAssembly runtime remain opt-in',
        'developer page loads only the API manifest',
        'Dari/English preference persists across distinct URLs and both language-switch directions',
        'direct routes and shared navigation'
      ],
      runtimeErrors: runtimeErrors.length,
      localHttpFailures: localHttpFailures.length
    }, null, 2));
  } finally {
    await browser.close();
  }
}
main().catch(error => {
  console.error(error && error.stack ? error.stack : error);
  process.exitCode = 1;
});
