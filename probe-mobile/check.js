// Temporary probe: how each Uncs site reads on iPhone and iPad (WebKit = Safari's engine).
const { webkit, devices } = require('playwright');
const fs = require('fs');

const SITES = {
  uncsgroup: 'https://www.uncsgroup.com',
  outdoor: 'https://www.outdoorunc.com',
  fun: 'https://www.fununc.com',
  sports: 'https://www.sportsunc.com',
  news: 'https://www.newsunc.com',
  game: 'https://www.gameunc.com',
  finance: 'https://www.financeunc.com',
  drip: 'https://www.dripunc.com',
  fashion: 'https://www.fashionaunt.com',
  casa: 'https://www.casaaunt.com',
};
const DEVICES = {
  iphone: devices['iPhone 15'] || devices['iPhone 14'],
  ipad: devices['iPad Pro 11'] || devices['iPad (gen 7)'],
};

async function pickPages(base) {
  const pages = { home: base + '/' };
  try {
    const r = await fetch(base + '/sitemap.xml');
    const t = await r.text();
    const locs = [...t.matchAll(/<loc>([^<]+)<\/loc>/g)].map(m => m[1]);
    const story = locs.find(u => /\/(20\d\d|story|stories|news|[a-z-]+\/[a-z0-9-]{25,})/.test(u.replace(base, '')) && !/\/es\//.test(u) && u.replace(base,'').split('/').filter(Boolean).length >= 2);
    if (story) pages.story = story;
    const deals = locs.find(u => /deals?\/?$|classifieds\/?$/.test(u) && !/\/es\//.test(u));
    if (deals) pages.deals = deals;
  } catch (e) {}
  return pages;
}

const MEASURE = () => {
  const vw = window.innerWidth;
  const de = document.documentElement;
  const meta = document.querySelector('meta[name=viewport]');
  const wide = [];
  for (const el of document.querySelectorAll('body *')) {
    const r = el.getBoundingClientRect();
    if (r.width > 0 && r.right > vw + 2 && getComputedStyle(el).position !== 'fixed') {
      let p = el.parentElement, clipped = false;
      while (p && p !== document.body) { const o = getComputedStyle(p).overflowX; if (o === 'auto' || o === 'scroll' || o === 'hidden') { clipped = true; break; } p = p.parentElement; }
      if (!clipped) wide.push((el.tagName + (el.className && typeof el.className === 'string' ? '.' + el.className.split(' ')[0] : '')).slice(0, 40));
    }
  }
  const sizes = [];
  for (const el of document.querySelectorAll('p, li, article *')) {
    if (!el.childNodes.length || ![...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim().length > 20)) continue;
    const r = el.getBoundingClientRect(); if (!r.width) continue;
    sizes.push(parseFloat(getComputedStyle(el).fontSize));
  }
  sizes.sort((a, b) => a - b);
  let small = 0, taps = 0;
  for (const a of document.querySelectorAll('a, button, input, select')) {
    const r = a.getBoundingClientRect();
    if (!r.width || !r.height || r.bottom < 0) continue;
    taps++;
    if (r.height < 24 && r.width < 24) small++;
  }
  const imgs = [...document.images].filter(i => i.getBoundingClientRect().width > vw + 2).length;
  return {
    viewport: meta ? meta.content : 'MISSING',
    scrollW: de.scrollWidth, vw,
    sideScroll: de.scrollWidth > vw + 2,
    wideEls: [...new Set(wide)].slice(0, 6), wideCount: wide.length,
    bodyFontMedian: sizes.length ? sizes[Math.floor(sizes.length / 2)] : null,
    bodyFontMin: sizes.length ? sizes[0] : null,
    tinyTapTargets: small, tapTargets: taps,
    oversizeImgs: imgs,
  };
};

(async () => {
  fs.mkdirSync('shots', { recursive: true });
  const browser = await webkit.launch();
  const out = {};
  for (const [site, base] of Object.entries(SITES)) {
    const pages = await pickPages(base);
    out[site] = {};
    for (const [dname, dev] of Object.entries(DEVICES)) {
      const ctx = await browser.newContext({ ...dev });
      const page = await ctx.newPage();
      for (const [pname, url] of Object.entries(pages)) {
        const key = `${pname}-${dname}`;
        try {
          const resp = await page.goto(url, { waitUntil: 'load', timeout: 45000 });
          await page.waitForTimeout(2500);
          const m = await page.evaluate(MEASURE);
          m.status = resp && resp.status(); m.url = url;
          out[site][key] = m;
          await page.screenshot({ path: `shots/${site}-${key}.jpg`, type: 'jpeg', quality: 55 });
          if (dname === 'iphone' && (pname === 'home' || pname === 'story')) {
            const h = await page.evaluate(() => document.documentElement.scrollHeight);
            await page.screenshot({ path: `shots/${site}-${key}-long.jpg`, type: 'jpeg', quality: 50, fullPage: true, clip: { x: 0, y: 0, width: page.viewportSize().width, height: Math.min(h, 5200) } });
          }
        } catch (e) { out[site][key] = { url, error: String(e).slice(0, 200) }; }
      }
      await ctx.close();
    }
    console.log(site, 'done');
  }
  await browser.close();
  fs.writeFileSync('shots/results.json', JSON.stringify(out, null, 1));
})();
