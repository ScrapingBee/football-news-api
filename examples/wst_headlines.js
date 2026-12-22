// Print the latest football headlines. Node 18+, no dependencies.
//   SCRAPINGBEE_API_KEY=your_key node wst_headlines.js "arsenal"

function field(item, name) {
  const found = item.match(new RegExp(`<${name}>(?:<!\\[CDATA\\[)?(.*?)(?:\\]\\]>)?</${name}>`, "s"));
  return found ? found[1].trim().replace(/&amp;/g, "&") : "";
}

async function main() {
  const needle = (process.argv[2] ?? "").toLowerCase();
  const query = new URLSearchParams({
    url: "https://worldsoccertalk.com/rss/feed",
    render_js: "false",
  });
  const res = await fetch(`https://app.scrapingbee.com/api/v1/?${query}`, {
    headers: { Authorization: `Bearer ${process.env.SCRAPINGBEE_API_KEY}` },
  });
  const items = (await res.text()).split("<item>").slice(1);
  if (!res.ok || items.length === 0) {
    throw new Error(`no feed items, status ${res.status}`);
  }
  for (const item of items) {
    const title = field(item, "title");
    if (title.toLowerCase().includes(needle)) {
      console.log(`${field(item, "pubDate")}  ${title}`);
    }
  }
  console.log(`${items.length} items read, cost ${res.headers.get("spb-cost")} credit`);
}

main().catch((err) => {
  console.error(err.message);
  process.exit(1);
});
