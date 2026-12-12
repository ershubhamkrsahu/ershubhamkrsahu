import './public_calendar.mjs';
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const {ArcadeRenderer} = await import(pathToFileURL(path.resolve(process.argv[2])).href);
const output = process.argv[3] || 'generated/contributions';
fs.mkdirSync(output, {recursive: true});
for (const theme of ['light', 'dark']) {
  let svg;
  const renderer = new ArcadeRenderer({
    game: 'pacman', platform: 'github', username: 'ershubhamkrsahu',
    gameTheme: theme === 'dark' ? 'github-dark' : 'github',
    githubSettings: {accessToken: 'public-snapshot'},
    svgCallback: value => {svg = value;},
    gameOverCallback: () => {}, pointsIncreasedCallback: () => {},
  });
  await renderer.start();
  if (!svg?.includes('<svg') || svg.length > 3000000) throw new Error('Invalid Pac-Man SVG');
  fs.writeFileSync(`${output}/pacman-${theme}.svg`, svg.replace(/[ \t]+$/gm, ''));
}
console.log('Generated Pac-Man from the real public calendar; no telemetry or network requests.');
