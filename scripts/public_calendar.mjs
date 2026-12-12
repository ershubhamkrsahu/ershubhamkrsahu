// Feed an upstream renderer the real anonymous-calendar snapshot, without credentials or network access.
import fs from 'node:fs';
const snapshot = JSON.parse(fs.readFileSync(process.env.PROFILE_SNAPSHOT || 'generated/analytics/public-data.json', 'utf8'));
if (snapshot.user !== 'ershubhamkrsahu' || !snapshot.calendar?.weeks?.length) throw new Error('Invalid public snapshot');
globalThis.fetch = async (url) => {
  if (String(url) !== 'https://api.github.com/graphql') throw new Error('Renderer network access denied');
  return new Response(JSON.stringify({data: {user: {contributionsCollection: {contributionCalendar: snapshot.calendar}}}}), {status: 200, headers: {'Content-Type': 'application/json'}});
};
