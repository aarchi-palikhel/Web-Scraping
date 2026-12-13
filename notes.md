# Working notes

## 1. Selectors I found

I inspected both pages in DevTools before writing any code.

**Entertainment page** (`https://ekantipur.com/entertainment`)
- Article card: `div.category-inner-wrapper`
- Title: `div.category-description h2 a`
- Author: `div.author-name a` (missing on some cards, so it returns `null`)
- Image: `div.category-image img`, reading `data-src` first and `src` second
- Category: `div.category-name a`, read once from the page and used for every card, because the cards don't show their own category label

**Cartoon page** (`https://ekantipur.com/cartoon`)
- Cartoon container: first `div.cartoon-wrapper`
- Caption: `div.cartoon-description p`, in the format `<title> - <author>`
- Image: `div.cartoon-image img`

## 2. What I asked the AI

Tool: Cline in VS Code, with the Gemini 3.8 Flash model. I used Plan mode first, then Act mode one step at a time.
Note: task_description.txt contains information about practical task, and ekantipur_src.html contains the markup collected from the Ekantipur site.

Prompts:
1. Read @/task_description.txt  and @/ekantipur_src.html . Summarize the requirements and give a short step plan. Don't write code yet.

2. Plan approved. Implement step 2: Implement Entertainment News Scrapper.
Create a function to get entertainment articles in src/ekantipur_scraper/scrapper.py.
Use these selectors I found from the site:
- card: div.category-inner-wrapper
- title: div.category-description h2 a
- author: div.author-name a
- image: div.category-image img
- category: div.category-name a (read once from the page)
Add a test run under __main__ and show me the output.

3. Now work on Step 3: Implement Cartoon Scraper. Create a function to get the latest cartoon of the day from https://ekantipur.com/cartoon. Follow the cartoon note in the task description for title and author. Test it and show me the output.

4. Implement step 4: Output Generation and Validation. 
- Add a save_output(articles, cartoon) function that writes output.json in the project root in the task description's format, with ensure_ascii=False.
- Add main() that calls get_entertainment_articles, get_cartoon_of_the_day and
save_output. Wrap each task in try/except so one failure doesn't stop the other.
- Make the cartoon image_url the direct image URL, not a resized or wrapper link.
- And finally, run the whole script and display the output.json.

5. Final Task: Review @/src/ekantipur_scraper/scrapper.py against @/task_description.txt , including the Review section and my notes at the bottom. Find where the code doesn't follow the description and fix those parts only. Keep everything else the same. Then run it and display the output.json. List each mismatch that was found and what was changed.

6. In scraper.py, add short comments explaining why each step is done (for example why data-src is read before src, why we wait for the selector, why the caption is split on " - ", why we exit with code 1 when nothing is extracted). Also add a print() after each step completes successfully. Do not change any logic. Run it with uv run python scraper.py and display the output.


## 3. One thing it got wrong

The agent hardcoded a fallback category. In `get_entertainment_articles` it wrote `else "मनोरञ्जन"` for when the category element was missing. That breaks the "no hardcoded data" rule. I caught it when I reviewed the code against the Review checklist in the task description. I changed it to `None`, so the category only ever comes from the live page.

It also first read the cartoon author from the image alt text. The alt text was inconsistent between cartoons, so I changed it to read the author from the caption, and `null` when there is none. 
