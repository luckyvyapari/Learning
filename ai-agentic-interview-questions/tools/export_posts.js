// Run in the browser on a LinkedIn post-search page that you opened and scrolled yourself.
// Saves the text of the posts on screen, plus the page text of carousels and images (from the
// image "alt"), to one file in Downloads. Nothing is sent anywhere. Read only.
const sleep = ms => new Promise(r => setTimeout(r, ms));
const posts = [...document.querySelectorAll('main [role="listitem"]')];
const until = Date.now() + 35000;                    // browser tools stop a script at 45 s
for (const post of posts) {
  for (let i = 0; i < 40 && Date.now() < until; i++) { // turn carousel pages so they load
    const next = post.querySelector('button[aria-label="Go to next page of document"]');
    if (!next || next.disabled || next.getAttribute('aria-disabled') === 'true') break;
    next.click();
    await sleep(350);
  }
}
const out = posts.map(post => ({
  text: post.innerText,
  pages: [...post.querySelectorAll('img')].map(i => i.alt).filter(a => a && a.length > 80),
})).filter(p => p.text.length > 200);
const a = document.createElement('a');
a.href = URL.createObjectURL(new Blob([JSON.stringify(out)], { type: 'application/json' }));
a.download = `li-posts-${Date.now()}.json`;
document.body.appendChild(a); a.click(); a.remove();
// If ranOutOfTime is true, run the script again: finished carousels are skipped quickly.
JSON.stringify({ posts: out.length, pages: out.reduce((n, p) => n + p.pages.length, 0),
                 ranOutOfTime: Date.now() >= until });
