// テンプレート（HTML）から MP4 と PNG を書き出す。無料・ローカルのみ（Playwright + ffmpeg）。
//
// 使い方：
//   node export.cjs <テンプレートのHTML> [--out 出力フォルダ] [--fps 30] [--stills 0,1000,3000]
//
// 例：
//   node export.cjs ../flow-diagram.html --out ../out/flow --stills 0,1200,2400,4200
//
// 出力：
//   <out>/video.mp4   … 動画（テンプレートの DURATION ミリ秒ぶん）
//   <out>/still-<t>ms.png … 指定した時刻の静止画（絵コンテ用のラフ）
//
// 仕組み：ページを ?t=0 で開き（自動再生を止める）、window.render(t) を1フレームずつ呼んで撮影する。
const path = require('path');
const fs = require('fs');
const os = require('os');
const { execFileSync } = require('child_process');
const { chromium } = require('playwright');

function parseArgs(argv) {
  const args = { html: null, out: null, fps: 30, stills: [] };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === '--out') args.out = argv[++i];
    else if (a === '--fps') args.fps = Number(argv[++i]);
    else if (a === '--stills') args.stills = argv[++i].split(',').map(Number).filter((n) => !Number.isNaN(n));
    else if (!args.html) args.html = a;
  }
  if (!args.html) {
    console.error('使い方: node export.cjs <テンプレートのHTML> [--out 出力フォルダ] [--fps 30] [--stills 0,1000]');
    process.exit(1);
  }
  return args;
}

(async () => {
  const args = parseArgs(process.argv.slice(2));
  const html = path.resolve(args.html);
  const outDir = path.resolve(args.out || path.join(__dirname, '..', 'out', path.basename(html, '.html')));
  fs.mkdirSync(outDir, { recursive: true });

  // 連番フレームは一時フォルダに置く（リポジトリには残さない）
  const framesDir = fs.mkdtempSync(path.join(os.tmpdir(), 'frames-'));

  const browser = await chromium.launch({ args: ['--no-sandbox'] });
  try {
    // 1920×1080 で撮る。見た目を確認する静止画は deviceScaleFactor 2 にする。
    const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
    await page.goto('file://' + html + '?t=0');
    await page.waitForFunction(() => typeof window.render === 'function');
    const duration = await page.evaluate(() => window.DURATION);

    // 静止画
    for (const t of args.stills) {
      await page.evaluate((tt) => window.render(tt), t);
      await page.screenshot({ path: path.join(outDir, `still-${t}ms.png`) });
    }

    // 動画の連番フレーム
    const total = Math.ceil((duration / 1000) * args.fps) + 1;
    for (let i = 0; i < total; i++) {
      const t = Math.min((i * 1000) / args.fps, duration);
      await page.evaluate((tt) => window.render(tt), t);
      const name = String(i).padStart(5, '0') + '.png';
      await page.screenshot({ path: path.join(framesDir, name) });
    }

    // ffmpeg で MP4 にまとめる（引数は配列で渡し、シェルを通さない）
    execFileSync('ffmpeg', [
      '-y', '-loglevel', 'error',
      '-framerate', String(args.fps),
      '-i', path.join(framesDir, '%05d.png'),
      '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18',
      path.join(outDir, 'video.mp4'),
    ], { stdio: 'inherit' });

    console.log('出力：', outDir);
  } finally {
    await browser.close();
    // 一時フォルダの連番 PNG を消す（自分で作ったフォルダだけを対象にする）
    fs.rmSync(framesDir, { recursive: true, force: true });
  }
})().catch((e) => {
  console.error(e);
  process.exit(1);
});
