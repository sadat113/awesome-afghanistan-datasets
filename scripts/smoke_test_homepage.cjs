#!/usr/bin/env node
'use strict';

const assert = require('node:assert/strict');
const { chromium } = require('playwright');

const origin = process.env.SMOKE_ORIGIN || 'http://127.0.0.1:8765';
const timeout = 25000;

async function waitForResource(page, filename) {
  await page.waitForFunction(
    name => performance.getEntriesByType('resource').some(entry => entry.name.includes(name)),
    filename,
    { timeout }
  );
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

  try {
    await page.goto(origin + '/', { waitUntil: 'domcontentloaded', timeout });
    await page.waitForFunction(
      () => document.querySelectorAll('#kpi-grid .homepage-kpi-card').length === 8,
      null,
      { timeout }
    );

    const initialResources = await page.evaluate(() =>
      performance.getEntriesByType('resource').map(entry => entry.name)
    );
    assert(initialResources.some(url => url.includes('/data/dashboard_data.json')),
      'The compact first-paint dashboard data was not requested.');
    for (const name of [
      'macro_data.json',
      'climate_data.json',
      'map_data.json',
      'culture_data.json',
      'catalogue_data.json',
      'leaflet.js',
      'sql-wasm.js'
    ]) {
      assert(!initialResources.some(url => url.includes(name)),
        'A lazy resource loaded before its tab was opened: ' + name);
    }

    // Verify the bilingual toggle does not throw and restores the default Dari UI.
    await page.locator('#lang-toggle').click();
    await page.waitForFunction(() => document.documentElement.lang === 'en', null, { timeout: 5000 });
    await page.locator('#lang-toggle').click();
    await page.waitForFunction(() => document.documentElement.lang === 'fa', null, { timeout: 5000 });

    // Overview charts should appear only when their canvas is brought into view.
    await page.locator('#chart-domains').scrollIntoViewIfNeeded();
    await page.waitForFunction(
      () => window.Chart && window.Chart.getChart(document.getElementById('chart-domains')),
      null,
      { timeout }
    );

    // Each heavy section must fetch its own payload and initialize its interactive UI.
    await page.locator('#sidebar-nav [data-tab="macro"]').click();
    await waitForResource(page, 'macro_data.json');
    await page.waitForFunction(
      () => window.Chart && window.Chart.getChart(document.getElementById('chart-wpp')),
      null,
      { timeout }
    );

    await page.locator('#sidebar-nav [data-tab="climate"]').click();
    await waitForResource(page, 'climate_data.json');
    await page.waitForFunction(
      () => window.Chart && window.Chart.getChart(document.getElementById('chart-climate')),
      null,
      { timeout }
    );

    await page.locator('#sidebar-nav [data-tab="culture"]').click();
    await waitForResource(page, 'culture_data.json');
    await page.waitForFunction(
      () => document.querySelector('#culture-rich-view')?.children.length > 0,
      null,
      { timeout }
    );

    await page.locator('#sidebar-nav [data-tab="catalogue"]').click();
    await waitForResource(page, 'catalogue_data.json');
    await page.waitForFunction(
      () => document.querySelectorAll('#cat-table tbody tr').length > 0,
      null,
      { timeout }
    );

    await page.locator('#sidebar-nav [data-tab="geo"]').click();
    await waitForResource(page, 'map_data.json');
    await page.waitForFunction(
      () => document.getElementById('map')?.classList.contains('leaflet-container'),
      null,
      { timeout }
    );
    await page.waitForSelector('#map .leaflet-control-zoom', { timeout });

    await page.locator('#sidebar-nav [data-tab="dev"]').click();
    await page.waitForSelector('#api-endpoints-list > *', { timeout });

    assert.deepEqual(runtimeErrors, [], 'Browser runtime exceptions were raised.');
    assert.deepEqual(localHttpFailures, [], 'Local page assets or data returned errors.');

    console.log(JSON.stringify({
      result: 'PASS',
      checks: [
        'first-paint dashboard payload',
        'no eager loading of heavy feature data or libraries',
        'Dari/English language toggle',
        'overview charts',
        'macro data and charts',
        'climate data and charts',
        'culture data and view',
        'catalogue data and pagination',
        'map data and Leaflet initialization',
        'developer API manifest'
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
