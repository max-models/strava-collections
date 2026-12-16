// @ts-check
// The shared max-models docs setup (@max-models/maxpages): served at
// https://max-models.github.io/strava-collections/docs/, with math and a link check.
import { defineDocs } from '@max-models/maxpages';

export default defineDocs({
	repo: 'strava-collections',
	path: 'docs', // the collections app is at the root of the site
	title: 'Strava collections',
	description: 'Collections of Strava runs and rides on maps, charts and a comparison page.',
	nav: [
		{ label: 'Getting started', link: '/getting-started/installation/', description: 'Install the package and get the Strava tokens.' },
		{ label: 'App', link: 'https://max-models.github.io/strava-collections/', description: 'The collections, built from your Strava activities.' },
		{ label: 'Guides', link: '/guides/collections/', description: 'The collection files, the command line and the site.' },
		{ label: 'Development', link: '/development/site/', description: 'Build and preview the site.' },
	],
	sidebar: [
		{
			label: 'Getting started',
			items: [
				{ label: 'Installation', slug: 'getting-started/installation' },
				{ label: 'Strava tokens', slug: 'getting-started/tokens' },
			],
		},
		{
			label: 'Guides',
			items: [
				{ label: 'Collection files', slug: 'guides/collections' },
				{ label: 'Command line', slug: 'guides/cli' },
				{ label: 'The site', slug: 'guides/site' },
			],
		},
		{ label: 'Development', items: [{ label: 'Building the site', slug: 'development/site' }] },
	],
});
