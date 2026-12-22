# Football News API

<p align="center">
  <a href="https://www.scrapingbee.com/">
    <img src="assets/banner.webp" alt="football-news-api" />
  </a>
</p>

[![checks](https://github.com/ScrapingBee/football-news-api/workflows/checks/badge.svg)](https://github.com/ScrapingBee/football-news-api/actions)
[![license](https://img.shields.io/github/license/ScrapingBee/football-news-api.svg)](LICENSE)

This is a small [football news api](https://www.scrapingbee.com/scrapers/football-news-api/) written in Python and Node. It reads World Soccer Talk through ScrapingBee and returns the latest headlines, upcoming matches, kick off times and the US channels showing them. Each request costs 1 credit and needs no browser.

Think of a supporter of one club with three questions: what happened, when do we play next, and where can I watch? The code answers them in that order.

## Setup

```bash
pip install requests beautifulsoup4
export SCRAPINGBEE_API_KEY=your_key
```

A new account includes 1,000 free credits. Larger volumes are on the [pricing page](https://www.scrapingbee.com/pricing/).

## What happened?

The site publishes an RSS feed, so there is no page layout to reverse out. One item, trimmed:

```xml
<item>
  <title>Manchester United news and rumors today, December 21, 2026: Nottingham Forest, Ollie Watkins, and more</title>
  <link><![CDATA[https://worldsoccertalk.com/news/manchester-united-news-and-rumors-today-december-21-2026/]]></link>
  <pubDate>Mon, 21 Dec 2026 20:00:57 -0500</pubDate>
```

The standard library reads it:

```python
root = ET.fromstring(fetch("https://worldsoccertalk.com/rss/feed", "<item>").strip())
for item in root.iter("item"):
    print(item.findtext("pubDate"), item.findtext("title"))
```

```bash
python examples/wst_client.py news --match "manchester united"
```

```json
{
  "title": "Arsenal vs Manchester United: Confirmed lineups for the 2026-27 Premier League match",
  "category": "News",
  "published": "Sun, 20 Dec 2026 10:35:47 -0500",
  "link": "https://worldsoccertalk.com/news/arsenal-vs-manchester-united-lineups-for-the-2026-27-premier-league-match/"
}
```

The test run returned 100 items going back to 15 December, 81 tagged `News` and 19 `Watch on US TV`. The feed also carries article text. The client drops it on purpose: keep the headline and send readers to the publisher.

## When do we play next?

Each league has a TV schedule page. The server HTML holds a date heading followed by one list row per match:

```html
<span class="text-stvsMatchHour basis-[20%]">11:30 AM ET</span>
<div class="w-full">
  <h4 class="text-stvsMatchTitle mb-[5px]">Manchester United vs. Nottingham Forest<!-- --> (<!-- -->English Premier League<!-- -->)</h4>
```

The title packs both teams and the competition into one string, so split it twice:

```python
teams, _, competition = title.partition(" (")
home, away = teams.split(" vs. ", 1)
```

```bash
python examples/wst_client.py schedule premier-league --out fixtures.csv
```

```text
date,kick_off,home,away,competition,channels
"Saturday, December 26",07:30 AM ET,Aston Villa,Leeds United,English Premier League,"USA Network, Universo, DirecTV Stream, Sling Blue, Hulu + Live TV, Fubo Latino"
"Saturday, December 26",10:00 AM ET,Ipswich Town,Brentford,English Premier League,"NBCSN, Fubo, Peacock Premium"
```

Kick off times are US Eastern, and the dates carry no year. Convert them before you store them.

## Where can I watch?

The `channels` column answers it. Each channel appears twice in the markup, once for phones and once for desktops, so the client takes the first link in each `.text-stvsProviderLink` box. Without that you get every broadcaster doubled.

To put all three answers in one place:

```bash
python examples/wst_club_watch.py "Manchester United" --league premier-league
```

It prints the club's listed matches plus any headline naming the club that it has not shown before. The first match in the test run:

```json
{
  "date": "Sunday, December 27",
  "kick_off": "11:30 AM ET",
  "home": "Manchester United",
  "away": "Nottingham Forest",
  "competition": "English Premier League",
  "channels": "USA Network, Telemundo, DirecTV Stream, Sling Blue, Hulu + Live TV, Fubo"
}
```

## A sports news API in Node

No packages needed, just Node 18 or newer:

```bash
node examples/wst_headlines.js arsenal
```

```text
Sun, 20 Dec 2026 10:35:47 -0500  Arsenal vs Manchester United: Confirmed lineups for the 2026-27 Premier League match
100 items read, cost 1 credit
```

## Sports data API news: what you get and what you do not

| You want | In this repo | Cost |
| --- | --- | --- |
| Football headlines | Yes, from RSS | 1 credit |
| Upcoming matches and channels | Yes, Premier League, LaLiga, Serie A and MLS on the test date | 1 credit per league |
| Bundesliga and Liga MX matches | The pages listed none on 22 December 2026 | 1 credit |
| Scores, lineups, player stats | No | |

If a licensed scores feed matters to you, buy one. A news site's pages are the wrong place to rebuild match data.

## Using it fairly

Only public, logged out pages are read, and ScrapingBee's terms prohibit scraping behind a login. When checked on 22 December 2026, the site's robots.txt allowed the general user agent everywhere except one folder:

```text
User-agent: *
Disallow: /contenidos/
```

The [terms page](https://worldsoccertalk.com/terms-and-conditions/) had no clause about bots or scraping that we found. That is not a licence: the articles remain the publisher's copyright, so check the current terms and ask before building a product on them.

A 200 alone proves nothing, so `fetch()` also looks for a marker the real page has. ScrapingBee does not bill its own 500 errors, and those are retried. Parameters are in the [API documentation](https://www.scrapingbee.com/documentation/).

Related scrapers: [Google sports results](https://www.scrapingbee.com/scrapers/google-sports-results-api/), [Transfermarkt](https://www.scrapingbee.com/scrapers/transfermarkt-api/), [RSS feeds](https://www.scrapingbee.com/scrapers/rss-feed-api/), [Google News](https://www.scrapingbee.com/scrapers/google-news-scraper-api/) and [news results](https://www.scrapingbee.com/scrapers/news-results-api/).

## FAQ

### Is there a free way to try this football news API?

Yes. The 1,000 signup credits cover 1,000 requests at the 1 credit rate used here.

### Does this sports news API return live scores?

No. It returns headlines, scheduled matches and channels.

### Are the TV channels valid outside the United States?

Treat them as US listings. The page prints American broadcasters and Eastern time.

### Do I need JavaScript rendering?

No. The feed and schedule pages used here are complete with `render_js=false`.

## License

MIT. See [LICENSE](LICENSE).
