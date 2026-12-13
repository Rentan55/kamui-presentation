#!/usr/bin/env node
// render.mjs — HTML/CSS の画面を Playwright で 1 フレームずつ撮り、連番 PNG にする。
//
// 仕組み:
//   CSS アニメーション・トランジションは document.getAnimations() で全部止め、
//   各フレームの時刻（秒）に合わせて currentTime を直接指定する。
//   JavaScript で動かす要素は window.renderFrame(t) を呼んで描いてもらう。
//   実時間ではなく「フレーム番号 ÷ fps」で時刻を決めるので、撮影の遅さに左右されない。
//
// 使い方:
//   node render.mjs --html <画面.html> --out <連番フォルダ> [--fps 30] [--duration 秒] [--mp4 <出力.mp4>]
//
// 環境変数（任意）:
//   PLAYWRIGHT_MODULE  playwright の読み込み先（既定: "playwright"）
//   CHROMIUM_PATH      Chromium の実行ファイル（既定: Playwright 同梱のもの）

import { mkdir, readdir, unlink } from 'node:fs/promises';
import { spawnSync } from 'node:child_process';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));

function parseArgs(argv) {
  const opts = { fps: 30, width: 1920, height: 1080 };
  for (let i = 0; i < argv.length; i++) {
    const key = argv[i];
    const next = () => {
      const v = argv[++i];
      if (v === undefined) throw new Error(`${key} の値がありません`);
      return v;
    };
    switch (key) {
      case '--html': opts.html = next(); break;
      case '--out': opts.out = next(); break;
      case '--fps': opts.fps = Number(next()); break;
      case '--duration': opts.duration = Number(next()); break;
      case '--mp4': opts.mp4 = next(); break;
      case '--still': opts.still = Number(next()); break;
      case '--codec': opts.codec = next(); break;
      case '-h':
      case '--help': opts.help = true; break;
      default: throw new Error(`不明なオプション: ${key}`);
    }
  }
  return opts;
}

const USAGE = `使い方: node render.mjs --html <画面.html> --out <連番フォルダ> [--fps 30] [--duration 秒] [--mp4 <出力.mp4>] [--codec libx264|libsvtav1]
       node render.mjs --html <画面.html> --out <フォルダ> --still <秒>   （その時刻の静止画 still_<秒>.png を1枚書き出す）`;

async function main() {
  const opts = parseArgs(process.argv.slice(2));
  if (opts.help) { console.log(USAGE); return; }
  if (!opts.html || !opts.out) { console.error(USAGE); process.exit(2); }
  if (!(opts.fps > 0 && Number.isInteger(opts.fps))) throw new Error('--fps は正の整数で指定してください');

  const htmlPath = path.resolve(opts.html);
  const outDir = path.resolve(opts.out);
  await mkdir(outDir, { recursive: true });

  // 前回の連番だけを消す（フォルダ内の他のファイルには触れない）
  for (const f of await readdir(outDir)) {
    if (/^frame_\d{6}\.png$/.test(f)) await unlink(path.join(outDir, f));
  }

  const modName = process.env.PLAYWRIGHT_MODULE || 'playwright';
  // CJS 版の playwright は default 経由でしか chromium が見えないことがあるため両方見る（統合時の改変）
  const pw = await import(modName);
  const chromium = pw.chromium ?? pw.default?.chromium;
  const executablePath = process.env.CHROMIUM_PATH || undefined;

  const browser = await chromium.launch({ executablePath, headless: true });
  let frameCount = 0;
  try {
    const context = await browser.newContext({
      viewport: { width: opts.width, height: opts.height },
      deviceScaleFactor: 1,
      reducedMotion: 'no-preference',
    });
    const page = await context.newPage();
    page.on('pageerror', (e) => console.warn('[ページのエラー]', e.message));

    await page.goto(pathToFileURL(htmlPath).href, { waitUntil: 'load' });
    await page.evaluate(() => document.fonts.ready);
    // 画面側が window.__ready = false で待機を指定できる（省略可）
    await page.waitForFunction(() => window.__ready !== false, null, { timeout: 15000 });

    // 静止画モード：指定時刻の1枚だけ書き出す（カットの静止画用）
    if (opts.still !== undefined) {
      if (!(opts.still >= 0)) throw new Error('--still は 0 以上の秒数で指定してください');
      await page.evaluate(() => { for (const a of document.getAnimations()) a.pause(); });
      await page.evaluate((t) => {
        if (typeof window.renderFrame === 'function') window.renderFrame(t);
        for (const a of document.getAnimations()) { a.pause(); a.currentTime = t * 1000; }
      }, opts.still);
      const file = path.join(outDir, `still_${opts.still.toFixed(2)}.png`);
      await page.screenshot({ path: file, type: 'png', scale: 'css', caret: 'hide', animations: 'allow' });
      console.log(`静止画を書き出しました: ${file}`);
      await context.close();
      return;
    }

    // 長さ：--duration が無ければ画面の window.__duration（秒）を使う
    let duration = opts.duration;
    if (duration === undefined) {
      duration = await page.evaluate(() => window.__duration ?? null);
    }
    if (!(duration > 0)) throw new Error('長さが分かりません。--duration か window.__duration（秒）を指定してください');

    frameCount = Math.round(duration * opts.fps);
    console.log(`撮影: ${frameCount} フレーム（${duration}秒 × ${opts.fps}fps, ${opts.width}x${opts.height}）`);

    // 実時間で進まないように、既存のアニメーションを止めておく
    await page.evaluate(() => { for (const a of document.getAnimations()) a.pause(); });

    for (let i = 0; i < frameCount; i++) {
      const t = i / opts.fps; // 秒
      await page.evaluate((t) => {
        if (typeof window.renderFrame === 'function') window.renderFrame(t);
        for (const a of document.getAnimations()) {
          a.pause();
          a.currentTime = t * 1000;
        }
      }, t);
      const name = `frame_${String(i + 1).padStart(6, '0')}.png`;
      await page.screenshot({
        path: path.join(outDir, name),
        type: 'png',
        scale: 'css',
        caret: 'hide',
        animations: 'allow',
      });
      if ((i + 1) % 30 === 0 || i + 1 === frameCount) {
        process.stdout.write(`\r  ${i + 1}/${frameCount}`);
      }
    }
    process.stdout.write('\n');
    await context.close();
  } finally {
    await browser.close();
  }

  if (opts.mp4) {
    console.log(`連番を書き出しました: ${outDir}`);
    const encode = path.join(here, 'encode.sh');
    const args = [encode, outDir, String(opts.fps), path.resolve(opts.mp4)];
    if (opts.codec) args.push(opts.codec);
    const r = spawnSync('bash', args, { stdio: 'inherit' });
    if (r.status !== 0) process.exit(r.status ?? 1);
  }
}

main().catch((e) => {
  console.error('エラー:', e.message);
  process.exit(1);
});
