// The site's public address. Used for canonical and social-card URLs.
// When seangreene.news is set up, set SITE_DOMAIN in the deploy workflow
// (or just change the fallback below).
const domain = process.env.SITE_DOMAIN || 'https://seangreene.github.io/';

export default {
  domain,
  // seangreene.github.io is a user site, so it is served from the root
  pathPrefix: process.env.BAKER_PATH_PREFIX || '/',
  entrypoints: 'scripts/app.js',
};
