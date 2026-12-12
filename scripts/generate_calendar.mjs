// Render the pinned upstream calendar helpers using the real anonymous public snapshot.
import fs from 'node:fs';
import * as d3 from 'd3';
import {JSDOM} from 'jsdom';
import {create3DContrib,addDefines,createCssColors} from './.calendar-renderer.mjs';
const snapshot=JSON.parse(fs.readFileSync('generated/analytics/public-data.json','utf8'));
const levels=['NONE','FIRST_QUARTILE','SECOND_QUARTILE','THIRD_QUARTILE','FOURTH_QUARTILE'];
const calendar=snapshot.calendar.weeks.flatMap(w=>w.contributionDays).map(d=>({date:new Date(d.date),contributionCount:d.contributionCount,contributionLevel:levels.indexOf(d.contributionLevel)}));
for(const settings of JSON.parse(fs.readFileSync('config/calendar.json','utf8'))){
  const dom=new JSDOM('<div id="chart"></div>');
  const svg=d3.select(dom.window.document.querySelector('#chart')).append('svg').attr('xmlns','http://www.w3.org/2000/svg').attr('viewBox','0 0 1280 850').attr('role','img');
  svg.append('title').text('Isometric public contribution calendar — '+snapshot.as_of);
  svg.append('style').text(createCssColors(settings));
  svg.append('rect').attr('width',1280).attr('height',850).attr('fill',settings.backgroundColor);
  addDefines(svg,settings);
  create3DContrib(svg,{contributionCalendar:calendar},0,0,1280,800,settings,false);
  svg.append('text').attr('x',40).attr('y',60).attr('font-family','sans-serif').attr('font-size',28).attr('fill',settings.foregroundColor).text('A year in contributions');
  svg.append('text').attr('x',40).attr('y',100).attr('font-family','sans-serif').attr('font-size',18).attr('fill',settings.weakColor).text('GitHub public calendar · '+snapshot.as_of+' · height follows daily contribution count');
  fs.writeFileSync('generated/contributions/'+settings.fileName,svg.node().outerHTML+'\n');
}
console.log('Generated two isometric calendars from the real public snapshot.');
